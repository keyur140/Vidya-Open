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

After the blind reading (D69 addendum 11, fixed before any second opinion): a lesson is a candidate when a reader's
finding speaks of its field or a fixer suggested another field. Two readers, each with a sheet of its own in an order
of its own, see the lesson's level, title, summary, objectives and facts and the list of all fields, but not the field
the lesson is filed under and not anybody's suggestion. The lesson moves only when both name the same field and that
field is not the current one. The level never changes. Lessons no reader or fixer finished are not candidates.

  python3 gap_refile.py sheets2        -> runs/gaps/refile2/sheet_A.json, sheet_B.json, key.json, fields.txt
  python3 gap_refile.py sheets2 b      -> the same in runs/gaps/refile2b/ (sheets C and D) for the lessons listed in
                                          runs/gaps/refile2b/candidates.json (addendum 12: candidates the patterns missed)
  python3 gap_refile.py sheets2 c      -> the same in runs/gaps/refile3/ (sheets E and F) for the candidates of the third
                                          reading, of audit 795 and of the 55 lessons (addendum 16); their present field counts
  python3 gap_refile.py apply2         -> reads the answers of every such folder,
                                          writes runs/gaps/gap_refile2.jsonl (lesson reference, from, to) and gap_refile2_report.json
"""
from __future__ import annotations

import csv
import json
import re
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


WHERE = re.compile(r"\bfield\b|\bfiling\b|subject heading", re.I)                    # searched in the finding's "where", quoted words left out
WHAT = re.compile(r"filed under|is filed|placed under|stands under|listed under|filed in|wrong (?:field|subject)"
                  r"|does not (?:fit|belong|match) (?:in |to |under |with )?(?:the |this |its )?(?:stated |given )?(?:field|subject)", re.I)
QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"")


def about_field(issue: dict) -> bool:
    return bool(WHERE.search(QUOTED.sub("", issue.get("where", ""))) or WHAT.search(issue.get("what", "")))


DIR2 = GAPS / "refile2"
OUT2 = GAPS / "gap_refile2.jsonl"


ROUNDS = {"": ("refile2", (("A", 7961), ("B", 7962))), "b": ("refile2b", (("C", 7963), ("D", 7964))),
          "c": ("refile3", (("E", 7965), ("F", 7966)))}       # c: candidates of the third reading and of audit 795 (D69 addendum 16)


def second_round(cmd: str, which: str = "") -> None:
    sys.path.insert(0, str(HERE))
    import random

    import gap_collect as C
    F = fields()
    sw = GAPS / "sweep"
    find = json.loads((sw / "findings.json").read_text(encoding="utf-8"))
    done = {}
    for x in (sw / "fix_done.jsonl").read_text(encoding="utf-8").splitlines():
        if x.strip():
            d = json.loads(x)
            done[d["ref"]] = d
    queue = json.loads((sw / "fix_queue.json").read_text(encoding="utf-8"))["items"]
    if cmd == "sheets2":
        if which != "c":
            sys.argv.append("--no-moves2")                       # the field a candidate stands under before this step
        rows = {r["ref"]: r for r in C.collect()}                # round c: the field as it is after the moves of the earlier rounds
        name, sheets = ROUNDS[which]
        d2 = GAPS / name
        d2.mkdir(parents=True, exist_ok=True)
        if (d2 / "key.json").exists():
            sys.exit("key.json exists: the sheets are made once")
        cand, sugg = {}, {}
        if which:                                               # a list written down before the readers see it
            for c in json.loads((d2 / "candidates.json").read_text(encoding="utf-8"))["candidates"]:
                cand[c["ref"]] = c["named_by"] if isinstance(c["named_by"], list) else [c["named_by"]]
                sugg[c["ref"]] = c.get("fixer_suggestion")
        else:
            for ref, v in find.items():
                if any(about_field(i) for i in v["issues"]):
                    cand.setdefault(ref, []).append("reader")
            for ref, d in done.items():
                if d.get("wrong_field"):
                    cand.setdefault(ref, []).append("fixer")
        cand = {ref: who for ref, who in cand.items() if not (ref in queue and ref not in done)}     # a lesson whose fixer was stopped stays out
        key = {"candidates": {ref: {"named_by": who, "fixer_suggestion": sugg.get(ref) if which == "c" else (done.get(ref) or {}).get("wrong_field"), "field_then": rows[ref]["field"]}
                              for ref, who in sorted(cand.items())}, "sheets": {}}
        for sheet, seed in sheets:
            refs = sorted(cand)
            random.Random(seed).shuffle(refs)
            items, k = [], {}
            for i, ref in enumerate(refs, 1):
                l = rows[ref]["lesson"]
                k[f"{sheet}{i:04d}"] = ref
                items.append({"item": f"{sheet}{i:04d}", "level": rows[ref]["level"], "lesson_title": l.get("title"), "lesson_summary": l.get("summary"),
                              "objectives": l.get("objectives"), "facts": [C.G.GAP.sub(lambda m: m.group(1), f) for f in l.get("facts") or []]})
            key["sheets"][sheet] = k
            (d2 / f"sheet_{sheet}.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        (d2 / "key.json").write_text(json.dumps(key, ensure_ascii=False, indent=0), encoding="utf-8")
        (d2 / "fields.txt").write_text("\n".join(f"{k}  {v}" for k, v in sorted(F.items())) + "\n", encoding="utf-8")
        print(json.dumps({"candidates": len(cand), "named_by_reader": sum("reader" in w for w in cand.values()),
                          "named_by_fixer": sum("fixer" in w for w in cand.values())}))
        return
    sys.argv.append("--no-moves2")
    rows = {r["ref"]: r for r in C.collect()}
    moves, rep, detail = [], Counter(), []
    for which, (name, sheets) in ROUNDS.items():
        d2 = GAPS / name
        if not (d2 / "key.json").exists():
            continue
        key = json.loads((d2 / "key.json").read_text(encoding="utf-8"))
        (s1, _), (s2, _) = sheets
        ans = {}
        for sheet, k in key["sheets"].items():
            a = json.loads((d2 / f"answers_{sheet}.json").read_text(encoding="utf-8"))
            ans[sheet] = {ref: str(a.get(item, "")).strip() for item, ref in k.items()}
        for ref, c in sorted(key["candidates"].items()):
            cur, a, b = c["field_then"], ans[s1].get(ref, ""), ans[s2].get(ref, "")
            if a not in F or b not in F:
                why = "an_answer_is_missing_or_not_a_field"
            elif a != b:
                why = "the_two_readers_differ"
            elif a == cur:
                why = "both_readers_keep_the_field"
            else:
                why = "moved"
                moves.append({"ref": ref, "id": rows[ref]["lesson"].get("id"), "level": rows[ref]["level"], "from": cur, "to": a,
                              "named_by": c["named_by"], "fixer_suggestion": c["fixer_suggestion"], "sheets": s1 + s2})
            rep[why] += 1
            detail.append({"ref": ref, "current": cur, f"reader_{s1}": a, f"reader_{s2}": b, "named_by": c["named_by"],
                           "fixer_suggestion": c["fixer_suggestion"], "result": why})
    OUT2.write_text("".join(json.dumps(m, ensure_ascii=False) + "\n" for m in moves), encoding="utf-8")
    rep["moved_to_the_field_the_fixer_suggested"] = sum(1 for m in moves if m["fixer_suggestion"] == m["to"])
    rep["moved_with_a_fixer_suggestion_of_another_field"] = sum(1 for m in moves if m["fixer_suggestion"] and m["fixer_suggestion"] != m["to"])
    (GAPS / "gap_refile2_report.json").write_text(json.dumps({"counts": dict(rep), "moves_by_target": dict(Counter(m["to"] for m in moves).most_common()),
                                                              "items": detail}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(dict(rep), indent=1))


def main() -> None:
    cmd = sys.argv[1]
    if cmd in ("sheets2", "apply2"):
        second_round(cmd, sys.argv[2] if len(sys.argv) > 2 else "")
        return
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
