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
import sys
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHUNK = 6


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def main() -> None:
    gl = json.loads((ROOT / "runs" / "curricula" / "gap_list.json").read_text(encoding="utf-8"))
    boxes = {b["field"]: b for b in json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["boxes"]}
    idx = json.loads((ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
    # term_index keeps the 0.1.0 terms in the term gate's normalised form ("arterie" for arteries); give them back
    # their written form when the 0.1.0 packs hold the word with a final s
    vocab = set()
    for pk in (ROOT / "packs").glob("*-en.json"):
        vocab |= set(re.findall(r"[a-z][a-z' -]*[a-z]", pk.read_text(encoding="utf-8").lower()))
    words = {w for v in vocab for w in v.split()}
    def written(t: str) -> str:
        last = t.split()[-1] if t.split() else t
        return t + "s" if last not in words and last + "s" in words else t
    existing, taught, ids = defaultdict(list), defaultdict(set), set()
    for l in idx:
        if l.get("source") == "existing":
            l = {**l, "terms": [written(t) for t in (l.get("terms") or [])]}
        existing[l["field"]].append(f"level {l['level']}: {l['title']}")
        taught[l["field"]] |= {t.lower() for t in (l.get("terms") or [])}   # readable terms (keys are normalised stems)
        ids.add(l["id"])
    # Lessons written so far (API batch rounds with hand fixes, and the cloud session) join each field's titles, taught
    # terms and ids.
    sys.path.insert(0, str(ROOT / "scripts" / "added_content"))
    try:
        import gap_collect
        for x in gap_collect.collect():
            if True:
                existing[x["field"]].append(f"level {x['level']}: {x['lesson'].get('title')}")
                taught[x["field"]] |= {m[0].strip().lower() for fct in x["lesson"].get("facts") or [] for m in gap_collect.G.GAP.findall(fct)}
                ids.add(x["lesson"].get("id"))
    except FileNotFoundError:
        pass
    # Topics that already have a lesson written in the cloud session (scripts/added_content/cloud_write.py) are left out.
    # A stored lesson counts for a group when they share a source code and have the same field and level; a stored lesson
    # that no longer matches any group (its topic moved field or level in a rebuild) is set aside, not used.
    store = ROOT / "scripts" / "added_content" / "runs" / "gaps" / "cloud_lessons.jsonl"
    cloud = [json.loads(x) for x in store.read_text(encoding="utf-8").splitlines() if x.strip()] if store.exists() else []
    src_of = {}
    for g in gl["groups"]:
        for sc in g["sources"]:
            src_of[f"{sc['curriculum']}:{sc['code']}"] = g
    written, keep, aside = set(), [], []
    for x in cloud:
        hit = {src_of[sc]["id"] for sc in x["sources"] if sc in src_of and src_of[sc]["field"] == x["field"] and src_of[sc]["level"] == x["level"]}
        hit -= written
        if hit:
            written.add(sorted(hit)[0])
            keep.append(x)
        else:
            aside.append(x)
    if aside:
        store.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in keep), encoding="utf-8")
        with (store.parent / "cloud_lessons_set_aside.jsonl").open("a", encoding="utf-8") as fo:
            fo.writelines(json.dumps({**x, "set_aside": "topic changed field or level, or was joined with another, in a rebuild of the gap list"}, ensure_ascii=False) + "\n" for x in aside)
    # Topics sent to the API batch (runs/gaps/batch_sent.json, by source codes) are left out as well.
    in_batch = set()
    for bs in sorted(store.parent.glob("batch_sent*.json")):   # one file per API batch round
        for t in json.loads(bs.read_text(encoding="utf-8"))["topics"]:
            in_batch |= {src_of[sc]["id"] for sc in t["sources"] if sc in src_of}
    by = defaultdict(list)
    for g in gl["groups"]:
        if g["id"] not in written and g["id"] not in in_batch:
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
                if g.get("detail") and norm(g["detail"]) != norm(g["title_hint"]):
                    t["detail"] = g["detail"]                  # openly licensed wording only (see gap_list.py), up to 400 characters
                topics.append(t)
            reqs.append({"rid": f"L{lv}-{f}-{k // CHUNK + 1:03d}", "field": f, "level": lv, "name": b["name"], "narrow": b["narrow"], "broad": b["broad"],
                         "note": b.get("note") or "", "existing": existing[f], "taught": sorted(taught[f]), "topics": topics})
    out = {"made_from": "runs/curricula/gap_list.json", "chunk": CHUNK, "requests": reqs, "taken_ids": sorted(ids | {x["lesson"]["id"] for x in keep}), "written_in_cloud": len(written), "in_api_batch": len(in_batch),
           "lessons": sum(len(r["topics"]) for r in reqs)}
    p = ROOT / "scripts" / "added_content" / "gap_requests.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    # one flat list (field, level, topic) for a quick look and for a repeat check before anything is spent
    flat = ROOT / "runs" / "curricula" / "gap_topics.tsv"
    flat.write_text("rid\tgid\tfield\tlevel\ttopic\tsources\n" + "".join(
        f"{r['rid']}\t{t['gid']}\t{r['field']}\t{r['level']}\t{t['hint']}\t{' | '.join(t['labels'])}\n" for r in reqs for t in r["topics"]), encoding="utf-8")
    print(len(reqs), "requests,", out["lessons"], "lessons to write;", len(written), "already written in the cloud;", len(in_batch), "in the API batch;", len(aside), "set aside")


if __name__ == "__main__":
    main()
