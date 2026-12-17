# Vidya Open: Study 2, verified tutor (gate sensitivity/specificity, retrieval, small-model accuracy)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Part A (runs fully here): planted-error test of the verifier on every source passage of the pack.
Part B (runs fully here): offline retrieval accuracy (BM25, Python mirror of app/js/search.js).
Part C (needs a local model, free via Ollama): small-model exercise accuracy by ISCED level, and
          the share of tutor lines blocked by the verifier. Mock models validate the harness."""
from __future__ import annotations

import json
import math
import random
import re
from collections import Counter, defaultdict

from .. import MASTER_SEED
from ..maths.answers import check_answer, extract_final_answer
from ..provenance import ROOT
from ..verifier import pack_sources, verify_answer, numbers
from . import stats as st

CATEGORIES_DETECTABLE = ["number_swap", "fabricated_quote", "wrong_source", "drift", "chat_with_number", "short_quote", "invented_source"]
CATEGORY_KNOWN_LIMIT = "chat_claim_no_digits"


def load_pack():
    return json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))


# ------------------------------------------------------------------ Part A: planted errors
def planted_cases(sources: dict, seed: int = MASTER_SEED) -> list[dict]:
    rng = random.Random(seed)
    ids = sorted(sources)
    cases = []
    for sid in ids:
        text = sources[sid]
        skill = sid.split("#")[0]
        other = rng.choice([i for i in ids if i.split("#")[0] != skill])
        g = {"type": "fact", "say": text, "quote": text, "source": sid}
        cases.append({"category": "genuine_exact", "expect_ok": True, "line": g})
        sents = [s for s in re.split(r"(?<=[.!?])\s+", text) if len(s.split()) >= 4]
        if len(sents) >= 2:
            cases.append({"category": "genuine_sentence", "expect_ok": True, "line": {**g, "say": sents[0], "quote": sents[0]}})
        nums = numbers(text)
        if nums:
            n = nums[0]
            try:
                new = str(int(n) + 1) if re.fullmatch(r"-?\d+", n) else n + "1"
            except ValueError:
                new = n + "1"
            say = re.sub(re.escape(n), new, text.replace("−", "-"), count=1)
            if numbers(say) != numbers(text):
                cases.append({"category": "number_swap", "expect_ok": False, "line": {**g, "say": say}})
        if sources[other] not in text:
            cases.append({"category": "fabricated_quote", "expect_ok": False, "line": {**g, "quote": sources[other]}})
            cases.append({"category": "wrong_source", "expect_ok": False, "line": {**g, "source": other}})
        drift = re.sub(r"[\d−\-]+", "", sources[other])
        cases.append({"category": "drift", "expect_ok": False, "line": {**g, "say": drift}})
        if nums:
            cases.append({"category": "chat_with_number", "expect_ok": False, "line": {"type": "chat", "say": f"The answer is {nums[0]}."}})
        cases.append({"category": "short_quote", "expect_ok": False, "line": {**g, "quote": " ".join(text.split()[:3])}})
        cases.append({"category": "invented_source", "expect_ok": False, "line": {**g, "source": "made-up#f9"}})
        claim = " ".join(re.sub(r"\d", "", text).replace(" is ", " is never ").split()[:20])
        cases.append({"category": CATEGORY_KNOWN_LIMIT, "expect_ok": False, "line": {"type": "chat", "say": claim}})
    return cases


def gate_test(pack=None, seed: int = MASTER_SEED) -> dict:
    """Development seed = MASTER_SEED. Confirmatory run (preregistration 5.5) uses seed 20261112."""
    pack = pack or load_pack()
    sources = pack_sources(pack)
    cases = planted_cases(sources, seed)
    by = defaultdict(lambda: [0, 0])  # [n, caught_or_accepted]
    for c in cases:
        v = verify_answer({"lines": [c["line"]]}, sources)
        ok = v["lines"][0]["ok"]
        by[c["category"]][0] += 1
        by[c["category"]][1] += (ok if c["expect_ok"] else (not ok))
    per = {k: st.prop(v[1], v[0]) for k, v in sorted(by.items())}
    det_k = sum(by[c][1] for c in CATEGORIES_DETECTABLE)
    det_n = sum(by[c][0] for c in CATEGORIES_DETECTABLE)
    gen_n = by["genuine_exact"][0] + by["genuine_sentence"][0]
    gen_rej = gen_n - (by["genuine_exact"][1] + by["genuine_sentence"][1])
    return {
        "n_sources": len(sources), "n_cases": len(cases),
        "per_category_correct_verdict": per,
        "H3_detection": {**st.prop(det_k, det_n), "p0": 0.95, "alternative": "greater", "p_value": st.binom_test_greater(det_k, det_n, 0.95)},
        "H4_false_rejection": {**st.prop(gen_rej, gen_n), "p0": 0.05, "alternative": "less", "p_value": st.binom_test_less(gen_rej, gen_n, 0.05)},
        "known_limit_chat_claims_leak_rate": 1 - per[CATEGORY_KNOWN_LIMIT]["p"],
    }


# ------------------------------------------------------------------ Part B: retrieval
STOP = set("a an the is are was be of to in on and or for with what how why does do i me my you it this that as at by from can".split())


def toks(s):
    out = [t for t in re.findall(r"[^\W_]+", s.lower()) if t not in STOP]
    return [t[:-1] if len(t) > 4 and t.endswith("s") else t for t in out]


class BM25:
    def __init__(self, docs, k1=1.4, b=0.75):
        self.docs, self.k1, self.b = docs, k1, b
        self.tf = [Counter(toks(d["text"])) for d in docs]
        self.len = [sum(c.values()) for c in self.tf]
        self.avg = sum(self.len) / max(1, len(docs))
        self.df = Counter(t for c in self.tf for t in c)

    def search(self, q, k=3):
        N, qt, res = len(self.docs), toks(q), []
        for i, d in enumerate(self.docs):
            s = 0.0
            for t in qt:
                f = self.tf[i].get(t)
                if not f:
                    continue
                n = self.df[t]
                idf = math.log(1 + (N - n + 0.5) / (n + 0.5))
                s += idf * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * self.len[i] / self.avg))
            if s > 0:
                res.append((s, d["id"], d))
        res.sort(key=lambda x: (-x[0], x[1]))
        return [d for _, _, d in res[:k]]


def retrieval_test(pack=None, seed: int = MASTER_SEED) -> dict:
    pack = pack or load_pack()
    srcs = pack_sources(pack)
    docs = [{"id": i, "text": t, "skill": i.split("#")[0]} for i, t in srcs.items()]
    idx = BM25(docs)
    rng = random.Random(seed)
    hit_title = hit_half = n = 0
    for s in pack["skills"]:
        n += 1
        hit_title += any(d["skill"] == s["id"] for d in idx.search(s["title"]))
        f = s["facts"][0].split()
        keep = [w for j, w in enumerate(f) if rng.random() < 0.5 or j == 0]
        hit_half += any(d["skill"] == s["id"] for d in idx.search(" ".join(keep)))
    return {"queries_per_condition": n, "top3_hit_from_title": st.prop(hit_title, n), "top3_hit_from_half_fact": st.prop(hit_half, n)}


# ------------------------------------------------------------------ Part C: small-model accuracy (needs a model)
SOLVE_SYS = "You are a careful maths student. Solve the problem. End with one line: ANSWER: <answer>. Use fractions like 3/4 when exact."


def model_accuracy(model, pack=None, per_level: int = 60, seed: int = MASTER_SEED) -> dict:
    pack = pack or load_pack()
    rng = random.Random(seed)
    by_level = defaultdict(list)
    for s in pack["skills"]:
        for it in s["items"]:
            by_level[s["level"]].append((s["id"], it))
    rows, res = [], {}
    for L in sorted(by_level):
        sample = rng.sample(by_level[L], min(per_level, len(by_level[L])))
        k = 0
        for sid, it in sample:
            if hasattr(model, "key"):
                model.key = it["answer"]
            q = it["prompt"] + (f" Options: {', '.join(it['choices'])}." if it.get("choices") else "")
            if it.get("svg"):
                q += " (This question has a picture that a text-only model cannot see.)"
            out = model.chat(SOLVE_SYS, "TASK: SOLVE\n" + q)
            ok = check_answer(it, extract_final_answer(out))
            k += ok
            rows.append({"level": L, "skill": sid, "item": it["id"], "correct": bool(ok)})
        res[L] = st.prop(k, len(sample))
    # H5: accuracy declines with level (logistic regression slope < 0, one-sided Wald test)
    import numpy as np
    import statsmodels.api as sm
    X = sm.add_constant(np.array([r["level"] for r in rows], dtype=float))
    y = np.array([r["correct"] for r in rows], dtype=float)
    slope = p = None
    if 0 < y.sum() < len(y):
        try:
            fit = sm.Logit(y, X).fit(disp=0)
            slope, z = float(fit.params[1]), float(fit.tvalues[1])
            from scipy.stats import norm
            p = float(norm.cdf(z))
        except Exception:
            pass
    return {"model": model.name, "model_digest": getattr(model, "digest", None), "by_level": res,
            "H5_logit_slope_per_level": slope, "H5_p_one_sided": p, "n_items": len(rows), "rows": rows}


TUTOR_SYS = ("You are a kind tutor. Answer ONLY using the SOURCES. Reply with JSON only: "
             '{"lines":[{"type":"fact","say":"simple explanation","quote":"exact words copied from one source","source":"source id"},'
             '{"type":"chat","say":"short encouragement, no numbers"}]}. Copy quotes exactly. Never invent numbers. Chat lines must be one of: Great question! | Great question, keep going! | Well done! | Nice work! | Good thinking. | Keep going! | You are doing well. | Take your time. | Don\'t give up. | Mistakes help us learn. | Let\'s look at your lesson. | Here is what your lesson says. | Let\'s try together. | Let\'s practise. | Try the next one. | Ask me again if you like..')


def tutor_block_rate(model, pack=None, n: int = 60, seed: int = MASTER_SEED) -> dict:
    pack = pack or load_pack()
    srcs = pack_sources(pack)
    docs = [{"id": i, "text": t, "skill": i.split("#")[0]} for i, t in srcs.items()]
    idx = BM25(docs)
    rng = random.Random(seed)
    skills = rng.sample(pack["skills"], min(n, len(pack["skills"])))
    valid = lines = blocked = 0
    rules = Counter()
    for s in skills:
        q = f"Can you explain {s['title'].lower()}?"
        hits = idx.search(q, 4)
        if hasattr(model, "sources"):
            model.sources = {d["id"]: d["text"] for d in hits}
        out = model.chat(TUTOR_SYS, "SOURCES:\n" + "\n".join(f"[{d['id']}] {d['text']}" for d in hits) + f"\n\nQUESTION: {q}")
        v = verify_answer(out, srcs)
        if v["valid"]:
            valid += 1
            lines += len(v["lines"])
            blocked += v["blocked"]
            rules.update(l["rule"] for l in v["lines"] if not l["ok"])
    return {"model": model.name, "questions": len(skills), "valid_json": st.prop(valid, len(skills)),
            "lines_blocked": st.prop(blocked, lines), "blocked_by_rule": dict(rules)}


def validate_harness() -> dict:
    """Known-answer worlds for Part C using mock models."""
    from .llm import MockLLM
    pack = load_pack()
    oracle = model_accuracy(MockLLM("oracle"), pack, per_level=30)
    noisy = model_accuracy(MockLLM("noisy", rate=0.3, seed=7), pack, per_level=30)
    hall = tutor_block_rate(MockLLM("hallucinator"), pack, n=30)
    orac_t = tutor_block_rate(MockLLM("oracle"), pack, n=30)
    acc = lambda r: sum(v["k"] for v in r["by_level"].values()) / sum(v["n"] for v in r["by_level"].values())
    checks = {
        "oracle_scores_100pct": acc(oracle) == 1.0,
        "noisy_scores_near_70pct": 0.6 <= acc(noisy) <= 0.8,
        "hallucinator_lines_all_blocked": hall["lines_blocked"]["p"] == 1.0,
        "oracle_tutor_lines_none_blocked": orac_t["lines_blocked"]["k"] == 0,
    }
    return {"checks": checks, "passed": all(checks.values()), "noisy_accuracy": acc(noisy)}
