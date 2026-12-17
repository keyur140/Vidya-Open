# Vidya Open: the lesson standard (decision D21) and its checks
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every lesson, in every subject, has the same shape:
  1. What you will learn (objectives)      4. Common mistakes, each with the correct idea
  2. Explanation (standard, easy, deeper)  5. Key facts: short standard textbook statements, each checked by publishers
  3. Worked example, step by step          6. Remember (one-sentence summary) and a quick check (lesson quiz)
plus a picture, a picture word list where useful, and practice. `check(skill)` returns the list of missing parts."""
from __future__ import annotations

from .standard_maths import M
from .standard_subjects_a import A
from .standard_subjects_b import B

SUBJECT_STANDARD = {**A, **B}

# D46 (21 Nov 2026): common-mistake lines are written as gerund fragments ("Thinking clear water is always safe."). Machine
# translation drops the "Thinking", so the line turns into a flat statement of the false idea (seen on a phone in Hindi and
# Gujarati). Each line is therefore rewritten as a full sentence: "Some people think clear water is always safe." The verb table
# comes from Princeton WordNet 3.0 and is kept in data/gerund_base.json so a build never needs the WordNet cache.
import json as _json
from pathlib import Path as _Path
_GER = _json.loads((_Path(__file__).resolve().parents[1] / "data" / "gerund_base.json").read_text(encoding="utf-8"))["table"]
_ADV = ("always", "never", "often", "only")


def as_sentence(m: str) -> str:
    w = m.split(" ", 2)
    if w and w[0].lower() in _GER:
        return "Some people " + _GER[w[0].lower()] + m[len(w[0]):]
    if len(w) > 1 and w[0].lower() in _ADV and w[1].lower() in _GER:
        return "Some people " + w[0].lower() + " " + _GER[w[1].lower()] + m[len(w[0]) + 1 + len(w[1]):]
    return m
SHAPE = ("objectives", "body", "example", "mistakes", "facts", "summary", "visual", "items")


def for_maths(skill: dict) -> dict:
    s = M[skill["id"]]
    return {"objectives": s["objectives"], "mistakes": [{"mistake": as_sentence(a), "fix": b} for a, b in s["mistakes"]], "summary": s["summary"], "facts": s["facts"]}


def for_subject(lesson_id: str) -> dict:
    obj, mis, summ = SUBJECT_STANDARD[lesson_id]
    return {"objectives": obj, "mistakes": [{"mistake": as_sentence(a), "fix": b} for a, b in mis], "summary": summ}


def check(skill: dict, needs_items: bool = True) -> list[str]:
    missing = [k for k in SHAPE if not skill.get(k) and (k != "items" or needs_items)]
    ex = skill.get("example") or {}
    if not (ex.get("q") and ex.get("a")):
        missing.append("example.q/a")
    if any(not (m.get("mistake") and m.get("fix")) for m in skill.get("mistakes") or []):
        missing.append("mistake without correction")
    return missing
