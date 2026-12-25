"""Full Atlas (exploratory, decision D75): the Atlas counted with each package's real subjects.

The registered Study 1 result (runs/confirmatory/study1/result.json) is not changed. This program counts the same
cells again with three changes, all written down in D75 before any count was made:
  1. each Kiwix package counts only for the subjects in scripts/atlas_full/strict_map.py (levels as registered);
  2. Wikimedia editions are taken from Wikimedia's official data files (all 618 open editions, D73 addendum 2);
  3. the non-commercial marks are matched on the package's project, not anywhere in its name
     ("limit" and "united" contained "mit" and "ted" in the registered rule).
Textbook libraries (Wikibooks, Wikiversity, LibreTexts, Open Textbook Library) name no subject per package. Until their
own subject lists are read (D75 step 2), the reading "names" reports two bounds: libraries counted for no subject and
for all 80 subjects.
Usage: python3 scripts/atlas_full/full_atlas.py names
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from vidya.catalog import load as load_catalog          # noqa: E402
from vidya.fetch import sources as S                    # noqa: E402
from vidya.provenance import run_manifest, write_json   # noqa: E402
from vidya.study import atlas as A                      # noqa: E402
import strict_map as M                                  # noqa: E402

FETCH = ROOT / "runs" / "confirmatory" / "study1" / "fetch"
OUT = ROOT / "runs" / "atlas_full"
NC_PROJECTS = {"khanacademy", "ted", "mit", "crashcourse", "ck12"}
LIBRARY_SOURCES = {"wikibooks", "wikiversity", "libretexts", "open_textbook_library"}


def kiwix_records(fetched: list[dict]) -> tuple[list[dict], dict]:
    out, tally = [], {}
    for r in fetched:
        if r["source"] != "kiwix_library":
            continue
        proj = M.parse(r["url"])[0]
        if r.get("field") == "all":
            f, why = M.fields(r["url"])
        else:
            f, why = [r["field"]], "field given by the registered rule"
        tally[why] = tally.get(why, 0) + 1
        rec = {**r, "kind": "structured" if M.structured(r["url"]) else "reference", "nc": proj in NC_PROJECTS}
        if why.startswith("textbook library"):
            rec["library"] = True
            out.append({**rec, "field": "all"})
        elif f == "ALL":
            out.append({**rec, "field": "all"})
        elif f:
            out.append({**rec, "field": None, "fields": f})
    return out, tally


_COVERAGE = A.coverage   # the frozen function, kept before analyse() is pointed at coverage_nc


def coverage_nc(evidence, fields, languages, catalog, include_nc=False):
    """A.coverage with the project-based non-commercial rule for Kiwix records (change 3)."""
    kiwix = [r for r in evidence if r["source"] == "kiwix_library" and (include_nc or not r.get("nc"))]
    other = [r for r in evidence if r["source"] != "kiwix_library"]
    cov = _COVERAGE(other, fields, languages, catalog, include_nc)
    k = _COVERAGE([{**r, "source": "wikipedia"} for r in kiwix], fields, languages, catalog)   # licence class of an open source
    for l in languages:
        for s in ("structured", "any"):
            cov[l][s] |= k[l][s]
    return cov


def analyse(evidence, fields, langs, catalog):
    try:
        A.coverage = coverage_nc
        return A.analyse(evidence, fields, langs, catalog)
    finally:
        A.coverage = _COVERAGE


def short(res: dict) -> dict:
    return {"primary": res["primary"], "tests": res["tests"], "top_languages": res.get("top_languages", [])[:20],
            "per_level_languages_with_structured": res.get("per_level_languages_with_structured")}


def evidence_names(libraries: str) -> tuple[list[dict], dict]:
    fields, _ = A.load_taxonomy()
    catalog = load_catalog()
    fetched = json.loads((ROOT / "data" / "catalog" / "evidence.json").read_text())
    base = A.catalog_evidence(catalog, fields) + A.manual_evidence()
    dfr = json.loads((FETCH / "datafiles_records_before_threshold.json").read_text())
    dfc = json.loads((FETCH / "datafiles_article_counts.json").read_text())
    wiki = S.apply_wiki_threshold(dfr["records"], dfc, S.WIKI_ARTICLE_THRESHOLD)
    kiwix, tally = kiwix_records(fetched)
    gut = [r for r in fetched if r["source"] == "gutenberg"]
    ev = base + wiki + kiwix + gut
    if libraries == "none":
        ev = [r for r in ev if not (r.get("library") or (r["source"] in LIBRARY_SOURCES and r.get("field") == "all"))]
    return ev, tally


def names() -> dict:
    fields, langs = A.load_taxonomy()
    catalog = load_catalog()
    res = {"reading": "names (D75 step 1): subjects from package names; textbook libraries as two bounds", "exploratory": True}
    for b in ("none", "all"):
        ev, tally = evidence_names(b)
        res[f"libraries_{b}"] = short(analyse(ev, fields, langs, catalog))
        res["kiwix_rules"] = tally
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reading", choices=["names"])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    r = names()
    a.out.mkdir(parents=True, exist_ok=True)
    write_json(a.out / "reading_names.json", r)
    write_json(a.out / "manifest_names.json", run_manifest(
        "atlas_full_names", inputs={"evidence": ROOT / "data" / "catalog" / "evidence.json", "strict_map": Path(M.__file__),
                                    "datafiles_records": FETCH / "datafiles_records_before_threshold.json",
                                    "datafiles_counts": FETCH / "datafiles_article_counts.json"},
        outputs={"result": a.out / "reading_names.json"}, params={"wikimedia_article_threshold": S.WIKI_ARTICLE_THRESHOLD},
        notes="Full Atlas, exploratory (D75 step 1)."))
    print("written", a.out / "reading_names.json")
