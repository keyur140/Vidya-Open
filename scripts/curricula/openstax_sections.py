# Vidya Open: OpenStax textbook sections as a topic map for ISCED levels 5 and 6 (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: OpenStax (Rice University) textbooks, CC BY 4.0, the 51 books already saved for the three-source fact check
(data/_cache/openstax/, D64). Only section TITLES are used as topics; the book text is not copied.

Rule (fixed before linking): one topic per numbered section of a book. Left out: front and back matter, chapter
introductions, reviews, exercises, key terms, summaries, scenarios, student samples and career pages.
Level: books for preparatory and first college courses (prealgebra, elementary and intermediate algebra, college algebra,
college success, contemporary mathematics, workplace software skills, writing guide, healthcare foundations) -> ISCED 5;
all other books -> ISCED 6. Field: by book (BOOK below); a section title is the topic, the book name its context.

Usage: python3 scripts/curricula/openstax_sections.py
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "openstax"
OUT = ROOT / "data" / "curricula" / "openstax_sections.json"
LEVEL5 = {"prealgebra-2e", "elementary-algebra-2e", "intermediate-algebra-2e", "college-algebra-2e", "college-success-2e",
          "contemporary-mathematics", "workplace-software-skills", "writing-guide", "healthcare-foundations"}
BOOK = {"algebra-and-trigonometry-2e": "0541", "american-government-4e": "0312", "anatomy-and-physiology-2e": "0912", "astronomy-2e": "0533",
        "biology-2e": "0511", "business-ethics": "0413", "calculus-volume-1": "0541", "calculus-volume-2": "0541", "calculus-volume-3": "0541",
        "chemistry-2e": "0531", "chemistry-atoms-first-2e": "0531", "college-algebra-2e": "0541", "college-success-2e": "0031",
        "concepts-biology": "0511", "contemporary-mathematics": "0541", "elementary-algebra-2e": "0541", "entrepreneurship": "0413",
        "healthcare-foundations": "0913", "intermediate-algebra-2e": "0541", "introduction-anthropology": "0314",
        "introduction-intellectual-property": "0421", "introduction-philosophy-2e": "0223", "introduction-political-science": "0312",
        "introduction-python-programming": "0613", "introduction-sociology-3e": "0314", "introductory-business-statistics-2e": "0542",
        "introductory-statistics-2e": "0542", "lifespan-development": "0313", "microbiology": "0511", "organic-chemistry": "0531",
        "physics": "0533", "prealgebra-2e": "0541", "precalculus-2e": "0541", "principles-data-science": "0542", "principles-economics-3e": "0311",
        "principles-finance-2e": "0412", "principles-financial-accounting": "0411", "principles-macroeconomics-3e": "0311",
        "principles-managerial-accounting": "0411", "principles-marketing": "0414", "principles-microeconomics-3e": "0311",
        "psychology-2e": "0313", "statistics": "0542", "university-physics-volume-1": "0533", "university-physics-volume-2": "0533",
        "university-physics-volume-3": "0533", "us-history": "0222", "workplace-software-skills": "0611", "world-history-volume-1": "0222",
        "world-history-volume-2": "0222", "writing-guide": "0232"}
SKIP = re.compile(r"(?i)^(preface|introduction|key terms|key equations|chapter (review|summary|scenario)|summary|review questions|critical thinking|"
                  r".*exercises|problems|glossary|index|references|appendix|answer key|conceptual questions|additional problems|challenge problems|"
                  r"homework|check your understanding|bringing it together|formula review|practice|solutions|key concepts|chapter scenario|"
                  r"annotated student sample|glance at|careers? in|spotlight on|portrait of|writing process|further research|"
                  r"how can this book|unit introduction|in the spotlight|chapter opener|chapter outline|the periodic table|units|conversion factors|.*\bproject\b)")


def main() -> None:
    topics, books = [], []
    for f in sorted(SRC.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        slug = f.stem
        if slug not in BOOK:
            continue
        n = 0
        seen = set()
        for mid, m in d["modules"].items():
            t = re.sub(r"\s+", " ", m.get("title") or "").strip()
            if not t or SKIP.match(t) or t.lower() in seen:
                continue
            seen.add(t.lower())
            n += 1
            topics.append({"code": f"OS-{slug}-{mid}", "book": slug, "isced_level": 5 if slug in LEVEL5 else 6, "field": BOOK[slug],
                           "label": t, "topic": f"{t} ({slug.replace('-', ' ')})"})
        books.append({"book": slug, "url": d.get("url"), "licence": d.get("licence"), "sections": n,
                      "sha256": __import__("hashlib").sha256(f.read_bytes()).hexdigest()})
    out = {"curriculum": "OpenStax college textbooks, section titles (levels 5 and 6)", "country": "world", "publisher": "OpenStax, Rice University",
           "licence": "CC BY 4.0 (titles only)", "source_document": {"books": books},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted section titles",
           "topics_by_level": dict(Counter(t["isced_level"] for t in topics)), "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(books), "books,", len(topics), "topics", out["topics_by_level"])


if __name__ == "__main__":
    main()
