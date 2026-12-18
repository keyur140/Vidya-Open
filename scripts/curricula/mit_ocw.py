# Vidya Open: MIT OpenCourseWare course titles as a topic map for ISCED levels 6 and 7 (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: MIT OpenCourseWare (https://ocw.mit.edu; robots.txt allows all; course pages listed by its sitemap). Course
material is CC BY-NC-SA 4.0, so only course TITLES, levels and topic tags are used; course descriptions stay in the
local cache (data/_cache/curricula_src/ocw/courses.jsonl) and are used for merging only.

Rule (fixed before linking): one topic per course. Level: "Graduate" only -> ISCED 7; "Undergraduate" (also when listed
with Graduate) -> ISCED 6; other levels (high school, non-credit) are left out. Repeated offerings of one course
(same title) count once. Language courses are left out (Vidya Open teaches languages in separate courses). Field: by department (DEPT), else by first topic tag (TAG), else left out.

Usage: python3 scripts/curricula/mit_ocw.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "ocw" / "courses.jsonl"
OUT = ROOT / "data" / "curricula" / "mit_ocw.json"
TEXT = ROOT / "data" / "_cache" / "curricula_src" / "ocw" / "topics_text.json"
DEPT = {"Aeronautics and Astronautics": "0716", "Anthropology": "0314", "Architecture": "0731", "Biological Engineering": "0512",
        "Biology": "0511", "Brain and Cognitive Sciences": "0313", "Chemical Engineering": "0711", "Chemistry": "0531",
        "Civil and Environmental Engineering": "0732", "Comparative Media Studies/Writing": "0321", "Earth, Atmospheric, and Planetary Sciences": "0532",
        "Economics": "0311", "Electrical Engineering and Computer Science": "0613", "Engineering Systems Division": "0413",
        "Global Languages": "0231", "Health Sciences and Technology": "0912", "History": "0222", "Institute for Data, Systems, and Society": "0542",
        "Linguistics and Philosophy": "0223", "Literature": "0232", "Management": "0413", "Materials Science and Engineering": "0722",
        "Mathematics": "0541", "Mechanical Engineering": "0715", "Media Arts and Sciences": "0211", "Music and Theater Arts": "0215",
        "Nuclear Science and Engineering": "0713", "Physics": "0533", "Political Science": "0312", "Science, Technology, and Society": "0314",
        "Urban Studies and Planning": "0731", "Women's and Gender Studies": "0314", "Writing and Humanistic Studies": "0232",
        "Concourse": "0011", "Experimental Study Group": "0011", "Edgerton Center": "0714", "Supplemental Resources": "",
        "Sloan School of Management": "0413", "Comparative Media Studies": "0321", "Physical Education and Recreation": "1014",
        "Aerospace Studies": "1031", "Music": "0215", "Theater Arts": "0215", "Military Science": "1031", "Naval Science": "1031", "Athletics, Physical Education and Recreation": "1014"}
TAG = {"Mathematics": "0541", "Physics": "0533", "Chemistry": "0531", "Biology": "0511", "Engineering": "0715", "Computer Science": "0613",
       "Economics": "0311", "Business": "0413", "Humanities": "0222", "Social Science": "0314", "Health and Medicine": "0912",
       "Energy": "0713", "Education": "0111", "Fine Arts": "0213", "Teaching and Education": "0111"}


def main() -> None:
    rows = [json.loads(x) for x in SRC.read_text(encoding="utf-8").splitlines() if x.strip()]
    topics, texts, seen, left = [], {}, set(), Counter()
    for r in rows:
        lv = 7 if r["levels"] == ["Graduate"] else 6 if "Undergraduate" in r["levels"] else None
        if lv is None:
            left["level"] += 1
            continue
        title = re.sub(r"\s+", " ", r["title"]).strip()
        key = (title.lower(), lv)
        if key in seen:
            left["repeat offering"] += 1
            continue
        seen.add(key)
        if r["department"] in ("Global Studies and Languages", "Global Languages"):
            left["language course"] += 1                      # languages are taught in Vidya Open's separate language courses
            continue
        f = DEPT.get(r["department"]) or next((TAG[t] for t in r["topics"] if t in TAG), "")
        if not f:
            left["no field"] += 1
            continue
        code = "OCW-" + r["slug"][:80]
        texts[code] = title + ". " + "; ".join(r["topics"]) + ". " + r["description"][:600]
        topics.append({"code": code, "isced_level": lv, "field": f, "label": title, "department": r["department"]})
    TEXT.write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
    out = {"curriculum": "MIT OpenCourseWare course titles (levels 6 and 7)", "country": "world", "publisher": "Massachusetts Institute of Technology",
           "licence": "CC BY-NC-SA 4.0 (titles only; descriptions in the local cache)", "source_document": {"sitemap": "https://ocw.mit.edu/sitemap.xml",
           "retrieved_utc": "2026-12-18", "course_pages": len(rows), "left_out": dict(left)},
           "text_in_cache": "data/_cache/curricula_src/ocw/topics_text.json",
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "course titles", "topics_by_level": dict(Counter(t["isced_level"] for t in topics)),
           "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(topics), "topics", out["topics_by_level"], dict(left), Counter(r["department"] for r in rows if not DEPT.get(r["department"])).most_common(8))


if __name__ == "__main__":
    main()
