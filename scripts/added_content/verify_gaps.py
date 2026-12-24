# Vidya Open: 3-source verification of the gap lessons (decision D69, plan rule 6d-5)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Runs the FROZEN verifier (vidya/verify3.py, unchanged) over every fact of the gap lessons.

Same settings and same run loop as verify_added.py (VIDYA_MATCH=meaning, VIDYA_G4=1, publishers =
verify3.DEFAULT_ENABLED). The lessons are read from runs/gaps/all_gap_lessons.jsonl, the list that gap_collect.py
writes after all corrections and moves; its SHA-256 goes into the manifest. Planted false facts: same generators as
verify_added.py, seed MASTER_SEED + 796, a seeded sample of 600, both fixed before any result of this run was seen.
This run is NOT part of the registered confirmatory analysis.

Usage: VIDYA_MATCH=meaning VIDYA_G4=1 python3 scripts/added_content/verify_gaps.py real|planted|count   (resumable)
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from vidya import MASTER_SEED  # noqa: E402
from vidya import verify3 as V  # noqa: E402
from vidya import verify3_run as R  # noqa: E402
from vidya.provenance import write_json, run_manifest  # noqa: E402
import verify_added as A  # noqa: E402

LESSONS = HERE / "runs" / "gaps" / "all_gap_lessons.jsonl"
OUT = ROOT / "runs" / "verify3_gaps"
SEED = MASTER_SEED + 796
PLANTED_SAMPLE = 600      # fixed before any result


def real_rows():
    rows = []
    for line in LESSONS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        l = d["lesson"]
        for k, fact in enumerate(l["facts"]):
            rows.append({"pack": f"gap-{d['field']}", "skill": f"{d['field']}:{d['level']}:{l['id']}", "ref": d["ref"],
                         "fact_id": f"{d['ref']}#f{k + 1}", "raw": fact, "planted_false": False})
    return rows


def planted_rows(rows):
    """verify_added.planted_rows with this run's seed."""
    rng = random.Random(SEED)
    out, keys = [], {}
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
    what = argv[0] if argv else "real"
    real = real_rows()
    if what == "count":
        print(json.dumps({"lessons": len({r["ref"] for r in real}), "facts": len(real)}))
        return None
    if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
        sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    planted = planted_rows(real)
    sample = random.Random(SEED).sample(planted, PLANTED_SAMPLE)
    rows = real if what == "real" else sample
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{what}: {len(rows)} rows (true facts {len(real)}, planted made {len(planted)}, planted sample {len(sample)})  publishers: {len(enabled)}", flush=True)
    name = "fact_verification" if what == "real" else "planted_verification"
    res = A._run(rows, enabled, OUT / f"partial_{what}.jsonl")
    write_json(OUT / f"{name}.json", res)
    write_json(OUT / f"manifest_{what}.json", run_manifest(
        "verify3_gaps_" + what, {"verifier": ROOT / "vidya/verify3.py", "lessons": LESSONS},
        {"results": OUT / f"{name}.json"},
        {"publishers_enabled": enabled, "publishers_dropped": sorted(set(V.DEFAULT_ENABLED) - set(enabled)),
         "match": "meaning", "g4": True, "planted_seed": SEED, "planted_made": len(planted), "planted_sample": PLANTED_SAMPLE},
        notes="Gap-lesson check (D69, plan rule 6d-5); reported apart from the confirmatory run. Snapshots as rebuilt "
              "on 18 Dec 2026 (runs/sources3/rebuild_20261218.md)."))
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
