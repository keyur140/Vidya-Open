#!/usr/bin/env python3
# Vidya Open: Study 1 (the Free Education Atlas), the analysis of the single download. Decision D73.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Written and committed before the download was made (D73), so no number could shape it.

  primary        the registered analysis as written: vidya.study.atlas.run() on the evidence of the registered program
  sensitivity    the four analyses of plan section 4.8: non-commercial material included; a Wikimedia edition counts from
                 1,000 and from 100,000 articles; Project Gutenberg left out. Each is the registered function
                 vidya.study.atlas.analyse() on changed evidence; nothing of the analysis is written again here.
  cross_check    added by D73, not registered: the Wikimedia part taken from Wikimedia's official data files instead of
                 its live interface, and a comparison of the two edition lists and of every article count.

vidya/study/atlas.py, vidya/fetch/sources.py, vidya/catalog.py and vidya/study/stats.py are byte-identical to the
registered commit (checked below and stored with the result). H1 and H2 are descriptive (plan section 2b); H2 is labelled
exploratory when the manual evidence file has no rows (plan section 4.7)."""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.catalog import load as load_catalog          # noqa: E402
from vidya.fetch import sources as S                    # noqa: E402
from vidya.provenance import canonical_json, run_manifest, write_json   # noqa: E402
from vidya.study import atlas as A                      # noqa: E402

REGISTERED_COMMIT = "7bdf0c53c00d3276236d79a870f73befb7158b68"
FROZEN_FILES = ("vidya/study/atlas.py", "vidya/fetch/sources.py", "vidya/catalog.py", "vidya/study/stats.py",
                "data/catalog/catalog.yaml", "data/catalog/manual_evidence.csv",
                "data/taxonomy/isced_f_2013.json", "data/taxonomy/languages_iso639_3.json")
KEEP = ("n_living_languages", "n_cells_total", "primary", "tests", "sensitivity_including_non_commercial",
        "per_level_languages_with_structured")


def frozen_check() -> dict:
    """Each analysis file compared with the registered commit (git blob of the file against the working copy)."""
    out = {}
    for f in FROZEN_FILES:
        try:
            reg = subprocess.run(["git", "show", f"{REGISTERED_COMMIT}:{f}"], cwd=ROOT, capture_output=True, check=True).stdout
            out[f] = "identical to the registered commit" if reg == (ROOT / f).read_bytes() else "DIFFERS from the registered commit"
        except Exception:
            out[f] = "not compared (no git history here); sha256 " + hashlib.sha256((ROOT / f).read_bytes()).hexdigest()
    return out


def short(res: dict) -> dict:
    return {k: res[k] for k in KEEP if k in res}


def analyse_with_nc(evidence, fields, langs, catalog) -> dict:
    """The registered analyse() with non-commercial material counted in every estimand: its own coverage() is called
    with include_nc=True, nothing else changes."""
    orig = A.coverage
    A.coverage = lambda ev, f, l, c, include_nc=False: orig(ev, f, l, c, include_nc=True)
    try:
        return A.analyse(evidence, fields, langs, catalog)
    finally:
        A.coverage = orig


def compare(live_sites, live_counts, df_sites, threshold) -> dict:
    """Edition by edition: the registered program's list and counts against the data files."""
    live = {(s["project"], s["dbname"]): s for s in live_sites}
    data = {(s["project"], s["dbname"]): s for s in df_sites if not s.get("not_a_language_edition")}
    both = sorted(set(live) & set(data))
    lc = lambda k: live_counts.get(live[k]["url"])                                   # noqa: E731
    dc = lambda k: data[k].get("articles")                                          # noqa: E731
    open_both = [k for k in both if not live[k]["closed"] and not data[k]["closed"]]
    counted = [k for k in open_both if lc(k) is not None and dc(k) is not None]
    diff = [k for k in counted if lc(k) != dc(k)]
    rel = sorted(((abs(lc(k) - dc(k)) / max(lc(k), dc(k), 1), k) for k in diff), reverse=True)
    cross = [k for k in counted if (lc(k) >= threshold) != (dc(k) >= threshold)]
    name = lambda k: f"{k[0]}:{k[1]}"                                                # noqa: E731
    return {
        "editions_in_the_live_list": len(live), "editions_in_the_data_file_lists": len(data), "in_both": len(both),
        "only_in_the_live_list": [name(k) for k in sorted(set(live) - set(data))],
        "only_in_the_data_file_lists": [name(k) for k in sorted(set(data) - set(live))],
        "closed_in_one_list_only": [name(k) for k in both if live[k]["closed"] != data[k]["closed"]],
        "open_in_both": len(open_both), "open_in_both_with_two_counts": len(counted),
        "live_count_missing": [name(k) for k in open_both if lc(k) is None],
        "data_file_count_missing": [name(k) for k in open_both if dc(k) is None],
        "counts_equal": len(counted) - len(diff), "counts_different": len(diff),
        "largest_relative_differences": [{"edition": name(k), "live": lc(k), "data_file": dc(k), "relative": round(r, 4)} for r, k in rel[:20]],
        "median_relative_difference_of_the_different": (sorted(r for r, _ in rel)[len(rel) // 2] if rel else 0.0),
        f"on_different_sides_of_{threshold}_articles": [{"edition": name(k), "live": lc(k), "data_file": dc(k)} for k in cross],
    }


def write_manifest(evidence_path: Path, fetch: Path, out: Path) -> None:
    """SHA-256 of every input table and of the result (the first run stopped here, after result.json was written: D73 addendum 3)."""
    tables = {f"fetch/{f.name}": f for f in sorted(fetch.iterdir()) if f.is_file()}
    write_json(out / "manifest.json", run_manifest(
        "confirmatory_study1_atlas", inputs={"evidence": evidence_path, "snapshots": evidence_path.with_name("snapshots.json"), **tables},
        outputs={"result": out / "result.json"},
        params={"registered_commit": REGISTERED_COMMIT, "wikimedia_article_threshold": S.WIKI_ARTICLE_THRESHOLD, "sensitivity_thresholds": [1_000, 100_000]},
        notes="Study 1 of the registered plan: analysis of the single download (decision D73)."))


def main(evidence_path: Path, fetch: Path, out: Path, manifest: bool = True) -> dict:
    fields, langs = A.load_taxonomy()
    catalog = load_catalog()
    primary = A.run(evidence_path)                                   # the registered analysis, as written
    if not primary["evidence"]["fetched_sources_included"]:
        raise SystemExit("no downloaded evidence: the registered analysis is not run on the catalogue alone")
    fetched = json.loads(evidence_path.read_text())
    base = A.catalog_evidence(catalog, fields) + A.manual_evidence()
    wiki_sources = set(S.WIKI_PROJECTS.values())
    non_wiki = [r for r in fetched if r["source"] not in wiki_sources]
    before = json.loads((fetch / "wiki_records_before_threshold.json").read_text())
    counts = json.loads((fetch / "wiki_article_counts.json").read_text())
    rebuilt = S.apply_wiki_threshold(before["records"], counts, S.WIKI_ARTICLE_THRESHOLD) + non_wiki
    res = {
        "study": "Study 1, Free Education Atlas (registered plan, section 4; decision D73)",
        "analysis_files": frozen_check(),
        "evidence": {**primary["evidence"], "by_source": {s: sum(1 for r in base + fetched if r["source"] == s) for s in sorted({r["source"] for r in base + fetched})},
                     "evidence_rebuilt_from_the_stored_tables_is_the_registered_evidence": canonical_json(rebuilt) == canonical_json(fetched)},
        "H2_label": ("exploratory (plan section 4.7: data/catalog/manual_evidence.csv holds no language-level evidence for StoryWeaver, "
                     "African Storybook and Bloom Library)" if not A.manual_evidence() else "descriptive (manual evidence present)"),
        "primary": primary,
        "sensitivity": {
            "including_non_commercial": short(analyse_with_nc(base + fetched, fields, langs, catalog)),
            "wikimedia_from_1000_articles": short(A.analyse(base + S.apply_wiki_threshold(before["records"], counts, 1_000) + non_wiki, fields, langs, catalog)),
            "wikimedia_from_100000_articles": short(A.analyse(base + S.apply_wiki_threshold(before["records"], counts, 100_000) + non_wiki, fields, langs, catalog)),
            "excluding_gutenberg": short(A.analyse([r for r in base + fetched if r["source"] != "gutenberg"], fields, langs, catalog)),
        },
    }
    for name in ("fetch_report.json", "robots.json", "environment.json", "source_tallies.json", "datafiles_summary.json", "datafiles_skipped.json"):
        if (fetch / name).exists():
            res.setdefault("download", {})[name[:-5]] = json.loads((fetch / name).read_text())
    snaps = evidence_path.with_name("snapshots.json")
    if snaps.exists():
        res.setdefault("download", {})["snapshots"] = json.loads(snaps.read_text())
    if (fetch / "datafiles_records_before_threshold.json").exists():
        dfr = json.loads((fetch / "datafiles_records_before_threshold.json").read_text())
        dfc = json.loads((fetch / "datafiles_article_counts.json").read_text())
        res["cross_check_data_files"] = {
            "note": "added by decision D73, not part of the registered plan: the Wikimedia part from Wikimedia's official data files",
            "unmapped_language_codes": dfr["unmapped_codes"],
            **{f"wikimedia_from_{t}_articles": short(A.analyse(base + S.apply_wiki_threshold(dfr["records"], dfc, t) + non_wiki, fields, langs, catalog))
               for t in (S.WIKI_ARTICLE_THRESHOLD, 1_000, 100_000)},
            "comparison": compare(json.loads((fetch / "wiki_sites.json").read_text()), counts,
                                  json.loads((fetch / "datafiles_sites.json").read_text()), S.WIKI_ARTICLE_THRESHOLD),
        }
    else:
        res["cross_check_data_files"] = {"note": "not available: the data files were not read (see download.datafiles_skipped or the log)"}
    out.mkdir(parents=True, exist_ok=True)
    write_json(out / "result.json", res)
    if manifest:
        write_manifest(evidence_path, fetch, out)
    p = primary["primary"]
    print(json.dumps({"primary": {k: (v if not isinstance(v, dict) else {x: v[x] for x in ("k", "n", "p", "ci95") if x in v}) for k, v in p.items()},
                      "H1": primary["tests"]["H1"], "H2": primary["tests"]["H2"], "H2_label": res["H2_label"]}, indent=1, default=str))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--evidence", type=Path, default=ROOT / "data" / "catalog" / "evidence.json")
    ap.add_argument("--fetch", type=Path, default=ROOT / "runs" / "confirmatory" / "study1" / "fetch")
    ap.add_argument("--out", type=Path, default=ROOT / "runs" / "confirmatory" / "study1")
    ap.add_argument("--no-manifest", action="store_true", help="for a trial on made-up evidence outside the repository")
    ap.add_argument("--manifest-only", action="store_true", help="write the manifest of a stored result; no analysis")
    a = ap.parse_args()
    if a.manifest_only:
        write_manifest(a.evidence, a.fetch, a.out)
        sys.exit(0)
    main(a.evidence, a.fetch, a.out, manifest=not a.no_manifest)
