# Vidya Open: South Africa's CAPS (grades R-12) as a topic map, from the annual teaching plans (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: Department of Basic Education, Curriculum and Assessment Policy Statements (CAPS), English versions of the
non-language subjects, from https://www.education.gov.za (no robots.txt restriction). The reuse licence is not stated,
so the PDF wording stays in the local cache; the committed map holds subject, grade, topic NAME and document address.

Rule (fixed before linking): one topic per distinct topic name in a "Topic" column of a subject's teaching-plan tables,
per grade band. A grade read from a page heading outside the document's phase is ignored. Level: grade R -> ISCED 0; grades 1-6 -> 1; 7-9 -> 2; 10-12 -> 3. Field: by subject (SUBJ).
Topic names shorter than 3 characters, week numbers, and "revision", "examination", "assessment", "test" rows are left out.

Usage: python3 scripts/curricula/za_caps.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "za"
OUT = ROOT / "data" / "curricula" / "za_caps.json"
TEXT = SRC / "topics_text.json"
SUBJ = {"Accounting": "0411", "Agricultural Management Practices": "0811", "Agricultural Science": "0811", "Agricultural Technology": "0811",
        "Business Studies": "0413", "Civil Technology": "0732", "Computer Applications Technology": "0611", "Consumer Studies": "1011",
        "Dance Studies": "0215", "Design Studies": "0212", "Dramatic Arts": "0215", "Economics": "0311", "Electrical Technology": "0713",
        "Engineering Graphics and Design": "0715", "Equine Studies": "0811", "Geography": "0532", "Hospitality Studies": "1013",
        "Information Technology": "0613", "Life Orientation": "0031", "Life Sciences": "0511", "Marine Sciences": "0521",
        "Maritime Economics": "1041", "Mathematical Literacy": "0541", "Mathematics": "0541", "Mechanical Technology": "0715",
        "Music": "0215", "Nautical Science": "1041", "Physical Sciences": "0533", "Religion Studies": "0221", "Sport and Exercise Science": "1014",
        "Technical Mathematics": "0541", "Technical Sciences": "0533", "Technical: Civil Technology": "0732",
        "Technical: Electrical Technology": "0713", "Technical: Mechanical Technology": "0715", "Tourism": "1015", "Visual Arts": "0213",
        "History": "0222", "Life Skills": "0031", "Natural Sciences": "0511", "Natural Sciences and Technology": "0511", "Technology": "0715",
        "Social Sciences": "0222", "Economic and Management Sciences": "0413", "Creative Arts": "0213", "Coding and Robotics": "0613"}
SKIP = re.compile(r"(?i)^(\d+|week.*|term.*|topic.*|revision.*|exam.*|assessment.*|test.*|consolidation.*|formal assessment.*|tasks?.*|"
                  r"practical assessment.*|pat.*|controlled test.*|mid-year.*|end-of-year.*|school-based.*|content.*|skills?)$")


def level_of(grade: int) -> int:
    return 0 if grade == 0 else 1 if grade <= 6 else 2 if grade <= 9 else 3


def subject_of(title: str) -> str:
    for k in sorted(SUBJ, key=len, reverse=True):
        if title.lower().startswith(k.lower()) or k.lower() in title.lower():
            return k
    return ""


def main() -> None:
    import pdfplumber
    docs = json.loads((SRC / "caps_selected.json").read_text(encoding="utf-8"))
    topics, texts, used = [], {}, []
    for d in docs:
        f = SRC / d.get("file", "")
        if not d.get("file") or not f.exists():
            continue
        subj = subject_of(d["title"]) or subject_of(d["module"])
        if not subj:
            continue
        seen = set()
        n0 = len(topics)
        grade = None
        default = {"FET": 10, "Senior": 7, "Intermediate": 4, "Foundation": 1}[d["phase"]]
        if "Grade R" in d["module"]:
            default = 0
        with pdfplumber.open(f) as pdf:
            for page in pdf.pages:
                txt = page.extract_text() or ""
                m = re.findall(r"\b(?:GRADE|Grade)\s+(R|\d{1,2})\b", txt[:400])
                if m:
                    g = m[0]
                    grade = 0 if g.upper() == "R" else int(g)
                for tb in page.extract_tables() or []:
                    if not tb or not tb[0]:
                        continue
                    head = [(c or "").strip().lower() for c in tb[0]]
                    col = next((i for i, h in enumerate(head) if h.startswith("topic") or h == "topics" or h.startswith("content area")), None)
                    if col is None:
                        continue
                    ccol = next((i for i, h in enumerate(head) if "content" in h and i != col), None)
                    for row in tb[1:]:
                        if col >= len(row):
                            continue
                        name = re.sub(r"^\d+(\.\d+)*[.)]?\s+", "", re.sub(r"\s+", " ", (row[col] or "")).strip(" :•-"))
                        if len(name) < 3 or SKIP.match(name) or len(name) > 120:
                            continue
                        lo, hi = {"FET": (10, 12), "Senior": (7, 9), "Intermediate": (4, 6), "Foundation": (0, 3)}[d["phase"]]
                        gr = grade if grade is not None and lo <= grade <= hi else default
                        lv = level_of(gr)
                        key = (name.lower(), lv)
                        if key in seen:
                            continue
                        seen.add(key)
                        code = f"ZA-{re.sub(r'[^A-Za-z]', '', subj)[:12]}-{lv}-{len(topics) - n0 + 1:03d}"
                        content = re.sub(r"\s+", " ", (row[ccol] or "") if ccol is not None and ccol < len(row) else "")[:600]
                        texts[code] = f"{subj}: {name}. {content}"
                        topics.append({"code": code, "subject": subj, "grade_band": d["phase"], "isced_level": lv, "field": SUBJ[subj], "label": f"{subj}: {name}"})
        used.append({"phase": d["phase"], "title": d["title"], "url": d["url"], "file": d["file"], "sha256": d.get("sha256", ""), "topics": len(topics) - n0})
        print(d["phase"], d["title"], len(topics) - n0, flush=True)
    TEXT.write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
    out = {"curriculum": "South Africa: Curriculum and Assessment Policy Statements (CAPS), grades R-12, non-language subjects", "country": "ZA",
           "publisher": "Department of Basic Education", "licence": "not stated: PDF wording kept in the local cache only",
           "source_document": {"pages": ["https://www.education.gov.za/Curriculum/CurriculumAssessmentPolicyStatements(CAPS).aspx"], "documents": used,
                               "retrieved_utc": "2026-12-18"},
           "text_in_cache": "data/_cache/curricula_src/za/topics_text.json",
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted topic names", "topics_by_level": dict(sorted(Counter(t["isced_level"] for t in topics).items())),
           "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(topics), "topics", out["topics_by_level"])


if __name__ == "__main__":
    main()
