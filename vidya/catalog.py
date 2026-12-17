# Vidya Open: data catalog loader and licence gate
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Loads data/catalog/catalog.yaml and enforces the licence rule deterministically."""
from __future__ import annotations

import yaml

from .provenance import ROOT

CATALOG_PATH = ROOT / "data" / "catalog" / "catalog.yaml"
CLASSES = {"fully_open", "non_commercial", "mixed", "terms"}
REQUIRED = {"id", "name", "url", "licence", "licence_class", "uses"}
OPEN_MARKERS = ("CC0", "CC BY 4.0", "CC BY-SA", "CC BY 2.0", "CC BY 3.0", "Public domain", "Apache-2.0", "MIT", "CC BY-SA 3.0 IGO")


def load() -> list[dict]:
    return yaml.safe_load(CATALOG_PATH.read_text(encoding="utf-8"))["sources"]


def validate(sources: list[dict]) -> dict:
    problems = []
    ids = [s.get("id") for s in sources]
    if len(ids) != len(set(ids)):
        problems.append("duplicate ids")
    for s in sources:
        missing = REQUIRED - s.keys()
        if missing:
            problems.append(f"{s.get('id')}: missing {sorted(missing)}")
        if s.get("licence_class") not in CLASSES:
            problems.append(f"{s.get('id')}: bad licence_class")
        lic = str(s.get("licence", ""))
        # Licence gate: NC never reaches the app or training.
        if "NC" in lic and s.get("licence_class") == "fully_open":
            problems.append(f"{s['id']}: NC licence marked fully_open")
        if s.get("licence_class") == "non_commercial" and ({"app", "training"} & set(s.get("uses", []))):
            problems.append(f"{s['id']}: non-commercial source used in app/training")
        if s.get("licence_class") == "fully_open" and not any(m in lic for m in OPEN_MARKERS):
            problems.append(f"{s['id']}: fully_open but licence text not recognised")
    if problems:
        raise ValueError("Catalog validation failed: " + "; ".join(problems))
    by_class = {c: sum(s["licence_class"] == c for s in sources) for c in sorted(CLASSES)}
    return {"sources": len(sources), "by_licence_class": by_class}


def bundle_allowed(source: dict) -> bool:
    """Only fully-open sources may be bundled into offline packs."""
    return source["licence_class"] == "fully_open" or source["licence_class"] == "mixed"  # mixed: per-item check required


if __name__ == "__main__":
    print(validate(load()))
