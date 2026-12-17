# Vidya Open: load and gate-check the curriculum map of all subjects
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json

import yaml

from .provenance import ROOT, write_json

BANDS = {"early": [0], "primary": [1], "lower_sec": [2], "upper_sec": [3], "vocational": [4, 5], "bachelor": [6], "master": [7], "doctoral": [8]}


def load():
    return yaml.safe_load((ROOT / "data" / "curriculum_map.yaml").read_text(encoding="utf-8"))["fields"]


def build() -> dict:
    m = load()
    isced = {f["detailed"]: f for f in json.loads((ROOT / "data/taxonomy/isced_f_2013.json").read_text())}
    gates = {
        "every_isced_field_mapped": set(m) == set(isced),
        "names_match_unesco": all(m[c]["name"] == isced[c]["detailed_name"] for c in m),
        "every_field_has_topics": all(any(k in BANDS and v for k, v in f.items()) for f in m.values()),
        "only_known_bands": all(set(f) - {"name"} <= set(BANDS) for f in m.values()),
    }
    if not all(gates.values()):
        raise SystemExit(f"curriculum map gates failed: {gates}")
    topics = [{"field": c, "field_name": f["name"], "band": b, "levels": BANDS[b], "topic": t}
              for c, f in sorted(m.items()) for b, ts in f.items() if b in BANDS for t in ts]
    cells = {(t["field"], L) for t in topics for L in t["levels"]}
    write_json(ROOT / "app" / "data" / "curriculum_map.json", topics, pretty=False)
    return {"fields": len(m), "topics": len(topics), "field_level_cells_with_topics": len(cells),
            "field_level_cells_possible": 80 * 9, "gates": gates,
            "per_band": {b: sum(t["band"] == b for t in topics) for b in BANDS}}


if __name__ == "__main__":
    print(build())
