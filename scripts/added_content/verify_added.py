# Vidya Open: 3-source verification of the added English lessons (0.2.0 additions, plan rule 6d-5)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Runs the FROZEN verifier (vidya/verify3.py, unchanged) over every fact of the added lessons.

Settings are the registered ones: VIDYA_MATCH=meaning, VIDYA_G4=1, publishers = verify3.DEFAULT_ENABLED
(minus any publisher whose snapshot could not be rebuilt; that is recorded in the manifest).
Planted false facts are made with the same generators as the development run (plant_false, plant_cross,
traps), seed MASTER_SEED + 786, fixed before any result of this run was seen. They measure false acceptance
on the new content and are reported apart. This run is NOT part of the registered confirmatory analysis.

Usage: VIDYA_MATCH=meaning VIDYA_G4=1 python3 scripts/added_content/verify_added.py [--limit N] [--no-planted]
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from vidya import MASTER_SEED  # noqa: E402
from vidya import verify3 as V  # noqa: E402
from vidya import verify3_run as R  # noqa: E402
from vidya.provenance import write_json, run_manifest  # noqa: E402

OUT = ROOT / "runs" / "verify3_added"


def real_rows():
    rows = []
    for f in sorted((ROOT / "data" / "added" / "lessons").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for l in d["lessons"]:
            for k, fact in enumerate(l["facts"]):
                rows.append({"pack": f"added-{d['field']}", "skill": f"{d['field']}:{l['level']}:{l['id']}",
                             "fact_id": f"{d['field']}:{l['level']}#f{k + 1}", "raw": fact, "planted_false": False})
    return rows


def planted_rows(rows):
    rng = random.Random(MASTER_SEED + 786)
    out = []
    keys = {}
    for r in rows:
        k = V.parse_fact(r["raw"])[1]
        if k:
            keys.setdefault(r["pack"], []).append(k)
    for r in rows:
        f2 = V.plant_false(r["raw"], rng)
        if f2 and f2 != r["raw"]:
            out.append({**r, "fact_id": r["fact_id"] + "-FALSE", "raw": f2, "planted_false": True, "planted_kind": "curated swap or number change"})
        f3 = V.plant_cross(r["raw"], keys.get(r["pack"], []), rng)
        if f3 and f3 != r["raw"]:
            out.append({**r, "fact_id": r["fact_id"] + "-FALSEX", "raw": f3, "planted_false": True, "planted_kind": "key answer of another fact"})
    out += R.traps(rows, rng)
    return out


def main(argv):
    if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
        sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    rows = real_rows()
    if "--no-planted" not in argv:
        rows = rows + planted_rows(rows)
    if "--limit" in argv:
        rows = rows[: int(argv[argv.index("--limit") + 1])]
    print(f"facts: {sum(not r['planted_false'] for r in rows)}  planted false: {sum(r['planted_false'] for r in rows)}  publishers: {len(enabled)}", flush=True)
    out = OUT if "--limit" not in argv else OUT / "probe"
    res = V.run(rows, tuple(enabled), out)
    write_json(out / "manifest.json", run_manifest(
        "verify3_added", {"verifier": ROOT / "vidya/verify3.py", "lessons": ROOT / "data/added/additions.json"},
        {"results": out / "fact_verification.json"},
        {"publishers_enabled": enabled, "publishers_dropped": sorted(set(V.DEFAULT_ENABLED) - set(enabled)),
         "match": "meaning", "g4": True, "planted_seed": MASTER_SEED + 786},
        notes="Added-lesson check (plan rule 6d-5); reported apart from the confirmatory run. Snapshots rebuilt 18 Dec 2026 "
              "from live pages, so they are not byte-equal to the November snapshots."))
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
