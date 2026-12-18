# Vidya Open: Sweden's upper secondary subjects (gymnasieskolan) as a topic map (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: Skolverket (Swedish National Agency for Education), Syllabus API https://api.skolverket.se/syllabus/v1 (open
data). Only subjects in force (no cancellation date) with Skolverket's own English subject name are used; course texts
are in Swedish and are not used.

Rule (fixed before linking): one topic per upper secondary subject (school type GY), ISCED level 3, named by its
official English name. Language subjects (mother tongues, modern languages, sign language, Swedish, English, Latin,
Greek and national minority languages) are left out: Vidya Open teaches languages in its separate language courses. Field: the ISCED-F detailed field whose name is closest in meaning to the English subject name
(cosine of all-MiniLM-L6-v2 embeddings), recorded with its similarity.

Usage: python3 scripts/curricula/se_gy.py
"""
from __future__ import annotations

import json
import os
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "se"
OUT = ROOT / "data" / "curricula" / "se_gy.json"
os.environ.setdefault("HF_HUB_OFFLINE", "1")


def main() -> None:
    from sentence_transformers import SentenceTransformer
    boxes = json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["boxes"]
    fnames = [f"{b['name']} ({b['narrow']})" for b in boxes]
    subs = []
    for f in sorted(SRC.glob("GY_*.json")):
        s = json.loads(f.read_text(encoding="utf-8")).get("subject") or {}
        if s.get("englishName") and not s.get("canceledDate"):
            subs.append(s)
    m = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    a = m.encode([s["englishName"] for s in subs], normalize_embeddings=True)
    b = m.encode(fnames, normalize_embeddings=True)
    sim = a @ b.T
    topics, seen = [], set()
    for i, s in enumerate(subs):
        name = s["englishName"].strip()
        if name.lower() in seen or re.match(r"(?i)(mother tongue|modern languages|.*sign language|swedish|english|latin|greek|finnish|sami|meänkieli|romani|yiddish)", name):
            continue
        seen.add(name.lower())
        j = int(sim[i].argmax())
        topics.append({"code": "SE-GY-" + s["code"], "isced_level": 3, "field": boxes[j]["field"], "field_similarity": round(float(sim[i, j]), 3),
                       "label": name, "topic": name})
    out = {"curriculum": "Sweden: upper secondary school subjects (gymnasieskolan), English subject names", "country": "SE",
           "publisher": "Skolverket", "licence": "open data (Skolverket Syllabus API)", "source_document": {"api": "https://api.skolverket.se/syllabus/v1/subjects?schooltype=GY",
           "retrieved_utc": "2026-12-18"}, "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "official English subject names", "topics_by_field": dict(Counter(t["field"] for t in topics)),
           "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(topics), "topics")


if __name__ == "__main__":
    main()
