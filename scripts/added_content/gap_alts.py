#!/usr/bin/env python3
# Vidya Open: check of every accepted answer of the gap lessons (decision D69, addendum 14)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every fact that lists accepted answers beside its key term is shown to two readers, each answer written into the sentence.

A reader sees only the lesson's title, its level and the sentences; a sheet holds items of many lessons in a seeded order.
Line a is the sentence with the key term, lines b, c, ... the same sentence with each accepted answer.
A reader marks a line that is not a well-formed sentence or is not true. What follows is fixed by rule:
  an accepted answer marked by at least one of its two readers is removed (the key term stays);
  a key-term line marked by a reader goes to a fixer with the reader's words (gap_sweep_fix.py, VIDYA_SWEEP=altsfix).

  python3 gap_alts.py make SEED            -> runs/gaps/alts/items.json and order.json (two passes X and Y, sheets of 400)
  python3 gap_alts.py render OUTDIR        -> OUTDIR/sheet_X_001.txt ...
  python3 gap_alts.py claim --worker W     -> a sheet (for example X_007) or NONE
  python3 gap_alts.py submit SHEET FILE    -> FILE = {"reader", "model", "read": <items read>, "marks": [{"item": 12, "line": "b", "why": "..."}]}
  python3 gap_alts.py apply [--dry]        -> removals stored as fixes; runs/gaps/alts/result.json; runs/gaps/altsfix/ for the fixers
  python3 gap_alts.py status
"""
from __future__ import annotations

import fcntl
import json
import os
import random
import sys
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gap_collect as C                                         # noqa: E402
import gap_audit as A                                           # noqa: E402
import gap_fix as F                                             # noqa: E402
import gap_sweep_fix as SF                                      # noqa: E402

DIR = C.GAPS / os.environ.get("VIDYA_ALTS", "alts")                # another name only for a trial run
ITEMS, ORDER, ANS, CLAIMS = DIR / "items.json", DIR / "order.json", DIR / "answers", DIR / "claims"
SIZE = 400
GAP = C.G.GAP
LETTERS = "abcdefghijklmnopqrstuvwxyz"


def forms(fact: str) -> list[str]:
    m = GAP.search(fact)
    return [m.group(1).strip()] + [a.strip() for a in (m.group(2) or "").split("|") if a.strip()] if m else []


def filled(fact: str, form: str) -> str:
    return GAP.sub(lambda m: form, fact, count=1)


def main() -> None:
    cmd = sys.argv[1]
    DIR.mkdir(parents=True, exist_ok=True)
    if cmd == "make":
        if ITEMS.exists():
            sys.exit("items.json exists: the list is made once")
        seed = int(sys.argv[2])
        out = set(A.held())
        items = []
        for r in sorted(C.collect(), key=lambda r: r["ref"]):
            if r["ref"] in out:
                continue
            for i, f in enumerate(r["lesson"].get("facts") or []):
                fm = forms(f)
                if len(fm) > 1 and len(fm) <= len(LETTERS):
                    items.append({"item": len(items) + 1, "ref": r["ref"], "fact": i, "text": f, "title": r["lesson"].get("title", ""), "level": r["level"]})
        order, sp = {}, A.special()                             # addendum 16: items of these lessons stand on sheets of their own (XS, YS)
        for k, name in enumerate("XY"):
            for tag, ids in (("", [x["item"] for x in items if x["ref"] not in sp]), ("S", [x["item"] for x in items if x["ref"] in sp])):
                random.Random(seed + k).shuffle(ids)
                for n, i in enumerate(range(0, len(ids), SIZE), 1):
                    order[f"{name}{tag}_{n:03d}"] = ids[i:i + SIZE]
        ITEMS.write_text(json.dumps(items, ensure_ascii=False, indent=0), encoding="utf-8")
        ORDER.write_text(json.dumps({"seed": seed, "made_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "size": SIZE, "sheets": order}, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({"facts_with_accepted_answers": len(items), "accepted_answers": sum(len(forms(x["text"])) - 1 for x in items),
                          "lessons": len({x["ref"] for x in items}), "sheets": len(order)}))
        return
    items = {x["item"]: x for x in json.loads(ITEMS.read_text(encoding="utf-8"))}
    order = json.loads(ORDER.read_text(encoding="utf-8"))["sheets"]
    ANS.mkdir(exist_ok=True)
    CLAIMS.mkdir(exist_ok=True)
    if cmd == "render":
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        for s, ids in order.items():
            t = [f"SHEET {s}: {len(ids)} items. Line a is the sentence with its main answer; the other lines hold the same sentence with another accepted answer."]
            for i in ids:
                x = items[i]
                t.append(f"\nITEM {i} | {x['title']} | {SF.LV.get(x['level'], '')}")
                t += [f"  {LETTERS[k]}) {filled(x['text'], fm)}" for k, fm in enumerate(forms(x["text"]))]
            (out / f"sheet_{s}.txt").write_text("\n".join(t) + "\n", encoding="utf-8")
        print(f"{len(order)} sheets written to {out}")
    elif cmd == "claim":
        if "--worker" not in sys.argv:
            sys.exit("usage: gap_alts.py claim --worker NAME   (prints a sheet, or NONE)")
        w = sys.argv[sys.argv.index("--worker") + 1]
        lk = open(DIR / "claims.lock", "w")                     # one claim at a time
        fcntl.flock(lk, fcntl.LOCK_EX)
        for s in sorted(order):
            c = CLAIMS / s
            if (s[1] == "S") != ("--special" in sys.argv):      # the sheets XS and YS go only to a run started with --special
                continue
            if (ANS / f"{s}.json").exists() or (c.exists() and time.time() - c.stat().st_mtime < 1800):
                continue
            try:
                fd = os.open(c, os.O_CREAT | os.O_EXCL | os.O_WRONLY) if not c.exists() else None
            except FileExistsError:
                continue
            if fd is None:
                c.write_text(w, encoding="utf-8")
            else:
                os.write(fd, w.encode())
                os.close(fd)
            print(s)
            return
        print("NONE")
    elif cmd == "submit":
        s, file = sys.argv[2], Path(sys.argv[3])
        if s not in order:
            sys.exit(f"FAIL\n- no sheet {s}")
        if (ANS / f"{s}.json").exists():
            sys.exit("FAIL\n- this sheet has answers; answers are not replaced")
        try:
            d = json.loads(file.read_text(encoding="utf-8"))
        except Exception as ex:                                  # noqa: BLE001
            sys.exit(f"FAIL\n- not JSON: {ex}")
        errs = []
        if not str(d.get("reader", "")).strip() or not str(d.get("model", "")).strip():
            errs.append('"reader" and "model" are needed')
        if d.get("read") != len(order[s]):
            errs.append(f'"read" must be the number of items you read; the sheet has {len(order[s])}')
        marks, seen = [], set()
        for m in d.get("marks") or []:
            i, ln, why = m.get("item"), str(m.get("line", "")).strip().lower()[:1], str(m.get("why", "")).strip()
            if i not in order[s]:
                errs.append(f"item {i} is not on sheet {s}")
                continue
            n = len(forms(items[i]["text"]))
            if ln not in LETTERS[:n] or not ln:
                errs.append(f"item {i}: line must be one of {', '.join(LETTERS[:n])}")
            elif len(why) < 8:
                errs.append(f"item {i} line {ln}: say in a few words what is wrong")
            elif (i, ln) in seen:
                errs.append(f"item {i} line {ln} is marked twice")
            else:
                seen.add((i, ln))
                marks.append({"item": i, "line": ln, "why": why})
        if errs:
            sys.exit("FAIL (nothing stored)\n" + "\n".join("- " + e for e in errs[:40]))
        (ANS / f"{s}.json").write_text(json.dumps({"sheet": s, "reader": d["reader"], "model": d["model"], "read": d["read"],
                                                   "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "marks": marks}, ensure_ascii=False, indent=0), encoding="utf-8")
        print(f"PASS: {len(marks)} lines marked on sheet {s}.")
    elif cmd == "status":
        got = sorted(p.stem for p in ANS.glob("*.json"))
        c = Counter()
        for g in got:
            for m in json.loads((ANS / f"{g}.json").read_text(encoding="utf-8"))["marks"]:
                c["key_term_lines_marked" if m["line"] == "a" else "accepted_answers_marked"] += 1
        print(json.dumps({"sheets": len(order), "sheets_answered": len(got), **dict(c)}))
    elif cmd == "apply":
        dry = "--dry" in sys.argv
        miss = [s for s in order if not (ANS / f"{s}.json").exists()]
        if miss:
            sys.exit(f"{len(miss)} sheets have no answers yet: {', '.join(miss[:8])}")
        marks = {}                                              # (item, line) -> [(pass, why)]
        for s in sorted(order):
            for m in json.loads((ANS / f"{s}.json").read_text(encoding="utf-8"))["marks"]:
                marks.setdefault((m["item"], m["line"]), []).append((s[0], m["why"]))
        by = {r["ref"]: r for r in C.collect()}
        n, rem, main, moved_on = Counter(), {}, {}, []
        for (i, ln), ws in sorted(marks.items()):
            x = items[i]
            r = by[x["ref"]]
            if r["lesson"]["facts"][x["fact"]] != x["text"]:    # the fact was changed after the list was made: nothing is done by rule
                moved_on.append({"item": i, "ref": x["ref"], "line": ln})
                n["marks_on_facts_changed_since"] += 1
                continue
            fm = forms(x["text"])
            why = " / ".join(f"{p}: {w}" for p, w in ws)
            n["lines_marked_by_both" if len({p for p, _ in ws}) == 2 else "lines_marked_by_one"] += 1
            if ln == "a":
                main.setdefault(x["ref"], []).append({"code": "S4", "where": f"fact {x['fact'] + 1}, main answer", "what": f"The sentence with its main answer {fm[0]!r} was marked in the check of accepted answers: {why}"})
                n["key_term_lines_marked"] += 1
            else:
                rem.setdefault(x["ref"], []).append({"fact": x["fact"], "alt": fm[LETTERS.index(ln)], "rule": "A", "why": why})
                n["accepted_answers_removed"] += 1
        lock = open(C.GAPS / "gap_fixes.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        stamp = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        fo = None if dry else F.FIX.open("a", encoding="utf-8")
        for ref, rs in sorted(rem.items()):
            new, quiz = SF.remove(by[ref]["lesson"], rs)
            bad = C.G.check_lesson(new)
            if bad:
                sys.exit(f"{ref}: {bad}")
            n["lessons_changed"] += 1
            n["quiz_answers_set_to_key_term"] += quiz
            if fo:
                fo.write(json.dumps({"ref": ref, "field": by[ref]["field"], "lesson": new, "written_utc": stamp,
                                     "why": "accepted answer removed (D69 addendum 14, check of accepted answers): " + "; ".join(f"{x['alt']!r} ({x['why'][:120]})" for x in rs)}, ensure_ascii=False) + "\n")
        if fo:
            fo.close()
        n["lessons_with_a_marked_key_term_line"] = len(main)
        if not dry:
            (DIR / "result.json").write_text(json.dumps({"applied_utc": stamp, "counts": dict(n), "removed": rem, "key_term_lines": main, "not_applied_fact_changed": moved_on},
                                                        ensure_ascii=False, indent=0), encoding="utf-8")
            fx = C.GAPS / "altsfix"                              # the fixer step reads this like a reading's findings
            (fx / "grades").mkdir(parents=True, exist_ok=True)
            (fx / "findings.json").write_text(json.dumps({ref: {"verdict": "marked in the check of accepted answers", "issues": iss} for ref, iss in main.items()}, ensure_ascii=False, indent=0), encoding="utf-8")
            (fx / "grades" / "grade_0001.json").write_text(json.dumps({"batch": 1, "reader": "check of accepted answers (gap_alts.py)", "written_utc": stamp,
                                                                       "note": "not a reading of lessons: the lessons with a marked key-term line", "lessons": [{"ref": ref} for ref in sorted(main)]}, ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps(dict(n), indent=1))


if __name__ == "__main__":
    main()
