# Vidya Open: hand fixes for gap lessons that repeat an id, a title, a key term or a whole lesson (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Rule (D65 term rule, applied to the gap lessons): in one field a taught key term is the gap answer of ONE lesson, an id
is used once, a title once, and no two lessons say nearly the same thing. Keeper of a repeat: the lowest level, then
API round 1, API round 2, cloud, then request id. Every other lesson is changed by hand: a new id or title, the fact
with the repeated key term replaced by another true fact (with its quiz when the quiz tests that fact), or, for a near
copy, a new angle on its own topic. Field, level and topic stay the same.

  python3 gap_fix.py claim --worker W           -> a unit FIELD-Ln (field at one level) with open problems, or NONE
  python3 gap_fix.py show UNIT [--limit 25]     -> rules, the lessons to change and why, the field's taught terms and titles
  python3 gap_fix.py submit UNIT FILE           -> FILE = {"fixes": [{"ref": ..., "lesson": {...}, "why": "..."}]}; checks, stores
  python3 gap_fix.py status
  python3 gap_fix.py alternatives               -> removes accepted alternatives that belong to another lesson (D69 addendum 7, rules 1 and 2)
Stored in runs/gaps/gap_fixes.jsonl; gap_collect.py applies them.
"""
from __future__ import annotations

import fcntl
import functools
import re
import json
import os
import sys
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gap_collect as C                                         # noqa: E402

FIX = C.GAPS / "gap_fixes.jsonl"
CLAIMS = C.GAPS / "fix_claims"
ORDER, rank = C.ORDER, C.rank


@functools.lru_cache(maxsize=1)
def existing() -> tuple[dict, set, dict]:
    idx = json.loads((C.ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
    terms, titles = defaultdict(set), defaultdict(set)
    for l in idx:
        terms[l["field"]] |= set(l.get("keys") or [])
        titles[l["field"]].add(l["title"].strip().lower())
    return terms, {l["id"] for l in idx}, titles


def problems(rows: list[dict], near: list | None = None) -> dict:
    """ref -> list of what must change"""
    out = defaultdict(list)
    by_id, by_title, by_term = defaultdict(list), defaultdict(list), defaultdict(list)
    for r in rows:
        by_id[r["lesson"].get("id")].append(r)
        by_title[(r["field"], r["lesson"].get("title", "").strip().lower())].append(r)
        for k in C.keys(r["lesson"]):
            by_term[(r["field"], k)].append(r)
    for k, rs in by_id.items():
        for r in sorted(rs, key=rank)[1:]:
            out[r["ref"]].append(f"id {k!r} is also used by {sorted(rs, key=rank)[0]['ref']}: choose a new id")
    for (f, t), rs in by_title.items():
        for r in sorted(rs, key=rank)[1:]:
            out[r["ref"]].append(f"title {t!r} is also used in this field by {sorted(rs, key=rank)[0]['ref']}: choose a new title")
    for (f, t), rs in by_term.items():
        if len({r['ref'] for r in rs}) > 1:
            keep = sorted(rs, key=rank)[0]
            for r in sorted(rs, key=rank)[1:]:
                if r["ref"] != keep["ref"]:
                    out[r["ref"]].append(f"key term {t!r} is taught by {keep['ref']} ({keep['lesson'].get('title')}): replace this fact with another true fact on another key term")
    old_terms, old_ids, _ = existing()                          # the first 613 lessons and the lessons of 0.1.0 keep their terms and ids
    for r in rows:
        for k in C.keys(r["lesson"]):
            if k in old_terms[r["field"]]:
                out[r["ref"]].append(f"key term {k!r} is taught by an existing lesson of this field: replace this fact with another true fact on another key term")
        if r["lesson"].get("id") in old_ids:
            out[r["ref"]].append(f"id {r['lesson'].get('id')!r} is used by an existing lesson: choose a new id")
        for m in C.length(r["lesson"]):
            out[r["ref"]].append(m + " (rewrite that text to the limit; keep the meaning)")
    for ref, ms in C.answers(rows)["same_term"].items():
        out[ref] += ms
    for ref, ms in C.sentences_twice(rows).items():
        out[ref] += ms
    for n in near or []:
        a, b = n["a"], n["b"]
        ra = next(r for r in rows if r["ref"] == a)
        rb = next(r for r in rows if r["ref"] == b)
        later = max((ra, rb), key=rank)
        other = min((ra, rb), key=rank)
        out[later["ref"]].append(f"nearly the same lesson as {other['ref']} ({other['lesson'].get('title')}): rewrite on a clearly different angle of its own topic, new title, new facts")
    return out


def near_list() -> list:
    f = C.GAPS / "gap_check.json"
    d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    return d.get("near") or []


def main() -> None:
    cmd = sys.argv[1]
    rows = C.collect()
    probs = problems(rows, near_list())
    fields = defaultdict(list)
    for r in rows:
        if r["ref"] in probs:
            fields[f"{r['field']}-L{r['level']}"].append(r)      # unit of work: one field at one level
    CLAIMS.mkdir(parents=True, exist_ok=True)
    if cmd == "status":
        print(json.dumps({"lessons": len(rows), "lessons_to_change": len(probs), "fields": len(fields),
                          "by_field": {f: len(v) for f, v in sorted(fields.items(), key=lambda x: -len(x[1]))[:30]}}, indent=1))
    elif cmd == "alternatives":                                  # D69 addendum 7, rules 1 and 2: applied by the tool, every removal stored
        todo = C.answers(rows)["drop"]
        byref = {r["ref"]: r for r in rows}
        lock = open(C.GAPS / "gap_fixes.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        n = quiz = 0
        with FIX.open("a", encoding="utf-8") as fo:
            for ref, gone in sorted(todo.items()):
                r = byref[ref]
                l = json.loads(json.dumps(r["lesson"]))

                def cut(m):
                    keep = [m.group(1)] + [a for a in (m.group(2) or "").split("|") if a.strip() and C.norm(a) not in gone]
                    return "[[" + "|".join(keep) + "]]"
                l["facts"] = [C.G.GAP.sub(cut, f) for f in l["facts"]]
                q = l.get("mcq") or {}
                bare = C.norm(re.sub(r"^(a|an|the)\s+", "", str(q.get("correct", "")).strip(), flags=re.I))
                if bare in gone:                                 # the quiz answer was the removed alternative: it becomes the key term
                    key = C.G.GAP.findall(l["facts"][q.get("fact", 0)])[0][0]
                    q["correct"], quiz = key, quiz + 1
                if C.G.check_lesson(l):
                    sys.exit(f"{ref}: {C.G.check_lesson(l)}")
                fo.write(json.dumps({"ref": ref, "field": r["field"], "lesson": l, "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                     "why": "accepted answer removed (D69 addendum 7): " + "; ".join(f"{a!r}: {w}" for a, w in sorted(gone.items()))}, ensure_ascii=False) + "\n")
                n += 1
        print(json.dumps({"lessons_changed": n, "answers_removed": sum(len(v) for v in todo.values()), "quiz_answers_set_to_key_term": quiz}))
    elif cmd == "claim":
        w = sys.argv[sys.argv.index("--worker") + 1] if "--worker" in sys.argv else "worker"
        for f in sorted(fields, key=lambda f: -len(fields[f])):
            c = CLAIMS / f
            if c.exists() and time.time() - c.stat().st_mtime < 3 * 3600:
                continue
            try:
                fd = os.open(c, os.O_CREAT | os.O_EXCL | os.O_WRONLY) if not c.exists() else None
            except FileExistsError:
                continue
            if fd is None:
                c.touch()
            else:
                os.write(fd, w.encode())
                os.close(fd)
            print(f)
            return
        print("NONE")
    elif cmd == "show":
        unit = sys.argv[2]
        f = unit.split("-L")[0]
        terms, _, titles = existing()
        allrows = [r for r in rows if r["field"] == f]
        taught = sorted(terms[f] | {k for r in allrows for k in C.keys(r["lesson"])})
        print(__doc__.split("  python3")[0].strip())
        print("\nLesson rules (unchanged from writing): exactly 2 facts, one [[key term]] each (alternatives after |); mcq tests one fact"
              " (index in 'fact') and its correct answer is that fact's key term; 3 wrong options of the same subject with a 'why';"
              " glossary 3 terms; picture 3 items with allowed icons; titles at most 45 characters; id snake_case at most 40."
              " Keep field, level and topic. Change only what is needed, but keep the lesson consistent (body, example, quiz,"
              " summary must not contradict a new fact).")
        print(f"\nField {f}: {len(allrows)} gap lessons. Titles already used in this field (existing and gap lessons):")
        print("; ".join(sorted(titles[f] | {r['lesson'].get('title', '').lower() for r in allrows})))
        print(f"\nKey terms already used in this field (normalised): {', '.join(taught)}")
        print("\n=== LESSONS TO CHANGE ===")
        lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 25
        todo = sorted(fields.get(unit, []), key=rank)
        print(f"({len(todo)} lessons to change in {unit}; showing {min(lim, len(todo))}. Submit, then run show again for the rest.)")
        for r in todo[:lim]:
            print(f"\nREF {r['ref']} (level {r['level']}):")
            for p in probs[r["ref"]]:
                print("  - " + p)
            print(json.dumps(r["lesson"], ensure_ascii=False))
    elif cmd == "submit":
        f, file = sys.argv[2].split("-L")[0], Path(sys.argv[3])
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except Exception as ex:                                  # noqa: BLE001
            sys.exit(f"FAIL\n- not JSON: {ex}")
        lock = open(C.GAPS / "gap_fixes.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        rows = C.collect()
        byref = {r["ref"]: r for r in rows}
        new = {}
        errs = []
        for fx in data.get("fixes") or []:
            r = byref.get(fx.get("ref"))
            if not r or r["field"] != f:
                errs.append(f"{fx.get('ref')}: not a lesson of field {f}")
                continue
            l = fx.get("lesson") or {}
            for k in ("level", "topic"):
                if l.get(k) != r["lesson"].get(k):
                    errs.append(f"{r['ref']}: {k} must stay {r['lesson'].get(k)!r}")
            errs += [f"{r['ref']}: {m}" for m in C.G.check_lesson(l)]
            new[r["ref"]] = {**r, "lesson": l}
        after = [new.get(r["ref"], r) for r in rows]
        left = problems(after, [])                               # near copies are judged by the next full gap_collect run
        terms, ids, _ = existing()
        for ref, r in new.items():
            for p in left.get(ref, []):
                errs.append(f"{ref}: still: {p}")
            for k in C.keys(r["lesson"]):
                if k in terms[f]:
                    errs.append(f"{ref}: key term {k!r} is taught by an existing lesson of this field")
            if r["lesson"].get("id") in ids:
                errs.append(f"{ref}: id {r['lesson'].get('id')!r} is used by an existing lesson")
        before = problems(rows, [])
        for other, ps in left.items():                           # a fix must not make a kept lesson a repeat
            if other not in new and len(ps) > len(before.get(other, [])):
                errs.append(f"the change makes {other} a repeat: {ps[-1]}")
        if errs:
            print("FAIL\n" + "\n".join("- " + e for e in errs[:60]))
            return
        with FIX.open("a", encoding="utf-8") as fo:
            for ref, r in new.items():
                why = next((x.get("why") for x in data["fixes"] if x.get("ref") == ref), "") or "repeat removed"
                fo.write(json.dumps({"ref": ref, "field": f, "lesson": r["lesson"], "why": why,
                                     "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())}, ensure_ascii=False) + "\n")
        print("PASS", len(new), "lessons fixed in", f)


if __name__ == "__main__":
    main()
