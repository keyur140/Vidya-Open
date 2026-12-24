#!/usr/bin/env python3
"""Sample audits of the gap lessons after the blind readings (decision D69, addenda 13 and 14).

An audit is a fresh blind reading of a seeded sample by new readers with the unchanged rubric
(runs/gaps/sweep/rubric.md) and the tools of the reading (gap_sweep.py with VIDYA_SWEEP=auditSEED).
It passes when no lesson of the sample is marked serious. A failed audit is kept, everything it found
is corrected, and a new audit is drawn with the next seed.

The sample has three parts, drawn in this order (a lesson is in one part only):
  A  simple random sample of all lessons that are offered (every gap lesson except the ones set aside)
  B  random sample of the lessons changed after their last blind reading, which no reader has seen in
     their present form. From addendum 14 on this is counted lesson by lesson: a change other than the
     removal of an accepted answer was stored at or after the time of the lesson's last grade in any
     reading or audit. (Audit 795 counted it by the time the second reading's order was made: commit 352f26b.)
  C  every lesson where a reader marked unsafe content (S2) or a correction's reason speaks of a safety
     matter (all of them that are not already in A or B)

  python3 gap_audit.py pools                 -> sizes of the pools (nothing is written)
  python3 gap_audit.py draw SEED [A B C]     -> runs/gaps/audit<SEED>/refs.json and strata.json (made once)
  python3 gap_audit.py result SEED           -> verdicts by part, from runs/gaps/audit<SEED>/grades
  python3 gap_audit.py reread OUT [--once]   -> OUT = the lessons no reader has seen as they now are (with --once: and
                                                the lessons read only once), for a further blind reading (addendum 14)
"""
from __future__ import annotations

import json
import random
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gap_collect as C                                         # noqa: E402

SIZES = (450, 150, 10 ** 6)                                     # C: all of its pool
SAFETY = re.compile(r"\bsafe(?:ty|ly)?\b|\bunsafe\b|hazard|danger|\bwarning\b|emergency|poison|toxic|\bburns?\b|injur|first aid|allerg|chok(?:e|ing)|\bdoses?\b"
                    r"|\badult\b|supervis|\bSun\b|electric shock|\bmains\b|\bfumes?\b|\bdust\b|sharp|cyanide|\blead\b", re.I)


def lines(p: Path) -> list:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def held() -> set:
    """Lessons set aside after a reader or fixer run was ended by the model's safeguards: never read, never sampled."""
    sw = C.GAPS / "sweep"
    out = set()
    order = json.loads((sw / "order.json").read_text(encoding="utf-8"))["batches"]
    for n, batch in enumerate(order, 1):
        if not (sw / "grades" / f"grade_{n:04d}.json").exists():
            out |= {x["ref"] for x in batch}
    q = json.loads((sw / "fix_queue.json").read_text(encoding="utf-8"))
    done = {d["ref"] for d in lines(sw / "fix_done.jsonl")}
    out |= {ref for ref in q["items"] if ref not in done}
    sa = C.GAPS / "set_aside.json"                          # D69 addendum 15: a run of the second model was stopped as well
    if sa.exists():
        out |= {x["ref"] for x in json.loads(sa.read_text(encoding="utf-8"))["lessons"]}
    return out


def special() -> set:
    """The lessons of D69 addendum 15 that another model reads in every step (addendum 16), without those set aside."""
    f = C.GAPS / "sweep3h" / "refs.json"
    return (set(json.loads(f.read_text(encoding="utf-8"))) if f.exists() else set()) - held()


def readings() -> dict:
    """ref -> the times (UTC, to the minute) at which a blind reader graded the lesson, over every reading and audit."""
    out = defaultdict(list)
    for d in sorted(C.GAPS.iterdir()):
        if d.is_dir() and re.fullmatch(r"sweep\d*[a-z]?|audit\d+d?", d.name) and (d / "grades").is_dir():
            for g in sorted((d / "grades").glob("grade_*.json")):
                j = json.loads(g.read_text(encoding="utf-8"))
                for l in j["lessons"]:
                    out[l["ref"]].append(j["written_utc"])
    return out


def changed(fixes: list) -> dict:
    """ref -> time of the last stored change that is more than the removal of an accepted answer."""
    out = {}
    for f in fixes:
        if not f.get("why", "").startswith("accepted answer removed"):
            out[f["ref"]] = max(out.get(f["ref"], ""), f.get("written_utc", ""))
    return out


def pools() -> dict:
    rows = C.collect()
    out = held()
    offered = sorted(r["ref"] for r in rows if r["ref"] not in out)
    fixes = lines(C.GAPS / "gap_fixes.jsonl")
    read, last = readings(), changed(fixes)
    unseen = sorted(x for x in offered if last.get(x, "") >= max(read.get(x) or ["9"]))     # never read: not here (it is in `held`)
    once = sorted(x for x in offered if len(read.get(x) or []) == 1)
    safety = set()
    for d in sorted(C.GAPS.iterdir()):
        f = d / "findings.json"
        if d.is_dir() and re.fullmatch(r"sweep\d*[a-z]?|audit\d+d?", d.name) and f.exists():
            safety |= {ref for ref, v in json.loads(f.read_text(encoding="utf-8")).items() if any(i.get("code") == "S2" for i in v["issues"])}
    safety |= {f["ref"] for f in fixes if f.get("why", "").startswith("blind reading") and SAFETY.search(f["why"])}
    return {"offered": offered, "unseen": unseen, "safety": sorted(safety - out), "held": sorted(out), "read_once": once}


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "pools":
        p = pools()
        print(json.dumps({k: len(v) for k, v in p.items()}))
        return
    if cmd == "reread":
        p = pools()
        refs = sorted(set(p["unseen"]) | (set(p["read_once"]) if "--once" in sys.argv else set()))
        Path(sys.argv[2]).write_text(json.dumps(refs, ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps({"lessons": len(refs), "unseen": len(p["unseen"]), "read_once": len(p["read_once"])}))
        return
    seed = int(sys.argv[2])
    d = C.GAPS / f"audit{seed}"
    if cmd == "draw":
        if (d / "refs.json").exists():
            sys.exit("refs.json exists: a sample is drawn once")
        na, nb, nc = (int(x) for x in sys.argv[3:6]) if len(sys.argv) >= 6 else SIZES
        p = pools()
        sp = special()                                          # addendum 16: part D, all of them, read by the other model
        p = {k: [x for x in v if x not in sp] if k in ("offered", "unseen", "safety") else v for k, v in p.items()}
        a = random.Random(seed).sample(p["offered"], na)
        pb = [x for x in p["unseen"] if x not in set(a)]
        b = random.Random(seed + 1000).sample(pb, min(nb, len(pb)))
        pc = [x for x in p["safety"] if x not in set(a) | set(b)]
        c = random.Random(seed + 2000).sample(pc, min(nc, len(pc)))
        d.mkdir(parents=True, exist_ok=True)
        (d / "strata.json").write_text(json.dumps({"seed": seed, "drawn_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                                   "pools": {k: len(v) for k, v in p.items()}, "A": sorted(a), "B": sorted(b), "C": sorted(c), "D": sorted(sp)},
                                                  ensure_ascii=False, indent=0), encoding="utf-8")
        (d / "refs.json").write_text(json.dumps(sorted(a + b + c), ensure_ascii=False, indent=0), encoding="utf-8")
        dd = d.with_name(d.name + "d")
        dd.mkdir(parents=True, exist_ok=True)
        (dd / "refs.json").write_text(json.dumps(sorted(sp), ensure_ascii=False, indent=0), encoding="utf-8")
        print(json.dumps({"A": len(a), "B": len(b), "C": len(c), "D": len(sp), "lessons": len(a) + len(b) + len(c) + len(sp), "pools": {k: len(v) for k, v in p.items()}}))
    elif cmd == "result":
        st = json.loads((d / "strata.json").read_text(encoding="utf-8"))
        part = {ref: k for k in "ABCD" for ref in st.get(k, [])}
        got, codes = {k: Counter() for k in "ABCD"}, Counter()
        serious = []
        for f in sorted((d / "grades").glob("grade_*.json")) + sorted((d.with_name(d.name + "d") / "grades").glob("grade_*.json")):
            for l in json.loads(f.read_text(encoding="utf-8"))["lessons"]:
                got[part[l["ref"]]][l["verdict"]] += 1
                if l["verdict"] == "serious":
                    serious.append({"ref": l["ref"], "part": part[l["ref"]], "issues": [i for i in l["issues"] if i["code"] != "M"]})
                codes.update({i["code"] for i in l["issues"]})
        read = sum(sum(c.values()) for c in got.values())
        print(json.dumps({"seed": seed, "lessons": len(part), "read": read, "by_part": {k: dict(v) for k, v in got.items()}, "lessons_by_code": dict(codes),
                          "serious": len(serious), "result": ("PASS" if not serious else "FAIL") if read == len(part) else "not complete"}, ensure_ascii=False))
        for s in serious:
            print(json.dumps(s, ensure_ascii=False)[:600])


if __name__ == "__main__":
    main()
