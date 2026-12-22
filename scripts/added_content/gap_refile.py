# Vidya Open: move gap lessons that were filed under the wrong subject (decision D69, addendum 3)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Rule (fixed in D69 addendum 3 before any second reading): a gap lesson moves to another ISCED-F detailed field only when
two independent judgments name the SAME other field: (1) the writer of the lesson, who listed the topic as misfiled
(runs/gaps/misfiled_suggestions.tsv), and (2) a second reader who sees the topic and the lesson title and the list of
all fields, but neither the field the topic is filed under nor the writer's suggestion. Anything else stays where it
is and is reported. The level never changes. A moved lesson is checked again for repeats in its new field.

  python3 gap_refile.py sheets [N]     -> runs/gaps/refile/sheet_K.json (blind items) and fields.txt
  python3 gap_refile.py apply          -> reads runs/gaps/refile/answers_K.json, writes runs/gaps/gap_refile.jsonl + report
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
GAPS = HERE / "runs" / "gaps"
DIR = GAPS / "refile"
SUG = GAPS / "misfiled_suggestions.tsv"
OUT = GAPS / "gap_refile.jsonl"


def fields() -> dict:
    tax = json.loads((ROOT / "data" / "taxonomy" / "isced_f_2013.json").read_text(encoding="utf-8"))
    return {t["detailed"]: f"{t['detailed_name']} ({t['narrow_name']}; {t['broad_name']})" for t in tax}


def suggestions() -> dict:
    """(rid, n) -> set of suggested fields with reasons"""
    out = defaultdict(list)
    with SUG.open(encoding="utf-8", newline="") as f:
        for row in csv.reader(f, delimiter="\t"):
            if len(row) < 3 or row[0] == "rid" or not row[1].strip().isdigit():
                continue
            out[(row[0].strip(), int(row[1]))].append((row[2].strip(), row[3].strip() if len(row) > 3 else ""))
    return out


def stored() -> dict:
    out = {}
    for x in (GAPS / "cloud_lessons.jsonl").read_text(encoding="utf-8").splitlines():
        if x.strip():
            c = json.loads(x)
            if c.get("rid"):
                out[(c["rid"], c["lesson"].get("topic"))] = c
    return out


def main() -> None:
    cmd = sys.argv[1]
    F, S, L = fields(), suggestions(), stored()
    R = {r["rid"]: {x["n"]: x.get("labels") or [] for x in r["topics"]}
         for r in json.loads((HERE / "gap_requests.json").read_text(encoding="utf-8"))["requests"]}
    DIR.mkdir(parents=True, exist_ok=True)
    if cmd == "sheets":
        n = int(sys.argv[2]) if len(sys.argv) > 2 else 4
        items = []
        for (rid, t) in sorted(S):
            c = L.get((rid, t))
            if not c:
                continue
            l = c["lesson"]
            items.append({"item": f"{rid.split('-')[0]}:{len(items) + 1:04d}", "_key": [rid, t], "level": c["level"],
                          "topic": c.get("hint"), "source_labels": [str(x)[:160] for x in (R.get(rid, {}).get(t) or [])[:4]],
                          "lesson_title": l.get("title"), "lesson_summary": l.get("summary") or (l.get("body") or [""])[0]})
        key = {}
        for i, it in enumerate(items):                           # the sheet does not show request ids: they contain the current field
            it["item"] = f"I{i + 1:04d}"
            key[it["item"]] = it.pop("_key")
        (DIR / "key.json").write_text(json.dumps(key, indent=0), encoding="utf-8")
        (DIR / "fields.txt").write_text("\n".join(f"{k}  {v}" for k, v in sorted(F.items())) + "\n", encoding="utf-8")
        size = -(-len(items) // n)
        for k in range(n):
            (DIR / f"sheet_{k + 1}.json").write_text(json.dumps(items[k * size:(k + 1) * size], ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps({"suggestion_lines": sum(len(v) for v in S.values()), "topics": len(S), "items": len(items), "sheets": n, "per_sheet": size}))
    elif cmd == "apply":
        key = json.loads((DIR / "key.json").read_text(encoding="utf-8"))
        ans = {}
        for f in sorted(DIR.glob("answers_*.json")):
            ans.update(json.loads(f.read_text(encoding="utf-8")))
        moves, rep = [], Counter()
        detail = []
        for item, (rid, t) in sorted(key.items()):
            c = L[(rid, t)]
            cur = c["field"]
            sug = {s for s, _ in S[(rid, t)]}
            second = (ans.get(item) or "").strip()
            if item not in ans:
                why = "no_second_reading"
            elif second not in F:
                why = "second_reading_not_a_field"
            elif len(sug) != 1:
                why = "writers_disagree"
            elif next(iter(sug)) not in F:
                why = "writer_suggestion_not_a_field"
            elif next(iter(sug)) == cur:
                why = "writer_suggested_current_field"
            elif second == cur:
                why = "second_reading_keeps_field"
            elif second != next(iter(sug)):
                why = "two_readings_differ"
            else:
                why = "moved"
                moves.append({"rid": rid, "topic": t, "sources": c["sources"], "id": c["lesson"].get("id"), "from": cur, "to": second,
                              "level": c["level"], "writer_reason": S[(rid, t)][0][1]})
            rep[why] += 1
            detail.append({"rid": rid, "topic": t, "hint": c.get("hint"), "current": cur, "writer": sorted(sug), "second": second, "result": why})
        OUT.write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in moves), encoding="utf-8")
        (GAPS / "gap_refile_report.json").write_text(json.dumps({"rule": __doc__.split("\n\n")[0], "counts": dict(rep),
                                                                 "moves_by_target": dict(Counter(m["to"] for m in moves).most_common()),
                                                                 "items": detail}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(dict(rep), indent=1))


if __name__ == "__main__":
    main()
