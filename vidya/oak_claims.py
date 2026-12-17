# Vidya Open: sorting Oak key points into kinds of sentence, so the cross-check rate is read correctly (exploratory, decision D36)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
Why this exists
---------------
Only a small share of Oak key points are confirmed by other publishers. Before reading that as "Oak is unsupported", the
key points have to be sorted by what kind of sentence they are, because an outside publisher can only confirm a
**standalone factual claim**. Three kinds are counted:

- `statement`  a sentence about the world that another publisher could state too
               ("Acceleration is equal to the gradient of a velocity-time graph.")
- `classroom`  a sentence about what a learner or class does, or what can be used in a lesson; it names the learner or the
               class ("we", "you", "pupils"), tells them how to do something ("How to spell..."), or says a method "can be
               used to" or "can help". A publisher writing about the world need not write such a sentence at all.

Only two kinds are used. An earlier version also tried to mark sentences that are not full sentences, by looking for a verb
from a word list; the list missed ordinary verbs ("feels", "creates", "combines") and mislabelled good sentences, so it was
removed rather than patched. Sorting by a list of verbs is not reliable enough to report.

The rules are plain word patterns, listed below, applied in order; nothing is learned or guessed, and the kind of every
key point is written out so anyone can disagree with a particular line. This sorting changes **nothing** that a learner
sees: it only splits the reported number. It is exploratory and is reported as such.

In plain words: we separate "the Earth goes round the Sun" from "we can use a number line to count on", because only the
first is the sort of sentence another publisher would write.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "oak" / "key_point_kinds.json"

CLASSROOM = (
    r"^how to\b",                                     # "How to spell the common exception words"
    r"\b(we|our|us|you|your|i)\b",                    # about the class or the learner
    r"\b(can|could|may|might|should|must) be used\b",
    r"\bcan help\b|\bhelps? (you|us|me)\b",
    r"^(use|write|read|draw|find|make|practise|practice|remember|try|think|discuss|explain|describe|identify|label|sort|match|count|add|subtract|multiply|divide|measure|compare|choose|check|say|listen|look|watch|plan|create|design|build|solve)\b",
    r"\b(lesson|classroom|pupils?|students?|teacher)\b",
)
def kind(s: str) -> str:
    t = " " + re.sub(r"\s+", " ", s.strip().lower()) + " "
    for p in CLASSROOM:
        if re.search(p, t.strip(), re.I):
            return "classroom"
    return "statement"


def build() -> dict:
    from .provenance import sha256_bytes
    rows = [json.loads(l) for l in (ROOT / "data" / "oak" / "lessons.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    kinds, counts = {}, {"statement": 0, "classroom": 0}
    for r in rows:
        for k in r["key_points"]:
            kd = kind(k)
            kinds[sha256_bytes(k.encode())] = kd
            counts[kd] += 1
    examples = {c: [] for c in counts}
    for r in rows:
        for k in r["key_points"]:
            c = kinds[sha256_bytes(k.encode())]
            if len(examples[c]) < 5:
                examples[c].append(k)
    out = {"about": "Kinds of Oak key point (exploratory; rules in vidya/oak_claims.py). Changes nothing a learner sees.",
           "key_points": sum(counts.values()), "counts": counts, "examples": examples, "by_fact_sha256": kinds}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return {k: v for k, v in out.items() if k != "by_fact_sha256"}


def crosscheck_by_kind() -> dict:
    """Cross-check results split by kind of sentence (reads runs/oak/crosscheck.jsonl and the file written by build())."""
    if not OUT.exists() or not (ROOT / "runs" / "oak" / "crosscheck.jsonl").exists():
        return {}
    kinds = json.loads(OUT.read_text(encoding="utf-8"))["by_fact_sha256"]
    rows = [json.loads(l) for l in (ROOT / "runs" / "oak" / "crosscheck.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    out = {}
    for r in rows:
        k = kinds.get(r["fact_sha256"], "unknown")
        d = out.setdefault(k, {"checked": 0, "one_or_more": 0, "three_or_more": 0, "contradicted": 0})
        d["checked"] += 1
        d["one_or_more"] += r["n_other_families"] >= 1
        d["three_or_more"] += r["n_other_families"] >= 3
        d["contradicted"] += r["contradictions"] > 0
    return out


if __name__ == "__main__":
    print(json.dumps(build()["counts"]))
    print(json.dumps(crosscheck_by_kind(), indent=1))
