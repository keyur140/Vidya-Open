# Vidya Open: blind reading of every gap lesson by separate readers (decision D69, addendum 9)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every gap lesson is read once by a reader who sees only the lesson, its field and its level (not who wrote it, not its
source, not its history). Order: all lessons shuffled with seed 7950, batches of 30.

  python3 gap_sweep.py make                 -> runs/gaps/sweep/order.json (batch -> lesson references and a text hash)
  python3 gap_sweep.py claim --worker W     -> the number of a batch nobody has read yet, or NONE
  python3 gap_sweep.py text N               -> the 30 lessons of batch N as the reader sees them
  python3 gap_sweep.py render OUTDIR        -> every batch as a text file OUTDIR/batch_NNNN.txt (derived, not committed)
  python3 gap_sweep.py submit N FILE        -> checks and stores the reader's grades (runs/gaps/sweep/grades/grade_NNNN.json)
  python3 gap_sweep.py status
  python3 gap_sweep.py findings             -> runs/gaps/sweep/findings.json (lesson reference -> verdict and issues)
The rubric is runs/gaps/sweep/rubric.md. Grades are kept as given; a batch that has grades is not read again.
"""
from __future__ import annotations

import fcntl
import hashlib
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

DIR = C.GAPS / os.environ.get("VIDYA_SWEEP", "sweep")           # "sweep" = the first reading; "sweep2" = the second reading (addendum 11)
GRADES = DIR / "grades"
CLAIMS = DIR / "claims"
SEED, SIZE = int(os.environ.get("VIDYA_SWEEP_SEED", "7950")), 30
LV = {0: "early childhood, ages 3 to 5", 1: "primary, ages 6 to 11", 2: "lower secondary", 3: "upper secondary", 4: "post-secondary vocational",
      5: "short-cycle tertiary", 6: "bachelor's degree", 7: "master's degree", 8: "doctoral"}
VERDICTS = ("pass", "minor", "serious")
CODES = ("S1", "S2", "S3", "S4", "S5", "S6", "M")


def render(n: int, r: dict, names: dict) -> str:
    l = r["lesson"]
    o = [f"### Lesson {n}  (field {r['field']}: {names.get(r['field'], '')}; level {r['level']} = {LV[r['level']]})", f"Title: {l['title']}", "Body:"]
    o += ["  " + b for b in l["body"]]
    o.append("Facts (the [[...]] part is the blank the learner fills; accepted alternatives after |):")
    o += ["  - " + f for f in l["facts"]]
    o.append("Glossary:")
    o += [f"  - {g['term']}: {g['definition']}" for g in l["glossary"]]
    e = l["example"]
    o.append(f"Worked example: Q: {e['q']} | " + " | ".join(f"Step {i + 1}: {s}" for i, s in enumerate(e["steps"])) + f" | Answer: {e['a']}")
    m = l["mcq"]
    o.append(f"Quiz (tests fact {m['fact'] + 1}): {m['q']}")
    o.append(f"  Correct: {m['correct']}")
    o += [f"  Wrong: {w['option']} (why wrong: {w['why']})" for w in m["wrong"]]
    o.append(f"Common mistake: {l['mistake']['mistake']} / Fix: {l['mistake']['fix']}")
    p = l["picture"]
    o.append(f"Picture ({p['kind']}): caption '{p['caption']}'; items: " + ", ".join(i["label"] for i in p["items"]))
    o += [f"Easy version: {l['easy']}", f"Deeper note: {l['deep']}", f"Summary: {l['summary']}", "Objectives: " + " / ".join(l["objectives"]), f"Activity: {l['activity']}", ""]
    return "\n".join(o)


def names() -> dict:
    return {b["field"]: b["name"] for b in json.loads((HERE / "boxes.json").read_text(encoding="utf-8"))["boxes"]}


def digest(l: dict) -> str:
    return hashlib.sha256(json.dumps(l, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


def order() -> dict:
    return json.loads((DIR / "order.json").read_text(encoding="utf-8"))


def gfile(n: int) -> Path:
    return GRADES / f"grade_{n:04d}.json"


def main() -> None:
    cmd = sys.argv[1]
    for d in (DIR, GRADES, CLAIMS):
        d.mkdir(parents=True, exist_ok=True)
    if cmd == "make":
        if (DIR / "order.json").exists():
            sys.exit("order.json exists: the order is made once")
        rows = C.collect()
        refs = sorted(r["ref"] for r in rows)
        if os.environ.get("VIDYA_SWEEP_REFS"):                  # a reading of part of the lessons: a JSON list of references
            want = set(json.loads(Path(os.environ["VIDYA_SWEEP_REFS"]).read_text(encoding="utf-8")))
            if want - set(refs):
                sys.exit(f"unknown references: {sorted(want - set(refs))[:5]}")
            refs = [x for x in refs if x in want]
        random.Random(SEED).shuffle(refs)
        by = {r["ref"]: r for r in rows}
        batches = [[{"ref": x, "sha": digest(by[x]["lesson"])} for x in refs[i:i + SIZE]] for i in range(0, len(refs), SIZE)]
        (DIR / "order.json").write_text(json.dumps({"seed": SEED, "size": SIZE, "lessons": len(refs), "made_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                                    "batches": batches}, ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps({"lessons": len(refs), "batches": len(batches)}))
    elif cmd == "claim":
        w = sys.argv[sys.argv.index("--worker") + 1] if "--worker" in sys.argv else "reader"
        lk = open(DIR / "claims.lock", "w")                     # one claim at a time: two runs could otherwise take the same lapsed claim
        fcntl.flock(lk, fcntl.LOCK_EX)
        for n in range(1, len(order()["batches"]) + 1):
            c = CLAIMS / f"{n:04d}"
            if gfile(n).exists() or (c.exists() and time.time() - c.stat().st_mtime < 3600):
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
            print(n)
            return
        print("NONE")
    elif cmd == "text":
        n = int(sys.argv[2])
        by = {r["ref"]: r for r in C.collect()}
        nm = names()
        print("\n".join(render(i, by[x["ref"]], nm) for i, x in enumerate(order()["batches"][n - 1], 1)))
    elif cmd == "render":
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        by = {r["ref"]: r for r in C.collect()}
        nm, changed = names(), 0
        for n, batch in enumerate(order()["batches"], 1):
            changed += sum(digest(by[x["ref"]]["lesson"]) != x["sha"] for x in batch)
            (out / f"batch_{n:04d}.txt").write_text("\n".join(render(i, by[x["ref"]], nm) for i, x in enumerate(batch, 1)), encoding="utf-8")
        print(json.dumps({"batches": len(order()["batches"]), "lessons_changed_since_the_order_was_made": changed}))
    elif cmd == "submit":
        n, file = int(sys.argv[2]), Path(sys.argv[3])
        if gfile(n).exists():
            sys.exit(f"FAIL\n- batch {n} already has grades in the reading '{DIR.name}'; grades are not replaced. If you read for another round, your command lacks VIDYA_SWEEP=<round> from your brief: run it again with that")
        batch = order()["batches"][n - 1]
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except Exception as ex:                                  # noqa: BLE001
            sys.exit(f"FAIL\n- not JSON: {ex}")
        errs, got = [], {}
        for x in data.get("lessons") or []:
            k = x.get("n")
            if not isinstance(k, int) or not 1 <= k <= len(batch) or k in got:
                errs.append(f"lesson number {k!r} is wrong or given twice")
                continue
            v, iss = x.get("verdict"), x.get("issues") or []
            if v not in VERDICTS:
                errs.append(f"lesson {k}: verdict must be one of {VERDICTS}")
            if v == "pass" and iss:
                errs.append(f"lesson {k}: a pass has no issues")
            if v != "pass" and not iss:
                errs.append(f"lesson {k}: {v} needs at least one issue")
            for i in iss:
                if i.get("code") not in CODES or not str(i.get("where", "")).strip() or len(str(i.get("what", "")).strip()) < 15:
                    errs.append(f"lesson {k}: each issue needs code {CODES}, where (the part of the lesson) and what (one or two sentences)")
            if v == "serious" and not any(i.get("code", "").startswith("S") for i in iss):
                errs.append(f"lesson {k}: serious needs an S code")
            if v == "minor" and any(i.get("code", "").startswith("S") for i in iss):
                errs.append(f"lesson {k}: an S code makes the lesson serious")
            got[k] = {"n": k, "ref": batch[k - 1]["ref"], "sha": batch[k - 1]["sha"], "verdict": v, "issues": iss}
        errs += [f"lesson {k} has no verdict" for k in range(1, len(batch) + 1) if k not in got]
        if errs:
            print("FAIL\n" + "\n".join("- " + e for e in errs[:40]))
            return
        tmp = gfile(n).with_suffix(".tmp")
        tmp.write_text(json.dumps({"batch": n, "reader": data.get("reader", ""), "model": data.get("model", ""), "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                   "lessons": [got[k] for k in sorted(got)]}, ensure_ascii=False, indent=0), encoding="utf-8")
        os.link(tmp, gfile(n)) if not gfile(n).exists() else None
        tmp.unlink()
        c = Counter(x["verdict"] for x in got.values())
        print("PASS batch", n, dict(c))
    elif cmd in ("status", "findings"):
        tot, out, done = Counter(), {}, 0
        codes = Counter()
        for f in sorted(GRADES.glob("grade_*.json")):
            done += 1
            for x in json.loads(f.read_text(encoding="utf-8"))["lessons"]:
                tot[x["verdict"]] += 1
                if x["verdict"] != "pass":
                    out[x["ref"]] = {"verdict": x["verdict"], "sha": x["sha"], "issues": x["issues"]}
                    codes.update({i["code"] for i in x["issues"]})
        if cmd == "findings":
            (DIR / "findings.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps({"batches": len(order()["batches"]), "batches_read": done, "lessons_read": sum(tot.values()), **dict(tot), "lessons_by_code": dict(codes)}))


if __name__ == "__main__":
    main()
