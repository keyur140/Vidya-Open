# Vidya Open: turn the merged gap list into lesson-writing requests (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Reads runs/curricula/gap_list.json and writes scripts/added_content/gap_requests.json for gen_gap_lessons.py.

Rules: one request per field and level, at most CHUNK planned lessons each; requests in priority order (level 0, 1, 2,
3, 4, 5, 6, 7, 8; inside a level by field code). Each request names the lessons its field already has (all levels) and
the terms the field already teaches (key terms and glossary terms from runs/added/term_index.json), which the new
lessons may not use as key terms. Topic hints are short labels (course, unit or section names); outcome wording of maps
whose licence is not confirmed is never put in a request.
"""
from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHUNK = 6


def main() -> None:
    gl = json.loads((ROOT / "runs" / "curricula" / "gap_list.json").read_text(encoding="utf-8"))
    boxes = {b["field"]: b for b in json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["boxes"]}
    idx = json.loads((ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
    existing, taught, ids = defaultdict(list), defaultdict(set), set()
    for l in idx:
        existing[l["field"]].append(f"level {l['level']}: {l['title']}")
        taught[l["field"]] |= {t.lower() for t in (l.get("terms") or []) + (l.get("keys") or [])}
        ids.add(l["id"])
    by = defaultdict(list)
    for g in gl["groups"]:
        by[(g["level"], g["field"])].append(g)
    reqs = []
    for (lv, f) in sorted(by):
        gs = by[(lv, f)]
        b = boxes[f]
        for k in range(0, len(gs), CHUNK):
            part = gs[k:k + CHUNK]
            topics = []
            for n, g in enumerate(part, 1):
                labels = sorted({s["label"][:80] for s in g["sources"] if s["label"] != g["title_hint"]})[:4]
                t = {"n": n, "gid": g["id"], "hint": g["title_hint"][:120], "labels": labels}
                if g.get("detail") and g["detail"][:60].lower() not in g["title_hint"].lower():
                    t["detail"] = g["detail"]                  # openly licensed wording only (see gap_list.py)
                topics.append(t)
            reqs.append({"rid": f"L{lv}-{f}-{k // CHUNK + 1:03d}", "field": f, "level": lv, "name": b["name"], "narrow": b["narrow"], "broad": b["broad"],
                         "note": b.get("note") or "", "existing": existing[f], "taught": sorted(taught[f]), "topics": topics})
    out = {"made_from": "runs/curricula/gap_list.json", "chunk": CHUNK, "requests": reqs, "taken_ids": sorted(ids),
           "lessons": sum(len(r["topics"]) for r in reqs)}
    p = ROOT / "scripts" / "added_content" / "gap_requests.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    # one flat list (field, level, topic) for a quick look and for a repeat check before anything is spent
    flat = ROOT / "runs" / "curricula" / "gap_topics.tsv"
    flat.write_text("rid\tgid\tfield\tlevel\ttopic\tsources\n" + "".join(
        f"{r['rid']}\t{t['gid']}\t{r['field']}\t{r['level']}\t{t['hint']}\t{' | '.join(t['labels'])}\n" for r in reqs for t in r["topics"]), encoding="utf-8")
    print(len(reqs), "requests,", out["lessons"], "lessons")


if __name__ == "__main__":
    main()
