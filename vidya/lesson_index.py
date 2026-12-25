# Vidya Open — the lesson index behind "Find lessons" filters and the test builder (decision D55).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One compact row per English lesson (starter packs and England-curriculum courses), so the app can filter and sort every
lesson offline without downloading the course packs first. Loaded only when the learner opens "Find lessons".

Row (array, to keep the file small):
  [pack#, lesson id, title, level, age_lo, age_hi, field, key_stage#, year#, exam_board, tier, n_questions, has_picture,
   minutes, reading_grade, easy_sentences, checked_by, unit]
  key_stage#: 0 = not England curriculum, 1-4 = Key Stage 1-4. year#: 0 = none. checked_by: "o" Oak (official source),
  "3" three independent publishers, "p" still waiting (hidden from learners unless reviewer mode).
  minutes = reading time at 100 words a minute + half a minute per practice question (an estimate, shown as such).
  reading_grade = Flesch-Kincaid grade of the Standard text (vidya/readability.py).

Easy words: a list of every lesson with its subject, age, length and difficulty, so the app can find "short, easy science
lessons for ages 7-8 with practice questions" without the internet.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .readability import grade

ROOT = Path(__file__).resolve().parents[1]
AGE_BY_LEVEL = {0: (3, 6), 1: (6, 11), 2: (11, 14), 3: (14, 18), 4: (16, 19), 5: (18, 99), 6: (18, 99), 7: (21, 99), 8: (22, 99)}


def _ages(s: dict) -> tuple[int, int]:
    m = re.match(r"\s*(\d+)\s*[-–]\s*(\d+)", s.get("ages") or "")
    return (int(m.group(1)), int(m.group(2))) if m else AGE_BY_LEVEL.get(s.get("level", 3), (16, 99))


def _checked(p: dict, s: dict) -> str:
    v = s.get("verification") or {}
    if v.get("status") == "official-source":
        return "o"
    if v.get("status") == "verified":
        return "3"
    return "p" if p.get("requires_verification") else "o"


def build(packs: list[dict], out: Path | None = None) -> dict:
    out = out or ROOT / "app" / "data" / "lesson_index.json"
    plist, rows, boards = [], [], []
    for p in packs:
        if p.get("translation") or p.get("language") != "eng":
            continue
        pi = len(plist)
        plist.append({"id": p["id"], "title": p["title"], "lazy": p["id"].startswith(("oak-", "topics-"))})
        for s in p.get("skills") or []:
            e = s.get("england") or {}
            ks = int(re.search(r"\d", e.get("key_stage") or "0").group()) if e.get("key_stage") else 0
            yr = int(re.search(r"\d+", e.get("year") or "0").group()) if e.get("year") and re.search(r"\d+", e.get("year")) else 0
            b = e.get("exam_board") or ""
            if b and b not in boards:
                boards.append(b)
            body = " ".join(s.get("body") or [])
            nq = len(s.get("items") or [])
            lo, hi = _ages(s)
            st = (s.get("levels") or {}).get("easy_stats") or {}
            rows.append([pi, s["id"], s["title"], s.get("level", 0), lo, hi, s.get("field") or (p.get("isced_fields") or [""])[0],
                         ks, yr, b, e.get("tier") or "", nq, 1 if s.get("visual") or any(i.get("svg") for i in s.get("items") or []) else 0,
                         max(1, round(len(body.split()) / 100 + nq * 0.5)), round(grade(body), 1), st.get("rewritten", 0),
                         _checked(p, s), e.get("unit") or ""])
    data = {"format": "vidya-lesson-index/1", "fields": ["pack", "id", "title", "level", "age_lo", "age_hi", "field", "key_stage", "year",
            "exam_board", "tier", "n_questions", "has_picture", "minutes", "reading_grade", "easy_sentences", "checked_by", "unit"],
            "packs": plist, "rows": rows}
    out.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return {"lessons": len(rows), "packs": len(plist), "bytes": out.stat().st_size, "exam_boards": boards}
