# Vidya Open: Study 1, the Free Education Atlas
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""How much of the world's education (80 fields x 9 levels x ~7,000 living languages) is
available free, offline-capable and openly licensed?

Pure, deterministic functions: evidence records -> coverage cube -> estimands and tests.
Preregistered rules (see preregistration/osf_preregistration.md, section 4):
  * A cell (field, level, language) is COVERED-STRUCTURED if >= 1 evidence record of kind
    'structured' from an open source exists for it; COVERED-ANY if any open record exists.
  * 'all' in a record's field expands to all 80 detailed fields.
  * Open = licence_class fully_open, or mixed with item-level licence judged open by rule.
    Non-commercial (NC) evidence is excluded from primary outcomes; reported in a sensitivity analysis.
"""
from __future__ import annotations

import json
import random
from collections import defaultdict

import numpy as np

from ..catalog import load as load_catalog
from ..provenance import ROOT
from . import stats as st

STRUCTURED_SOURCES = {"openstax", "open_textbook_library", "siyavula", "libretexts", "mit_ocw", "khan_academy", "ck12",
                      "storyweaver", "african_storybook", "bloom_library", "global_digital_library", "wikibooks",
                      "wikiversity", "tatoeba"}
KIWIX_NC_MARKERS = ("khan", "ted", "mit", "crashcourse", "ck12")
EARLY_LEVELS, TERTIARY_LEVEL = (0, 1), 6


def load_taxonomy():
    t = ROOT / "data" / "taxonomy"
    fields = [f["detailed"] for f in json.loads((t / "isced_f_2013.json").read_text())]
    langs = json.loads((t / "languages_iso639_3.json").read_text())
    return fields, langs


def catalog_evidence(catalog: list[dict], fields: list[str]) -> list[dict]:
    """Evidence implied directly by catalog entries that list explicit languages + fields."""
    out = []
    for s in catalog:
        if "atlas" not in s.get("uses", []) or not isinstance(s.get("languages"), list):
            continue
        fl = s.get("fields", "all")
        if not (fl == "all" or isinstance(fl, list)):
            continue
        for lg in s["languages"]:
            out.append({"source": s["id"], "language": lg, "field": "all" if fl == "all" else None, "fields": None if fl == "all" else fl,
                        "levels": s.get("levels", []), "kind": "structured" if s["id"] in STRUCTURED_SOURCES else "reference", "count": None})
    return out


def manual_evidence(path=None) -> list[dict]:
    """Team-recorded evidence for sources listing 'many' languages (data/catalog/manual_evidence.csv)."""
    import csv
    path = path or (ROOT / "data" / "catalog" / "manual_evidence.csv")
    if not path.exists():
        return []
    rows = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip() and not l.lstrip().startswith("#")]
    out = []
    for r in csv.DictReader(rows):
        out.append({"source": r["source"], "language": r["language_iso639_3"], "field": r["field_isced_f"],
                    "levels": [int(x) for x in r["levels"].split(";") if x.strip()], "kind": r["kind"], "url": r.get("evidence_url")})
    return out


def licence_of(rec: dict, catalog_by_id: dict) -> str:
    src = catalog_by_id.get(rec["source"])
    cls = src["licence_class"] if src else "unknown"
    if rec["source"] == "kiwix_library":
        return "non_commercial" if any(m in str(rec.get("url", "")).lower() for m in KIWIX_NC_MARKERS) else "open"
    if cls in ("fully_open", "mixed", "terms"):
        return "open"
    return "non_commercial" if cls == "non_commercial" else "unknown"


def coverage(evidence: list[dict], fields: list[str], languages: list[str], catalog: list[dict], include_nc: bool = False) -> dict:
    """Returns {lang: {'structured': set[(field, level)], 'any': set[(field, level)]}} for the given languages."""
    cat = {s["id"]: s for s in catalog}
    fset, lset = set(fields), set(languages)
    cov = {l: {"structured": set(), "any": set()} for l in languages}
    for r in evidence:
        lg = r.get("language")
        if lg not in lset:
            continue
        lic = licence_of(r, cat)
        if lic == "unknown" or (lic == "non_commercial" and not include_nc):
            continue
        fl = fields if r.get("field") == "all" else (r.get("fields") or [r.get("field")])
        cells = {(f, int(L)) for f in fl if f in fset for L in r.get("levels", []) if 0 <= int(L) <= 8}
        cov[lg]["any"] |= cells
        if r.get("kind") == "structured":
            cov[lg]["structured"] |= cells
    return cov


def analyse(evidence: list[dict], fields: list[str], langs: list[dict], catalog: list[dict]) -> dict:
    living = [l["code"] for l in langs if l["type"] == "living"]
    n_cells = len(fields) * 9
    cov = coverage(evidence, fields, living, catalog)
    cov_nc = coverage(evidence, fields, living, catalog, include_nc=True)
    C = {l: len(cov[l]["structured"]) / n_cells for l in living}
    A = {l: len(cov[l]["any"]) / n_cells for l in living}

    total_cells = n_cells * len(living)
    struct_cells = sum(len(c["structured"]) for c in cov.values())
    any_cells = sum(len(c["any"]) for c in cov.values())
    any_nc_cells = sum(len(c["any"]) for c in cov_nc.values())

    # H1: fewer than 10% of living languages have structured coverage of >= 25% of field x level cells.
    k1 = sum(v >= 0.25 for v in C.values())
    p_h1 = st.binom_test_less(k1, len(living), 0.10)
    # H2: early-years structured coverage is more widespread across languages than tertiary (paired, McNemar).
    early = {l: any(L in EARLY_LEVELS for _, L in cov[l]["structured"]) for l in living}
    tert = {l: any(L == TERTIARY_LEVEL for _, L in cov[l]["structured"]) for l in living}
    b = sum(early[l] and not tert[l] for l in living)
    c = sum(tert[l] and not early[l] for l in living)
    p_h2 = st.mcnemar_exact(b, c)
    tests = st.holm({"H1": p_h1, "H2": p_h2})

    per_level = {L: st.prop(sum(any(LL == L for _, LL in cov[l]["structured"]) for l in living), len(living)) for L in range(9)}
    per_field_langs = defaultdict(int)
    for l in living:
        for f in {f for f, _ in cov[l]["structured"]}:
            per_field_langs[f] += 1
    zero_struct = sum(1 for v in C.values() if v == 0)
    top = sorted(living, key=lambda l: (-C[l], l))[:20]
    return {
        "n_living_languages": len(living), "n_fields": len(fields), "n_levels": 9, "n_cells_total": total_cells,
        "primary": {
            "share_cells_structured_open": st.prop(struct_cells, total_cells),
            "share_cells_any_open": st.prop(any_cells, total_cells),
            "languages_with_zero_structured_open": st.prop(zero_struct, len(living)),
            "languages_with_structured_ge_25pct": st.prop(k1, len(living)),
            "gini_structured_coverage_across_languages": st.gini(list(C.values())),
            "median_language_structured_coverage": float(np.median(list(C.values()))),
        },
        "tests": {"H1": {"k": k1, "n": len(living), "p0": 0.10, "alternative": "less", **tests["H1"]},
                  "H2": {"early_only": b, "tertiary_only": c, "alternative": "early > tertiary", **tests["H2"]}},
        "sensitivity_including_non_commercial": {"share_cells_any": st.prop(any_nc_cells, total_cells),
                                                 "cells_added_by_nc_only": any_nc_cells - any_cells},
        "per_level_languages_with_structured": per_level,
        "per_field_languages_with_structured": dict(sorted(per_field_langs.items())),
        "top_languages": [{"code": l, "structured": round(C[l], 4), "any": round(A[l], 4)} for l in top],
    }


# ---------------------------------------------------------------- synthetic validation (known-answer worlds)
def _world_tiny():
    fields = ["0541", "0542", "0511"]
    langs = [{"code": c, "type": "living"} for c in ("aaa", "bbb", "ccc", "ddd")]
    cat = [{"id": "openstax", "licence_class": "mixed"}, {"id": "khan_academy", "licence_class": "non_commercial"},
           {"id": "wikipedia", "licence_class": "fully_open"}]
    ev = [
        {"source": "openstax", "language": "aaa", "field": "0541", "levels": [3, 6], "kind": "structured"},
        {"source": "wikipedia", "language": "aaa", "field": "all", "levels": [3], "kind": "reference"},
        {"source": "khan_academy", "language": "bbb", "field": "0541", "levels": [1], "kind": "structured"},  # NC: excluded
        {"source": "openstax", "language": "ccc", "field": "0511", "levels": [0, 1], "kind": "structured"},
        {"source": "openstax", "language": "zzz", "field": "0511", "levels": [0], "kind": "structured"},     # unknown language
    ]
    expect = {"struct_cells": 4, "any_cells": 4 + 2, "zero_struct": 2, "nc_added": 1}  # aaa: (0541,3),(0541,6); ccc: (0511,0),(0511,1)
    return fields, langs, cat, ev, expect


def validate_synthetic(n_null: int = 200, seed: int = 20261111) -> dict:
    checks = {}
    fields, langs, cat, ev, ex = _world_tiny()
    r = analyse(ev, fields, langs, cat)
    checks["W1_structured_cells_exact"] = r["primary"]["share_cells_structured_open"]["k"] == ex["struct_cells"]
    checks["W1_any_cells_exact"] = r["primary"]["share_cells_any_open"]["k"] == ex["any_cells"]
    checks["W1_zero_struct_exact"] = r["primary"]["languages_with_zero_structured_open"]["k"] == ex["zero_struct"]
    checks["W1_nc_excluded_then_counted_in_sensitivity"] = r["sensitivity_including_non_commercial"]["cells_added_by_nc_only"] == ex["nc_added"]

    rng = random.Random(seed)
    F = [f"{i:04d}" for i in range(10)]

    def planted(p_early, p_tert, n=400):
        L = [{"code": f"l{i:03d}", "type": "living"} for i in range(n)]
        cat2 = [{"id": "storyweaver", "licence_class": "fully_open"}, {"id": "openstax", "licence_class": "mixed"}]
        evs = []
        for l in L:
            if rng.random() < p_early:
                evs.append({"source": "storyweaver", "language": l["code"], "field": F[0], "levels": [0, 1], "kind": "structured"})
            if rng.random() < p_tert:
                evs.append({"source": "openstax", "language": l["code"], "field": F[1], "levels": [6], "kind": "structured"})
        return F, L, cat2, evs

    f2, l2, c2, e2 = planted(0.30, 0.10)
    r2 = analyse(e2, f2, l2, c2)
    checks["W2_planted_early_advantage_detected"] = r2["tests"]["H2"]["reject_h0"]
    fp = 0
    for _ in range(n_null):
        f3, l3, c3, e3 = planted(0.15, 0.15, n=200)
        fp += analyse(e3, f3, l3, c3)["tests"]["H2"]["p"] <= 0.05
    checks["W3_null_false_positive_rate_le_7pct"] = fp / n_null <= 0.07
    f4, l4, c4, e4 = planted(0.0, 0.0)
    r4 = analyse(e4, f4, l4, c4)
    checks["W4_empty_world_zero_coverage"] = r4["primary"]["share_cells_structured_open"]["k"] == 0
    return {"checks": checks, "h2_null_false_positive_rate": fp / n_null, "passed": all(checks.values())}


def run(evidence_path=None) -> dict:
    fields, langs = load_taxonomy()
    catalog = load_catalog()
    evidence = catalog_evidence(catalog, fields)
    evidence += manual_evidence()
    ep = evidence_path or (ROOT / "data" / "catalog" / "evidence.json")
    fetched = ep.exists()
    if fetched:
        evidence += json.loads(ep.read_text())
    res = analyse(evidence, fields, langs, catalog)
    res["evidence"] = {"records": len(evidence), "fetched_sources_included": fetched,
                       "status": "CONFIRMATORY-ELIGIBLE (after OSF freeze)" if fetched else
                       "CATALOG-ONLY PREVIEW: run `python -m vidya.fetch.sources` with internet for the real Atlas"}
    return res
