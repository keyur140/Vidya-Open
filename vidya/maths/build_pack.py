# Vidya Open: build the offline Mathematics pack (English)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Builds packs/maths-en.json: lessons + exercise banks + verified fact sentences.
Gates (build fails if any is false): prerequisites exist, curriculum is acyclic, every skill
except caregiver-only lessons has items, and 100% of answer keys pass the independent checker."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from .. import AUTHOR, MASTER_SEED, __version__
from ..provenance import ROOT, canonical_json, sha256_bytes, write_json, run_manifest
from .checker import check_items
from .curriculum import SKILLS
from .. import standard
from .generators import GEN, items_for
from .svg import lesson_visual

ITEMS_PER_SKILL = 40
NO_EXERCISE = {"first_numbers"}  # caregiver activity lesson for ages 0-2


def topo_order(skills):
    ids = {s["id"] for s in skills}
    deps = {s["id"]: set(s["prereq"]) for s in skills}
    order, done = [], set()
    while len(order) < len(skills):
        ready = sorted((i for i in ids - done if deps[i] <= done),
                       key=lambda i: (next(s["level"] for s in skills if s["id"] == i), i))
        if not ready:
            raise ValueError("curriculum has a cycle")
        for i in ready[:1]:
            order.append(i)
            done.add(i)
    return order


def build(out: Path = ROOT / "packs" / "maths-en.json", items_per_skill: int = ITEMS_PER_SKILL, seed: int = MASTER_SEED,
          write_reports: bool = True) -> dict:
    ids = {s["id"] for s in SKILLS}
    gates = {}
    gates["prerequisites_exist"] = all(set(s["prereq"]) <= ids for s in SKILLS)
    order = topo_order(SKILLS)
    gates["curriculum_acyclic"] = len(order) == len(SKILLS)
    gates["every_skill_has_generator"] = all(s["id"] in GEN or s["id"] in NO_EXERCISE for s in SKILLS)

    skills_out, all_items, facts = [], [], []
    for sid in order:
        s = next(x for x in SKILLS if x["id"] == sid)
        s = {**s, **standard.for_maths(s)}                     # lesson standard D21: objectives, mistakes, summary, textbook facts
        items = items_for(sid, items_per_skill, seed)
        all_items += items
        for j, f in enumerate(s["facts"]):
            facts.append({"id": f"{sid}#f{j + 1}", "skill": sid, "text": f})
        skills_out.append({**s, "visual": lesson_visual(sid), "items": items})
    gates["every_lesson_has_a_picture"] = all(s["visual"] for s in skills_out)
    gates["every_lesson_meets_the_lesson_standard"] = all(not standard.check(s, needs_items=s["id"] not in NO_EXERCISE) for s in skills_out)
    gates["items_generated"] = all(len(s["items"]) >= 20 or s["id"] in NO_EXERCISE for s in skills_out)
    check = check_items(all_items)
    gates["answer_keys_independently_verified"] = check["failed"] == 0

    content = {"skills": skills_out, "facts": facts}
    pack = {
        "format": "vidya-pack/1",
        "id": "maths-en",
        "title": "Mathematics: from first numbers to Master's level",
        "language": "eng",
        "direction": "ltr",
        "isced_fields": sorted({s["field"] for s in SKILLS}),
        "isced_levels": sorted({s["level"] for s in SKILLS}),
        "version": __version__,
        "licence": "CC BY-SA 4.0",
        "author": AUTHOR,
        "generator": {"seed": seed, "items_per_skill": items_per_skill},
        "stats": {"skills": len(skills_out), "items": len(all_items), "facts": len(facts)},
        "content_sha256": sha256_bytes(canonical_json(content)),
        **content,
    }
    pack_hash = write_json(out, pack, pretty=False)
    report = {"gates": gates, "checker": {k: v for k, v in check.items() if k != "failures"},
              "failures": check["failures"][:20], "pack_sha256": pack_hash, "stats": pack["stats"]}
    if not write_reports:
        return report
    write_json(ROOT / "packs" / "maths-en.build_report.json", report)
    run_dir = ROOT / "runs" / "build_maths_pack"
    write_json(run_dir / "manifest.json", run_manifest(
        "build_maths_pack", {"curriculum": ROOT / "vidya/maths/curriculum.py", "generators": ROOT / "vidya/maths/generators.py"},
        {"pack": out, "report": ROOT / "packs/maths-en.build_report.json"}, {"seed": seed, "items_per_skill": items_per_skill}))
    if not all(gates.values()):
        print(json.dumps(report, indent=1, ensure_ascii=False))
        raise SystemExit("Pack build gates failed")
    return report


if __name__ == "__main__":
    rep = build()
    print(json.dumps({k: rep[k] for k in ("gates", "checker", "stats", "pack_sha256")}, indent=1))
    sys.exit(0)
