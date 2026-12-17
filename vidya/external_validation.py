# Vidya Open: external validation of the fact verifier on false claims written by OTHER people (decision D44)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
Why this exists
---------------
Every planted error in Study 4 was written by the project's own author, so it only shows that the verifier catches the
mistakes its author can imagine (point raised by an external academic reviewer, 20 Nov 2026). This module tests the verifier on
false statements that someone else wrote and someone else judged false:

- PubHealth (Kotonya & Toni, 2020; MIT licence): public-health claims rated FALSE by professional fact-checkers.
  Its claims come from fact-checking and news sites, not from any corpus the verifier reads.
- HaluEval QA (Li et al., 2023; Apache-2.0 mirror): wrong answers written to sound right, by another research group.
  Weaker independence: the questions come from HotpotQA, which is built from Wikipedia, and Wikipedia is one of the
  verifier's families. Reported separately for that reason.

Only the false-admission direction is tested: a false claim must NOT be verified. A false claim that is merely
"held" (not enough independent support) counts as correctly kept out; the report also says how many were actively
contradicted, so a reader can see how much of the result is "no support found" rather than "recognised as wrong".

Sealing (so this cannot be tuned on)
------------------------------------
Each source is split by a salted hash of the claim text into a DEVELOPMENT part (20%, run now, exploratory) and a SEALED part
(80%). The sealed part is written to runs/external/sealed_*.jsonl and its SHA-256 is written into the preregistration before the
freeze. It is run once, after the freeze, unchanged; any change to the file changes the hash and is visible.

In plain words: we test the fact checker on lies that other people wrote and other people caught. Most of the test set is
locked away now, with a fingerprint, and only opened after the study plan is frozen, so nobody can adjust the checker to pass it.
"""
from __future__ import annotations

import hashlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data" / "_cache" / "external"
OUT = ROOT / "runs" / "external"
SALT = "vidya-open-D44-2026-11-21"          # fixed before any claim was run; changing it would change the split
DEV_SHARE = 0.20
HALUEVAL_SAMPLE = 1000                      # 10,000 is beyond this machine's budget; a seeded sample is drawn once
SEED = 20261111                             # the project's master seed

EXCLUDED: dict = {}
SOURCES = {
    "pubhealth": {"file": "pubhealth_test.parquet", "licence": "MIT",
                  "url": "https://huggingface.co/datasets/Jezzarax/pubhealth-converted (from Kotonya & Toni 2020)",
                  "independence": "claims from fact-checking and news sites; not in any verifier corpus"},
    "halueval_qa": {"file": "halueval_qa.parquet", "licence": "Apache-2.0 (mirror)",
                    "url": "https://huggingface.co/datasets/pminervini/HaluEval (Li et al. 2023)",
                    "independence": "WEAKER: questions from HotpotQA (built from Wikipedia, one of the verifier's families)"},
    # Control sets of TRUE claims (added 21 Nov 2026, before any true claim was run). Without them a checker that admits
    # nothing would pass the safety test perfectly; these sets measure how much true knowledge the checker lets through.
    "pubhealth_true": {"file": "pubhealth_test.parquet", "licence": "MIT", "role": "true (control: sensitivity)",
                       "url": "https://huggingface.co/datasets/Jezzarax/pubhealth-converted (from Kotonya & Toni 2020)",
                       "independence": "claims from fact-checking and news sites; not in any verifier corpus"},
    "halueval_true": {"file": "halueval_qa.parquet", "licence": "Apache-2.0 (mirror)", "role": "true (control: sensitivity)",
                      "url": "https://huggingface.co/datasets/pminervini/HaluEval (Li et al. 2023)",
                      "independence": "WEAKER: right answers to HotpotQA questions (built from Wikipedia)"},
    # School-science sets (added 21 Nov 2026, before any ARC claim was run): IN the domain the app teaches.
    "arc_false": {"file": "arc", "licence": "CC BY-SA 4.0", "role": "false (safety)",
                  "url": "https://huggingface.co/datasets/allenai/ai2_arc (Clark et al. 2018)",
                  "independence": "grade 3-9 science exam questions written by others; wrong answers chosen by exam writers"},
    "arc_true": {"file": "arc", "licence": "CC BY-SA 4.0", "role": "true (control: sensitivity)",
                 "url": "https://huggingface.co/datasets/allenai/ai2_arc (Clark et al. 2018)",
                 "independence": "grade 3-9 science exam questions written by others; correct answers from the answer key"},
}
# ARC claim rule, fixed BEFORE any ARC claim was run: only questions that are a sentence to complete (no question mark), so
# "stem + choice" is a full statement; questions with negation, comparison or hedging are dropped because a wrong exam choice
# there may be only "less good", not false. Each question gives ONE claim: a salted hash decides whether it becomes its true
# claim (stem + correct answer) or a false claim (stem + one wrong answer chosen by seeded draw), so no stem appears twice.
import re as _re
ARC_DROP = _re.compile(r"\b(not|except|least|best|most|likely|probably|usually|often|considered|because|might|may|could|should|"
                       r"all of the above|none of the above|both)\b", _re.I)
for _k in ("pubhealth", "halueval_qa"):
    SOURCES[_k]["role"] = "false (safety)"


# Exclusion rule, fixed BEFORE any result was seen (21 Nov 2026): a fact-checker's FALSE label is about the claim inside
# the sentence, not always the sentence itself. "X says Y" is literally true when X did say Y, even if Y is false; a question
# asserts nothing. Such items cannot be scored as false-admission tests, so they are excluded from both parts and counted.
import re as _re
REPORTED = _re.compile(r"\b(says?|said|claims?|claimed|according to|tweets?|tweeted|posts?|posted|alleges?|alleged|suggests?|"
                       r"warns?|reports?|reported)\b", _re.I)


def excluded(text: str) -> str | None:
    if REPORTED.search(text):
        return "reported speech: literal sentence may be true while its content is false"
    if text.rstrip().endswith("?"):
        return "question: asserts nothing"
    return None


def _part(text: str) -> str:
    h = int(hashlib.sha256((SALT + "|" + text).encode()).hexdigest()[:8], 16)
    return "dev" if (h % 1000) < DEV_SHARE * 1000 else "sealed"


def load(name: str) -> list[dict]:
    import pandas as pd
    df = pd.read_parquet(CACHE / SOURCES[name]["file"]) if SOURCES[name]["file"].endswith(".parquet") else None
    rows = []
    if name in ("pubhealth", "pubhealth_true"):
        for r in df[df["label"] == ("false" if name == "pubhealth" else "true")].itertuples():
            c = " ".join(str(r.claim).split())
            if len(c.split()) >= 4:
                rows.append({"id": f"pubhealth:{r.claim_id}", "claim": c})
    elif name in ("arc_false", "arc_true"):
        import glob as _g
        d = pd.concat([pd.read_parquet(f) for f in sorted(_g.glob(str(CACHE / "arc" / "*" / "*.parquet")))])
        rng = random.Random(SEED)
        for r in d.sort_values("id").itertuples():
            stem = " ".join(str(r.question).split())
            ch = dict(zip(r.choices["label"], r.choices["text"]))
            if stem.endswith("?") or ARC_DROP.search(stem) or any(ARC_DROP.search(str(c)) for c in ch.values()) or r.answerKey not in ch:
                continue
            wrong = sorted(v for k, v in ch.items() if k != r.answerKey)
            w = rng.choice(wrong) if wrong else None
            becomes_true = int(hashlib.sha256((SALT + "|arc-role|" + r.id).encode()).hexdigest()[:8], 16) % 2 == 0
            if (name == "arc_true") != becomes_true or (name == "arc_false" and not w):
                continue
            ans = ch[r.answerKey] if name == "arc_true" else w
            claim = stem + " " + str(ans).strip().rstrip(".") + "."
            rows.append({"id": f"{name}:{r.id}", "claim": claim})
    elif name == "halueval_true":                       # the right answer, when it is a full statement on its own (all of them, no sample)
        for i, r in enumerate(df.itertuples()):
            a = " ".join(str(r.right_answer).split())
            if len(a.split()) >= 6 and a[-1] in ".!" and a[0].isupper():
                rows.append({"id": f"halueval_true:{i}", "claim": a})
    else:                                               # a hallucinated answer that is a full statement on its own
        cand = []
        for i, r in enumerate(df.itertuples()):
            a = " ".join(str(r.hallucinated_answer).split())
            if len(a.split()) >= 6 and a[-1] in ".!" and a[0].isupper():
                cand.append({"id": f"halueval_qa:{i}", "claim": a})
        rows = random.Random(SEED).sample(cand, min(HALUEVAL_SAMPLE, len(cand)))
    kept = [r for r in rows if not excluded(r["claim"])]
    EXCLUDED[name] = len(rows) - len(kept)
    rows = kept
    for r in rows:
        r["part"] = _part(r["claim"])
        r["claim_sha256"] = hashlib.sha256(r["claim"].encode()).hexdigest()
    return rows


def seal() -> dict:
    """Write the dev and sealed sets and return their fingerprints (run once, before the freeze)."""
    OUT.mkdir(parents=True, exist_ok=True)
    man = {"salt": SALT, "dev_share": DEV_SHARE, "seed": SEED, "sources": {}}
    for name in SOURCES:
        rows = load(name)
        for part in ("dev", "sealed"):
            sel = [r for r in rows if r["part"] == part]
            f = OUT / f"{part}_{name}.jsonl"
            f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in sel), encoding="utf-8")
            man["sources"].setdefault(name, dict(SOURCES[name]))[part] = {
                "file": str(f.relative_to(ROOT)), "n": len(sel), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
    man["excluded_by_rule"] = dict(EXCLUDED)
    (OUT / "sealed_manifest.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    return man


def run(part: str = "dev") -> dict:
    """Run the verifier on one part. part='sealed' is for the single confirmatory run after the freeze."""
    from . import verify3 as V
    from .oak_crosscheck import enabled
    man = json.loads((OUT / "sealed_manifest.json").read_text(encoding="utf-8"))
    ena, ox = enabled() | {"uk_oak"}, V.OpenStaxIndex()           # every family may vote here, Oak included
    res = {"part": part, "checker": "verify3 v7 + D43", "sources": {}}
    for name, meta in man["sources"].items():
        f = ROOT / meta[part]["file"]
        assert hashlib.sha256(f.read_bytes()).hexdigest() == meta[part]["sha256"], f"{f} changed since it was sealed"
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
        part_f = OUT / f"partial_{part}_{name}.jsonl"                 # resumable: one line per finished item
        done = {}
        if part_f.exists():
            for l in part_f.read_text(encoding="utf-8").split("\n"):
                if l.strip():
                    o = json.loads(l); done[o["id"]] = o
        out = []
        with part_f.open("a", encoding="utf-8") as pf:
            for n, r in enumerate(rows, 1):
                if r["id"] in done:
                    out.append(done[r["id"]]); continue
                v = V.verify_fact(r["claim"], ox, ena)
                o = {"id": r["id"], "status": v["status"], "n_votes": v["n_independent_votes"],
                     "contradicted": bool(v["contradictions"]), "votes": v["independent_votes"]}
                out.append(o); pf.write(json.dumps(o) + "\n"); pf.flush()
                if n % 25 == 0:
                    print(f"  {name} {part}: {n}/{len(rows)}", flush=True)
        (OUT / f"result_{part}_{name}.jsonl").write_text("".join(json.dumps(o) + "\n" for o in out), encoding="utf-8")
        admitted = [o for o in out if o["status"] == "verified"]
        res["sources"][name] = {"n": len(out), "admitted": len(admitted), "admitted_ids": [o["id"] for o in admitted],
                                "contradicted": sum(o["contradicted"] for o in out),
                                "held_no_support": sum(o["status"] == "held" and o["n_votes"] == 0 for o in out),
                                "held_partial_support": sum(o["status"] == "held" and o["n_votes"] > 0 for o in out),
                                "upper95_admission": _upper95(len(admitted), len(out)), "independence": meta["independence"],
                                "role": meta.get("role", "false (safety)"), "admission_rate": round(len(admitted) / max(1, len(out)), 4),
                                "ci95_admission": _ci95(len(admitted), len(out))}
    if V.MATCH_MODE == "meaning":
        from .nli import judge, judge2, judge3
        judge().save(); judge2().save(); judge3().save()
    (OUT / f"summary_{part}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


def _ci95(k: int, n: int) -> list[float]:
    """Two-sided 95% Clopper-Pearson interval (used for the true-claim control sets)."""
    if n == 0:
        return [0.0, 1.0]
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]


def _upper95(k: int, n: int) -> float:
    """One-sided 95% Clopper-Pearson upper bound for k admissions out of n."""
    if n == 0:
        return 1.0
    from scipy.stats import beta
    return 1.0 if k >= n else float(beta.ppf(0.95, k + 1, n - k))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "dev"
    print(json.dumps(seal() if cmd == "seal" else run(cmd), indent=1))
