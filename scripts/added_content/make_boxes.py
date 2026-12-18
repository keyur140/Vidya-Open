# Vidya Open: list the empty field x level boxes (ISCED-F 2013 detailed fields x ISCED 2011 levels) for added content
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Writes scripts/added_content/boxes.json: for each of the 80 detailed fields, the lessons that exist today (level, title)
and the levels that have no lesson yet. Content added after the registration freeze follows plan section 6d-5
(reported separately, never pooled with the confirmatory run)."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Notes that keep sensitive fields safe and neutral. They are instructions to the drafting model, not lesson text.
NOTES = {
    "0011": "At levels 4 to 8 write study, planning and thinking skills that fit that level (for example note-taking, time management, critical thinking, lifelong learning).",
    "0021": "At levels 4 to 8 write functional and academic literacy and numeracy for that level (for example reading charts, report writing, academic argument, reading statistics, writing an abstract).",
    "0031": "At levels 4 to 8 write personal and interpersonal skills for that level (for example teamwork, feedback, emotional intelligence, leadership, managing a long project).",
    "0111": "Level 0 is for the child (about learning itself). Higher levels are for students of education.",
    "0112": "Level 0 is for the child (playing and learning together). Higher levels are for future pre-school teachers.",
    "0113": "Level 0 is for the child (my teacher, my class). Higher levels are for future teachers.",
    "0114": "Level 0 is for the child (learning with songs, stories and counting). Higher levels are for future subject teachers.",
    "0221": "Be neutral and descriptive. Treat all traditions with equal respect. Never say that a belief is true or false. Prefer facts about practices, texts, places and the academic study of religion.",
    "0312": "Be neutral. No party positions, no living politicians. Describe institutions, systems and methods.",
    "0421": "Describe general legal ideas that hold in most countries and say that laws differ between countries. No legal advice.",
    "0511": "Concepts only. No laboratory protocols for working with pathogens.",
    "0512": "Concepts only. No laboratory protocols for hazardous substances.",
    "0531": "Level 0 uses only safe kitchen materials with a grown-up. No instructions for hazardous reactions at any level.",
    "0541": "Every number must be exactly right. Work each example twice before you write it. Do not repeat the topics of the existing lessons.",
    "0542": "Every number must be exactly right. Work each example twice before you write it. Do not repeat the topics of the existing lessons.",
    "0724": "Safety first. No instructions for explosives.",
    "0911": "General education only. No treatment instructions; say to see a dentist or health worker.",
    "0912": "General education only. No diagnosis, doses or treatment instructions; say to see a health worker.",
    "0913": "General education only. No doses or clinical procedures that need supervised training.",
    "0914": "General education only. Concepts of diagnostic technology, safety and quality.",
    "0915": "General education only. No treatment plans; say to see a qualified therapist.",
    "0916": "No doses of any medicine. Concepts, safety, how medicines are developed and regulated.",
    "0917": "Descriptive and evidence-focused. Do not claim that a traditional or complementary therapy works; say what the evidence shows, say that safety matters and that people should talk to a health worker.",
    "0923": "General education only. No therapy instructions.",
    "1022": "Safety education. First aid facts must follow widely taught international guidance; say to call the local emergency number.",
    "1031": "Level 0: people who help keep us safe, following simple signals, peace. Other levels: history, peacekeeping, international humanitarian law (the Geneva Conventions), logistics, civil protection, the academic study of strategy and security. Never give instructions for using weapons or for harming people.",
    "1032": "Safety and protection education. No instructions that would help someone defeat locks, alarms or security.",
}


BANDS = {0: "early", 1: "primary", 2: "lower_sec", 3: "upper_sec", 4: "vocational", 5: "vocational", 6: "bachelor", 7: "master", 8: "doctoral"}


def main() -> None:
    tax = json.loads((ROOT / "data" / "taxonomy" / "isced_f_2013.json").read_text(encoding="utf-8"))
    have: dict[str, list] = {t["detailed"]: [] for t in tax}
    ids: list[str] = []
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        pack = json.loads(f.read_text(encoding="utf-8"))
        for s in pack["skills"]:
            ids.append(s["id"])
            if not pack["id"].startswith("oak"):
                have[s["field"]].append([s["level"], s["title"]])
    import yaml                                             # the project's own curriculum map: learning goals per field and band
    cmap = yaml.safe_load((ROOT / "data" / "curriculum_map.yaml").read_text(encoding="utf-8"))["fields"]
    hints: dict[tuple[str, int], list[str]] = {}            # topic maps of other countries' curricula, in our own words (orientation only)
    for f in sorted((ROOT / "data" / "curricula").glob("*.json")):
        cur = json.loads(f.read_text(encoding="utf-8"))
        for row in cur["topics"]:
            hints.setdefault((row["field"], row["isced_level"]), []).append(f"{cur['curriculum'].split(':')[0]} {row['grade']}: {row['topic']}")
    boxes = []
    for t in tax:
        d = t["detailed"]
        filled = sorted({lv for lv, _ in have[d]})
        missing = [lv for lv in range(9) if lv not in filled]
        goals = {str(lv): cmap[d][BANDS[lv]] for lv in missing if BANDS[lv] in cmap.get(d, {})}
        other = {str(lv): hints[(d, lv)][:12] for lv in missing if lv in (1, 2, 3) and (d, lv) in hints}
        boxes.append({"field": d, "name": t["detailed_name"], "narrow": t["narrow_name"], "broad": t["broad_name"],
                      "existing": sorted(have[d]), "missing": missing, "note": NOTES.get(d, ""), "map": goals, "curricula": other})
    out = {"made_from": "packs/*-en.json at version 0.1.0", "boxes": boxes, "existing_ids": sorted(set(ids))}
    (Path(__file__).parent / "boxes.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(boxes), "fields;", sum(len(b["missing"]) for b in boxes), "empty boxes;", len(out["existing_ids"]), "existing lesson ids;",
          sum(len(b["map"]) for b in boxes), "boxes with goals from the curriculum map;", sum(len(b["curricula"]) for b in boxes), "with other-country topics")


if __name__ == "__main__":
    main()
