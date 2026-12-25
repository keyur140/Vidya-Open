# Vidya Open: corrections of lesson pictures that the picture gate refuses (decision D69, picture gate D59c)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage:
  python3 scripts/added_content/gap_picture_fix.py check     every gap lesson's picture through the gate; prints the lessons it refuses
  python3 scripts/added_content/gap_picture_fix.py apply     stores the corrections of runs/gaps/picture_fixes.json in runs/gaps/gap_fixes.jsonl

The gate is the one of tests/test_pictures.py (vidya/svg_check.py): a number in a picture's caption must stand in the
lesson's title, text, worked example or aims, so that a picture never adds a number of its own. A correction replaces the
picture only (same kind, same three icons); every other part of the lesson stays as it is. It is stored like every hand
fix, with its reason, and gap_collect.py applies it. `apply` refuses a correction that does not pass the gate or the shape
check, and does nothing for a lesson that already has the corrected picture.

Easy words: a few pictures had a number in their caption that the lesson never says. This tool fixes the caption and
writes down why."""
from __future__ import annotations

import copy
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
import gap_collect as C                                         # noqa: E402
import gen_lessons as G                                         # noqa: E402

FIXES = C.GAPS / "picture_fixes.json"


def gate(l: dict) -> list[str]:
    """The problems the picture gate finds in this lesson's picture (the lesson context is that of svg_check.run())."""
    from vidya import svg_check
    from vidya.subjects import added
    p = l["picture"]
    ctx = " ".join([l.get("title", ""), *l.get("body", []), json.dumps(l.get("example", {}), ensure_ascii=False), *l.get("objectives", [])])
    return [e for e in svg_check.check_svg(added.flow_svg(p["kind"], p["items"], p["caption"]), ctx, l.get("id", "")) if not e.startswith("text may be cut off")]


def check() -> list:
    bad = [(r["ref"], e) for r in C.collect() for e in [gate(r["lesson"])] if e]
    print(json.dumps({"lessons": "all", "refused_by_the_picture_gate": len(bad), "refs": [b[0] for b in bad]}, indent=1))
    return bad


def apply() -> None:
    rows = {r["ref"]: r for r in C.collect()}
    out, same = [], 0
    for f in json.loads(FIXES.read_text(encoding="utf-8"))["fixes"]:
        r = rows[f["ref"]]
        l = copy.deepcopy(r["lesson"])
        old, new = l["picture"], f["picture"]
        if old == new:
            same += 1
            continue
        if old["kind"] != new["kind"] or [i["icon"] for i in old["items"]] != [i["icon"] for i in new["items"]]:
            sys.exit(f"{f['ref']}: a correction keeps the kind and the icons of the picture")
        l["picture"] = new
        errs = G.check_lesson(l) + gate(l)
        if errs:
            sys.exit(f"{f['ref']}: {errs}")
        out.append({"ref": f["ref"], "field": r["field"], "lesson": l, "why": f["why"], "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())})
    with open(C.GAPS / "gap_fixes.jsonl", "a", encoding="utf-8") as fh:
        for o in out:
            fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(json.dumps({"corrections_stored": len(out), "already_in_place": same}))


if __name__ == "__main__":
    {"check": check, "apply": apply}[sys.argv[1] if len(sys.argv) > 1 else "check"]()
