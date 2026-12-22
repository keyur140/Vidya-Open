# Vidya Open: sections of one source that the gap list joined into one topic (decision D69, addendum 4)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The gap list (scripts/curricula/gap_list.py) joins topics whose names are close. Where ONE source contributes two or
more different section titles to one joined topic, only one lesson was written. Rule (fixed in D69 addendum 4 before any
reading): three independent readers see the lesson that was written and each further section title, and answer OWN (the
title names subject content the lesson does not teach) or SAME (same content: reworded, continued, or the same outcome
for another grade, stage or numbered course level with nothing else different). A section gets a lesson of its own when
at least two of the three readers answer OWN. The new lesson has the field and level of the joined topic.

  python3 gap_split.py sheets          -> runs/gaps/split/sheet.json (items) + key.json
  python3 gap_split.py apply           -> reads runs/gaps/split/answers_K.json (K = 1..3), writes runs/gaps/gap_split.json
                                          (decisions) and scripts/added_content/gap_requests_split.json (requests S<level>-<field>-<nnn>)
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAPS = HERE / "runs" / "gaps"
DIR = GAPS / "split"
CHUNK = 6
# Items judged SAME where readers reported that the lesson teaches the further title and NOT the first title (for example
# first title "C#", lesson on C++). Then the first title has no lesson; it gets one. Listed by hand from the readers'
# reports (D69 addendum 5 gives the list and why).
FIRST = DIR / "first_title_untaught.json"
# Items whose first reading showed the wrong lesson (a source code carried by two lessons); three new readers judged them
# again with the right lesson shown. Their votes replace the first ones; the first ones stay in the record.
REREAD = DIR / "reread.json"


def items() -> list[dict]:
    sys.path.insert(0, str(HERE))
    import gap_collect
    lesson_of, exact = {}, {}
    for r in gap_collect.collect():
        if r.get("split"):
            continue
        both = r["sources"] + (r.get("sources_split_off") or [])
        exact[tuple(sorted(both))] = r                          # the lesson written for exactly this group's sources
        for sc in both:
            lesson_of[sc] = r
    out = []
    for g in json.loads((ROOT / "runs" / "curricula" / "gap_list.json").read_text(encoding="utf-8"))["groups"]:
        by = defaultdict(lambda: defaultdict(list))
        for s in g["sources"]:
            by[s["curriculum"]][s["label"]].append(s["code"])
        for cur, labels in sorted(by.items()):
            if len(labels) < 2:
                continue
            kept = g["title_hint"] if g["title_hint"] in labels else sorted(labels)[0]
            row = exact.get(tuple(sorted(f"{s['curriculum']}:{s['code']}" for s in g["sources"]))) \
                or next((lesson_of[f"{cur}:{c}"] for c in labels[kept] if f"{cur}:{c}" in lesson_of), None) \
                or next((lesson_of[f"{s['curriculum']}:{s['code']}"] for s in g["sources"] if f"{s['curriculum']}:{s['code']}" in lesson_of), None)
            for lab in sorted(labels):
                if lab == kept:
                    continue
                out.append({"gid": g["id"], "level": g["level"], "field": g["field"], "curriculum": cur, "kept_title": kept,
                            "section_title": lab, "section_codes": sorted(labels[lab]), "kept_codes": sorted(labels[kept]),
                            "lesson_ref": row["ref"] if row else None, "lesson_title": row["lesson"].get("title") if row else None,
                            "lesson_summary": (row["lesson"].get("summary") or (row["lesson"].get("body") or [""])[0]) if row else None})
    return out


def main() -> None:
    cmd = sys.argv[1]
    DIR.mkdir(parents=True, exist_ok=True)
    if cmd == "sheets":
        its = items()
        key, sheet = {}, []
        for i, it in enumerate(its, 1):
            key[f"S{i:04d}"] = it
            sheet.append({"item": f"S{i:04d}", "level": it["level"], "source": it["curriculum"], "first_title": it["kept_title"],
                          "lesson_written": {"title": it["lesson_title"], "summary": it["lesson_summary"]},
                          "section_title": it["section_title"], "section_codes": it["section_codes"][:3]})
        (DIR / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=0), encoding="utf-8")
        (DIR / "sheet.json").write_text(json.dumps(sheet, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"items": len(sheet), "groups": len({it["gid"] for it in its}), "no_lesson_found": sum(1 for it in its if not it["lesson_ref"]),
                          "by_source": dict(Counter(it["curriculum"] for it in its).most_common())}))
    elif cmd == "apply":
        key = json.loads((DIR / "key.json").read_text(encoding="utf-8"))
        ans = [json.loads(f.read_text(encoding="utf-8")) for f in sorted(DIR.glob("answers_*.json"))]
        if len(ans) != 3:
            sys.exit(f"need 3 answer files, found {len(ans)}")
        dec, own = [], []
        first = set(json.loads(FIRST.read_text(encoding="utf-8"))["items"]) if FIRST.exists() else set()
        again = json.loads(REREAD.read_text(encoding="utf-8"))["items"] if REREAD.exists() else {}
        for item, it in sorted(key.items()):
            votes = [str(a.get(item, "")).strip().upper() for a in ans]
            if any(v not in ("OWN", "SAME") for v in votes):
                sys.exit(f"{item}: an answer is missing or not OWN/SAME: {votes}")
            more = {}
            if item in again:                                    # read again with the right lesson shown (see REREAD)
                more = {"votes_first_reading": votes, "lesson_ref_first_reading": it["lesson_ref"]}
                it = {**it, **{k: v for k, v in again[item].items() if k != "votes"}}
                votes = again[item]["votes"]
            res = "OWN" if votes.count("OWN") >= 2 else "SAME"
            dec.append({**it, "item": item, "votes": votes, "result": res, **more})
            if res == "OWN":
                own.append({**it, "item": item})
            elif item in first:                                  # the lesson teaches this further title, not the first one (see FIRST)
                dec[-1]["first_title_untaught"] = True
                own.append({**it, "item": item + "F", "section_title": it["kept_title"], "kept_title": it["section_title"], "section_codes": it["kept_codes"]})
        (GAPS / "gap_split.json").write_text(json.dumps({"rule": __doc__.split("\n\n")[0], "items": len(dec), "own": len(own),
                                                         "votes": dict(Counter("".join(sorted(d["votes"])) for d in dec)),
                                                         "own_by_source": dict(Counter(d["curriculum"] for d in own).most_common()),
                                                         "decisions": dec}, ensure_ascii=False, indent=1), encoding="utf-8")
        # requests in the shape cloud_write.py serves (one field at one level, up to CHUNK topics)
        sys.path.insert(0, str(HERE))
        import gap_collect
        base = json.loads((HERE / "gap_requests.json").read_text(encoding="utf-8"))
        boxes = {b["field"]: b for b in json.loads((HERE / "boxes.json").read_text(encoding="utf-8"))["boxes"]}
        box_of = {r["field"]: {k: r[k] for k in ("name", "narrow", "broad", "note")} for r in base["requests"]}
        idx = json.loads((ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
        existing, taught, ids = defaultdict(list), defaultdict(set), set(base["taken_ids"])
        for l in idx:
            existing[l["field"]].append(f"level {l['level']}: {l['title']}")
            taught[l["field"]] |= {t.lower() for t in (l.get("terms") or [])}
        for x in gap_collect.collect():
            existing[x["field"]].append(f"level {x['level']}: {x['lesson'].get('title')}")
            taught[x["field"]] |= {m[0].strip().lower() for fct in x["lesson"].get("facts") or [] for m in gap_collect.G.GAP.findall(fct)}
            ids.add(x["lesson"].get("id"))
        by = defaultdict(list)
        for o in own:
            by[(o["level"], o["field"])].append(o)
        reqs, groups = [], []
        for (lv, f) in sorted(by):
            b = box_of.get(f) or {"name": boxes[f]["name"], "narrow": boxes[f]["narrow"], "broad": boxes[f]["broad"], "note": boxes[f].get("note") or ""}
            part_all = by[(lv, f)]
            for k in range(0, len(part_all), CHUNK):
                topics = []
                for n, o in enumerate(part_all[k:k + CHUNK], 1):
                    gid = f"{o['gid']}+{o['item']}"
                    groups.append({"id": gid, "level": lv, "field": f, "title_hint": o["section_title"], "split_from": o["gid"],
                                   "sources": [{"curriculum": o["curriculum"], "code": c, "label": o["section_title"]} for c in o["section_codes"]]})
                    topics.append({"n": n, "gid": gid, "hint": o["section_title"][:120], "labels": [],
                                   "detail": f"This section only. The field already has the lesson '{o['lesson_title']}', written for the section "
                                             f"'{o['kept_title'][:90]}': teach what is different in this section, not the same content again."})
                reqs.append({"rid": f"S{lv}-{f}-{k // CHUNK + 1:03d}", "field": f, "level": lv, **b,
                             "existing": existing[f], "taught": sorted(taught[f]), "topics": topics})
        (HERE / "gap_requests_split.json").write_text(json.dumps({"made_from": "runs/gaps/gap_split.json", "chunk": CHUNK, "requests": reqs, "groups": groups,
                                                                    "taken_ids": sorted(i for i in ids if i), "lessons": len(own)}, ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps({"items": len(dec), "own": len(own), "requests": len(reqs), "votes": dict(Counter("".join(sorted(d["votes"])) for d in dec))}, indent=1))


if __name__ == "__main__":
    main()
