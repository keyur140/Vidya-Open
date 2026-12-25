# Vidya Open: lists of the English lessons that wait for a named expert, by subject field and level.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only (code)
"""Usage: python3 scripts/review_lists.py OUT_DIR

Writes from the pack files (nothing is typed in):
  waiting_lessons.csv   one row for each lesson a learner cannot open yet
  waiting_by_field.csv  how many wait, by field and level
A lesson with a contradicted fact is marked: the app does not let it be approved until the source conflict is resolved."""
import csv
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from vidya.build_app import learner_may_open  # noqa: E402


def rows():
    fields = {x["detailed"]: x["detailed_name"] for x in json.loads((ROOT / "data" / "taxonomy" / "isced_f_2013.json").read_text(encoding="utf-8"))}
    packs = []
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith(".build_report.json") or not (f.name.endswith("-en.json") or f.name.startswith("topics-")):
            continue
        packs.append(json.loads(f.read_text(encoding="utf-8")))
    for p in packs:
        if not p.get("requires_verification"):
            continue
        for s in p["skills"]:
            if learner_may_open(p, s):
                continue
            facts = (s.get("verification") or {}).get("facts") or []
            code = str(s.get("field") or "")
            yield {"level": s["level"], "field_code": code, "field": fields.get(code, ""), "pack": p["id"], "pack_title": p["title"], "lesson": s["id"], "title": s["title"],
                   "facts": len(s["facts"]), "facts_confirmed": sum(x.get("status") == "verified" for x in facts),
                   "a_source_disagrees": "yes" if any(x.get("status") == "conflict" for x in facts) else ""}


def main(out: Path) -> dict:
    out.mkdir(parents=True, exist_ok=True)
    data = sorted(rows(), key=lambda r: (r["field_code"], r["level"], r["pack"], r["title"]))
    with open(out / "waiting_lessons.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)
    n = Counter((r["field_code"], r["field"], r["level"]) for r in data)
    with open(out / "waiting_by_field.csv", "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(["field_code", "field"] + [f"level {x}" for x in range(9)] + ["all"])
        for c, name in sorted({(r["field_code"], r["field"]) for r in data}):
            v = [n[c, name, x] for x in range(9)]
            w.writerow([c, name, *v, sum(v)])
        v = [sum(r["level"] == x for r in data) for x in range(9)]
        w.writerow(["", "All fields", *v, sum(v)])
    return {"waiting": len(data), "by_level": v, "a_source_disagrees": sum(bool(r["a_source_disagrees"]) for r in data), "without_field_name": sum(not r["field"] for r in data),
            "fields": len({r["field_code"] for r in data})}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]))))
