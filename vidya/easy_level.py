# Vidya Open — the "Easy words" level: checked sentences rewritten more simply by a free open model, kept only if the meaning is unchanged.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D54. Three levels per lesson:

  Standard = the lesson text exactly as it is today (unchanged).
  Easy     = Standard, one sentence at a time: a sentence that is already easy for the lesson's age band is kept as it is;
             otherwise a free open model (Qwen2.5-1.5B-Instruct, Apache-2.0, run locally, greedy decoding) proposes a simpler
             version, which is KEPT only if ALL of these hold, else the original sentence stays:
               1. same meaning: all three NLI judges say each version entails the other (>= 0.95 both ways) and none finds a
                  contradiction (the "same" relation of curriculum_merge.relate, D48);
               2. every number identical;
               3. every subject word (glossary term) that was in the sentence is still there;
               4. easier: reading grade at least 1.0 lower, or at/below the age band's target grade, or the grade is not
                  higher and the words are clearly more common (mean wordfreq Zipf +0.25);
               6. every new word is common or at least as common as the rarest word it replaced, and no casual words
                  ("stuff", "info", ...) for learners aged 9 and over;
               5. not much longer (at most 4 more words) and a single plain answer (no echoed instructions).
  Deep     = built by vidya/deep_level.py from text the lesson already shows (no model).

Age awareness: the model is told the lesson's age band, and the "already easy" target grade depends on it
(target = max(2, youngest age - 6)), so a Year 1 sentence and a GCSE sentence are judged against different readers.

Resumable: results are appended to runs/easy/<pack>.jsonl after every batch, keyed by the SHA-256 of the original sentence;
re-running skips what is done. Writing and judging run in separate phases so the model and the judges never share memory.

Easy words: a small free AI suggests a simpler sentence; three other AIs must find no change in meaning, numbers and key
words must not change, and it must really be easier. If not, the learner sees the original sentence.
"""
from __future__ import annotations

import argparse
import gc
import glob
import hashlib
import json
import re
import time
from pathlib import Path

from .readability import grade, words

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "easy"
MODEL_ID = "Qwen/Qwen2.5-1.5B-Instruct"
MODEL_DIR = ROOT / "data" / "_cache" / "llm"
BATCH = 8
MAX_NEW = 70
MIN_DROP = 1.0
MAX_EXTRA_WORDS = 4
MIN_ZIPF_GAIN = 0.25      # "easier" also counts clearly more common words (mean word frequency up by 0.25 on the Zipf scale)
COMMON_ZIPF = 4.0          # a new word this common (wordfreq Zipf scale; 4 = about 10 per million words) is always allowed
CASUAL = {"stuff", "kids", "gonna", "wanna", "kinda", "cool", "okay", "ok", "info", "folks", "guys", "loads"}

SYS = ("You simplify sentences from school lessons. Make the sentence easier to read for the learners' age: use short, common, "
       "everyday words and short sentences. Never use a longer or rarer word than the original. Keep subject words that are listed. "
       "Keep exactly the same meaning and every number. Do not add or remove information. Reply with the simpler text only.")
SHOTS = [("Learners aged 11-12. Sentence: Photosynthesis enables plants to synthesise glucose utilising light energy.",
          "In photosynthesis, plants use light energy to make glucose."),
         ("Learners aged 14-15. Keep these subject words: tectonic plates. Sentence: Earthquakes predominantly occur at the boundaries of tectonic plates.",
          "Most earthquakes happen where tectonic plates meet."),
         ("Learners aged 6-7. Sentence: Mammals nourish their offspring with milk.", "Mammals feed their babies milk.")]


def sha(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def youngest(ages: str | None, level: int | None = None) -> int:
    m = re.match(r"\s*(\d+)", ages or "")
    if m:
        return int(m.group(1))
    return {0: 4, 1: 7, 2: 12, 3: 15, 4: 17}.get(level if level is not None else 3, 18)


def target_grade(ages: str | None, level: int | None = None) -> float:
    return float(max(2, youngest(ages, level) - 6))


def age_label(ages: str | None, level: int | None = None) -> str:
    return ages if ages and re.match(r"\d", ages) else ("adults" if youngest(ages, level) >= 18 else f"{youngest(ages, level)}+")


def _norm(s: str) -> str:
    return re.sub(r"[\s\-‐–]+", " ", s.lower()).strip()


def terms_in(sentence: str, glossary: list) -> list[str]:
    n = _norm(sentence)
    return [g["term"] for g in glossary or [] if g.get("term") and _norm(g["term"]) in n]


def clean_output(text: str) -> str:
    t = (text or "").strip().split("\n")[0].strip().strip('"“”').strip()
    return re.sub(r"^(simpler|sentence|answer)\s*:\s*", "", t, flags=re.I)


def numbers(s: str) -> list[str]:
    """The numbers in a sentence, including numbers written as words ('eight' -> '8'), as a sorted list."""
    from .curriculum_merge import digits
    return sorted(re.findall(r"\d+(?:[.,]\d+)?", digits(s or "").replace(",", "")))


def split_sentences(par: str) -> list[str]:
    """Split a paragraph into sentences (a full stop, ! or ? followed by a space and a capital letter or digit)."""
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"“(])", (par or "").strip())
    return [x for x in parts if x.strip()]


def _wset(s: str) -> list[str]:
    return [w.lower() for w in words(s)]


def mean_zipf(s: str) -> float:
    from wordfreq import zipf_frequency as zf
    ws = _wset(s)
    return sum(zf(w, "en") for w in ws) / len(ws) if ws else 0.0


def everyday_words(orig: str, new: str, terms: list[str]) -> bool:
    """Every word the rewrite introduces must be common (Zipf >= 4.0) or at least as common as the rarest word it removed.
    Subject words (glossary terms) are exempt. Word frequencies: wordfreq (Speer, 2022), English."""
    from wordfreq import zipf_frequency as zf
    o, n = set(_wset(orig)), set(_wset(new))
    exempt = {w for t in terms for w in _wset(t)}
    removed = [zf(w, "en") for w in o - n - exempt]
    floor = min([COMMON_ZIPF] + removed) if removed else COMMON_ZIPF
    return all(zf(w, "en") >= floor for w in n - o - exempt)


def accept(orig: str, new: str, rel: dict, terms: list[str], target: float, youngest_age: int = 12) -> tuple[bool, str]:
    if not new or new.lower().startswith(("learners aged", "young learners")):
        return False, "no plain answer"
    if _norm(new) == _norm(orig):
        return False, "unchanged"
    if rel.get("rel") != "same":
        return False, "meaning not confirmed"
    if numbers(orig) != numbers(new):
        return False, "numbers changed"
    if any(_norm(t) not in _norm(new) for t in terms):
        return False, "subject word lost"
    go, gn = grade(orig), grade(new)
    more_common = gn <= go and mean_zipf(new) >= mean_zipf(orig) + MIN_ZIPF_GAIN
    if not (gn <= go - MIN_DROP or gn <= target or more_common):
        return False, "not easier"
    if len(words(new)) > len(words(orig)) + MAX_EXTRA_WORDS:
        return False, "too long"
    if not everyday_words(orig, new, terms):
        return False, "rarer word introduced"
    if youngest_age >= 9 and (set(_wset(new)) - set(_wset(orig))) & CASUAL:
        return False, "too casual for the age"
    return True, "kept"


# ---------------------------------------------------------------- work list
def lessons(scope: str):
    """Yield (pack_id, skill) for English lessons in scope: 'starter', 'oak' or 'all'."""
    files = []
    if scope in ("starter", "all"):
        files += sorted(f for f in glob.glob(str(ROOT / "packs/*-en.json")))
    if scope in ("oak", "all"):
        files += sorted(glob.glob(str(ROOT / "packs/oak-*.json")))
    for f in files:
        p = json.loads(Path(f).read_text(encoding="utf-8"))
        for s in p["skills"]:
            yield p["id"], s


def work_items(scope: str):
    for pid, s in lessons(scope):
        tg = target_grade(s.get("ages"), s.get("level"))
        for j, par in enumerate(s.get("body") or []):
            for k, x in enumerate(split_sentences(par)):     # one sentence at a time; "i" = paragraph, "k" = sentence in it
                yield {"pack": pid, "lesson": s["id"], "i": j, "k": k, "sha": sha(x), "orig": x, "ages": age_label(s.get("ages"), s.get("level")),
                       "target": tg, "terms": terms_in(x, s.get("glossary")), "young": youngest(s.get("ages"), s.get("level"))}


def done_keys(pack: str) -> set:
    f = OUT / f"{pack}.jsonl"
    if not f.exists():
        return set()
    return {json.loads(l)["sha"] + "|" + json.loads(l)["lesson"] for l in f.read_text(encoding="utf-8").splitlines() if l.strip()}


# ---------------------------------------------------------------- model + judges
def _model():
    import torch
    from huggingface_hub import snapshot_download
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(max(1, torch.get_num_threads()))
    path = snapshot_download(MODEL_ID, cache_dir=str(MODEL_DIR), allow_patterns=["*.json", "*.safetensors", "*.txt", "LICENSE*"])
    tok = AutoTokenizer.from_pretrained(path)
    tok.padding_side = "left"
    m = AutoModelForCausalLM.from_pretrained(path, dtype=torch.bfloat16).eval()
    return tok, m, path


def _prompt(tok, it: dict) -> str:
    msgs = [{"role": "system", "content": SYS}]
    for u, a in SHOTS:
        msgs += [{"role": "user", "content": u}, {"role": "assistant", "content": a}]
    keep = f" Keep these subject words: {', '.join(it['terms'])}." if it["terms"] else ""
    msgs.append({"role": "user", "content": f"Learners aged {it['ages']}.{keep} Sentence: {it['orig']}"})
    return tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)


def generate(items: list[dict]) -> list[str]:
    import torch
    tok, m, _ = _model()
    out = []
    for i in range(0, len(items), BATCH):
        b = items[i:i + BATCH]
        enc = tok([_prompt(tok, it) for it in b], return_tensors="pt", padding=True)
        with torch.no_grad():
            g = m.generate(**enc, max_new_tokens=MAX_NEW, do_sample=False)
        out += [clean_output(tok.decode(r[enc["input_ids"].shape[1]:], skip_special_tokens=True)) for r in g]
    del m
    gc.collect()
    return out


# ---------------------------------------------------------------- run
def run(scope: str = "starter", limit: int | None = None, chunk: int = 160, seconds: float | None = None) -> dict:
    """Process up to `limit` new sentences (None = all), in chunks; stop early after `seconds`. Returns counts for this call."""
    from .curriculum_merge import default_judges, relate
    OUT.mkdir(parents=True, exist_ok=True)
    t0, n_new, counts = time.time(), 0, {}
    done = {}
    pending = []
    for it in work_items(scope):
        if it["pack"] not in done:
            done[it["pack"]] = done_keys(it["pack"])
        if it["sha"] + "|" + it["lesson"] in done[it["pack"]]:
            continue
        pending.append(it)
        if limit is not None and len(pending) >= limit:
            break
    while pending and (seconds is None or time.time() - t0 < seconds):
        part, pending = pending[:chunk], pending[chunk:]
        easy = [it for it in part if grade(it["orig"]) <= it["target"]]
        hard = [it for it in part if grade(it["orig"]) > it["target"]]
        cands = generate(hard) if hard else []
        rels = relate([(it["orig"], c or ".") for it, c in zip(hard, cands)], default_judges()) if hard else []
        gc.collect()
        rows = []
        for it in easy:
            rows.append({**{k: it[k] for k in ("pack", "lesson", "i", "k", "sha", "orig", "ages", "target")}, "easy": it["orig"],
                         "status": "already easy", "grade_orig": grade(it["orig"]), "grade_easy": grade(it["orig"])})
        for it, c, r in zip(hard, cands, rels):
            ok, why = accept(it["orig"], c, r, it["terms"], it["target"], it["young"])
            rows.append({**{k: it[k] for k in ("pack", "lesson", "i", "k", "sha", "orig", "ages", "target", "terms", "young")}, "candidate": c,
                         "easy": c if ok else it["orig"], "status": "rewritten" if ok else "kept original", "why": why,
                         "grade_orig": grade(it["orig"]), "grade_easy": grade(c if ok else it["orig"]),
                         "e_ab": r.get("e_ab"), "e_ba": r.get("e_ba"), "c_any": r.get("c_any")})
        by = {}
        for r in rows:
            by.setdefault(r["pack"], []).append(r)
            counts[r["status"]] = counts.get(r["status"], 0) + 1
        for pid, rs in by.items():
            with (OUT / f"{pid}.jsonl").open("a", encoding="utf-8") as fh:
                for r in rs:
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        n_new += len(part)
    return {"scope": scope, "processed_now": n_new, "left_in_scope_estimate": len(pending), "counts_now": counts,
            "seconds": round(time.time() - t0, 1), "model": MODEL_ID}


def regate() -> dict:
    """Re-apply the CURRENT acceptance rules to every stored candidate (no model, no judges: the judges' stored scores are
    reused). Used when a rule is made stricter; a rule can only remove rewrites, never add text that was not judged."""
    from .curriculum_merge import CONTRA_ANY, ENTAIL_MIN
    changed = 0
    for f in sorted(OUT.glob("*.jsonl")):
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        for r in rows:
            if r["status"] == "already easy":
                continue
            rel = {"rel": "same" if min(r.get("e_ab") or 0, r.get("e_ba") or 0) >= ENTAIL_MIN and (r.get("c_any") or 0) < CONTRA_ANY else "other"}
            terms = r.get("terms") or []
            ok, why = accept(r["orig"], r.get("candidate") or "", rel, terms, r["target"], r.get("young", youngest(r["ages"])))
            new_status = "rewritten" if ok else "kept original"
            if new_status != r["status"]:
                changed += 1
            r.update({"status": new_status, "why": why, "easy": r["candidate"] if ok else r["orig"],
                      "grade_easy": grade(r["candidate"] if ok else r["orig"])})
        f.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return {"changed": changed}


def summary() -> dict:
    """Totals over everything done so far, overall and by age band."""
    tot, by_age, why = {}, {}, {}
    drops = []
    for f in sorted(OUT.glob("*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            if not l.strip():
                continue
            r = json.loads(l)
            tot[r["status"]] = tot.get(r["status"], 0) + 1
            yy = r.get("young", youngest(r["ages"]))
            a = by_age.setdefault("young (under 9)" if yy < 9 else ("middle (9-13)" if yy < 14 else "older (14+ and adults)"), {})
            a[r["status"]] = a.get(r["status"], 0) + 1
            if r["status"] == "kept original":
                why[r["why"]] = why.get(r["why"], 0) + 1
            if r["status"] == "rewritten":
                drops.append(r["grade_orig"] - r["grade_easy"])
    drops.sort()
    med = drops[len(drops) // 2] if drops else None
    res = {"model": MODEL_ID, "totals": tot, "by_age_group": dict(sorted(by_age.items())), "kept_original_reasons": why,
           "median_grade_drop_when_rewritten": round(med, 2) if med is not None else None}
    (OUT / "summary.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Build the Easy level (resumable).")
    ap.add_argument("--scope", default="starter", choices=["starter", "oak", "all"])
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--seconds", type=float, default=None)
    a = ap.parse_args()
    print(json.dumps(run(a.scope, a.limit, seconds=a.seconds), indent=1))
    print(json.dumps(summary(), indent=1))
