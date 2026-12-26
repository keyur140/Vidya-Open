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


# ----------------------------------------------------------------------------- the full reading (D75 addenda 2 and 3)
import re  # noqa: E402

OPEN_LICENCES = re.compile(r"cc[ -]?by(?![ -]?nc)|cc[ -]?0|public[ -]?domain|gfdl|gnu[ -]?fdl|gnu free", re.I)
NC = re.compile(r"\bnc\b|non[ -]?commercial", re.I)


def _latest(stage: str) -> Path | None:
    c = sorted(OUT.glob(f"{stage}_*"))
    return c[-1] if c else None


# PhET's own categories (readers stage): subject categories and level categories; device and format categories say nothing
PHET_SUBJECT = {"physics": ["0533"], "motion": ["0533"], "sound-and-waves": ["0533"], "work-energy-and-power": ["0533"],
                "heat-and-thermodynamics": ["0533"], "quantum-phenomena": ["0533"], "light-and-radiation": ["0533"],
                "electricity-magnets-and-circuits": ["0533"], "quantum": ["0533"], "biology": ["0511"], "chemistry": ["0531"],
                "earth-and-space": ["0532"], "math-and-statistics": ["0541", "0542"], "mathconcepts": ["0541"], "mathapplications": ["0541"]}
PHET_LEVEL = {"elementary-school": [1], "middle-school": [2], "high-school": [3], "university": [5, 6]}
# language names of the storybook sites that the code tables do not know (written before the count, D75 addendum 4);
# a macrolanguage keeps its macrolanguage code, as the registered code table gives it (for example "ar" is ara)
NAME_ALIAS = {"bahasa indonesia": "ind", "bangla": "ben", "afaan oromo": "orm", "odia": "ory", "oriya": "ory", "kiswahili": "swa",
              "isizulu": "zul", "isixhosa": "xho", "sesotho": "sot", "setswana": "tsn", "sepedi": "nso", "tshivenda": "ven",
              "xitsonga": "tso", "siswati": "ssw", "isindebele": "nbl", "chichewa": "nya", "chinyanja": "nya", "luganda": "lug",
              "kinyarwanda": "kin", "kirundi": "run", "dari": "prs", "farsi": "fas", "filipino": "fil", "myanmar": "mya",
              "burmese": "mya", "nepali": "nep", "punjabi": "pan", "konkani": "kok", "chinese (simplified)": "zho",
              "chinese (traditional)": "zho", "chinese": "zho", "malay": "msa", "persian": "fas", "swahili": "swa", "arabic": "ara",
              "kurdish": "kur", "pashto": "pus", "uzbek": "uzb", "oromo": "orm", "quechua": "que", "azerbaijani": "aze"}
LOCALE_ALIAS = {"in": "ind", "iw": "heb", "ji": "yid"}


def lang_code(x: str) -> str | None:
    import pycountry
    if not x:
        return None
    k = x.strip().lower()
    if k in LOCALE_ALIAS:
        return LOCALE_ALIAS[k]
    if k in NAME_ALIAS:
        return NAME_ALIAS[k]
    if k.split("(")[0].strip() in NAME_ALIAS:
        return NAME_ALIAS[k.split("(")[0].strip()]
    c = S.to_iso639_3(x.replace("_", "-")) if len(k) <= 8 else None
    if c:
        return c
    try:
        return pycountry.languages.lookup(x.split("(")[0].strip()).alpha_3
    except LookupError:
        return None


def source_records(unmatched: dict) -> tuple[list[dict], dict]:
    """Evidence records of the D75 sources; `unmatched` collects names that got no field or no language."""
    recs, read = [], {}
    def miss(kind, src, name):
        unmatched.setdefault(src, {}).setdefault(kind, set()).add(name)
    # Wikibooks and Wikiversity: books by category
    w = _latest("wikimedia")
    read["wikibooks_wikiversity"] = bool(w)
    if w:
        books = json.loads((w / "wikimedia_books.json").read_text())
        for db, e in books.items():
            if not e.get("read"):
                continue
            levels = [1, 2, 3, 4, 5, 6] if e["project"] == "wikibooks" else [3, 4, 5, 6, 7]
            per_field = {}
            for cat, c in e["categories"].items():
                fs = M.subject_fields(c.get("english") or cat)
                if not fs:
                    miss("field", e["project"], c.get("english") or cat)
                for f in fs:
                    per_field[f] = per_field.get(f, 0) + c["books"]
            for f, n in per_field.items():
                recs.append({"source": e["project"], "language": e["iso639_3"], "field": None, "fields": [f], "levels": levels,
                             "kind": "structured", "books": n, "d75": "wikimedia"})
    # PhET
    r = _latest("readers")
    rd = json.loads((r / "readers.json").read_text()) if r else {}
    if rd.get("phet_simulations"):
        read["phet"] = True
        cats = rd.get("phet_categories", {})
        for sim in rd["phet_simulations"]:
            names = [str(cats.get(str(sid), "")) for sid in (sim.get("subjects") or [])]
            fs = sorted({f for n in names for f in PHET_SUBJECT.get(n, [])})
            lv = sorted({L for n in names for L in PHET_LEVEL.get(n, [])}) or [1, 2, 3, 5, 6]
            if not fs:
                miss("field", "phet", sim["name"])
            for loc in sim["locales"]:
                lg = lang_code(loc)
                if not lg:
                    miss("language", "phet", loc)
                elif fs:
                    recs.append({"source": "phet", "language": lg, "field": None, "fields": fs, "levels": lv,
                                 "kind": "structured", "d75": "phet"})
    else:
        read["phet"] = False
    # OpenStax
    st = _latest("sites")
    sd = json.loads((st / "sites.json").read_text()) if st else {}
    read["openstax"] = bool(sd.get("openstax"))
    for b in sd.get("openstax", []):
        if b.get("state") != "live":
            continue
        fs = sorted({f for x in b["subjects"] for f in M.subject_fields(str(x))})
        lg = lang_code(b.get("locale") or "en")
        if not fs:
            miss("field", "openstax", b["title"])
        if fs and lg:
            recs.append({"source": "openstax", "language": lg, "field": None, "fields": fs, "levels": [3, 5, 6], "kind": "structured", "d75": "openstax"})
    # Open Textbook Library
    # the list is read in parts (D75 addendum 8): the books of every stored part are joined, each book once
    parts = sorted(OUT.glob("otl_*"))
    otl_books = {}
    for o in parts:
        for b in json.loads((o / "otl_books.json").read_text()):
            otl_books.setdefault(b.get("id"), b)
    read["open_textbook_library"] = bool(parts)
    if parts:
        for b in otl_books.values():
            lic = str(b.get("license") or "")
            fs = sorted({f for x in b["subjects"] for f in M.subject_fields(str(x))})
            lg = lang_code(b.get("language") or "")
            if not fs:
                miss("field", "open_textbook_library", "; ".join(map(str, b["subjects"])))
            if not lg:
                miss("language", "open_textbook_library", str(b.get("language")))
            if fs and lg:
                recs.append({"source": "open_textbook_library", "language": lg, "field": None, "fields": fs, "levels": [5, 6, 7],
                             "kind": "structured", "nc": bool(NC.search(lic)) or not OPEN_LICENCES.search(lic), "d75": "otl"})
    r2 = _latest("readers2")
    rd2 = json.loads((r2 / "readers2.json").read_text()) if r2 else {}
    LIB_LANG = {"espanol": "spa", "ukrayinska": "ukr"}
    # the fields of each LibreTexts library, for books whose subject is empty or unknown (D75 addendum 7)
    LIBRETEXTS_LIBRARY = {"bio": ["0511"], "biz": ["0411", "0412", "0413", "0414"], "chem": ["0531"], "eng": ["0713", "0714", "0715", "0732"],
                          "geo": ["0532"], "human": ["0213", "0215", "0222", "0223", "0231", "0232"], "math": ["0541"], "med": ["0912", "0913"],
                          "phys": ["0533"], "socialsci": ["0311", "0312", "0313", "0314"], "stats": ["0542"], "workforce": ["0417", "0715", "0732"]}
    read["libretexts"] = bool(rd2.get("libretexts"))
    for b in rd2.get("libretexts", []):
        lic = str(b.get("license") or "")
        fs = M.subject_fields(str(b.get("subject") or "")) or LIBRETEXTS_LIBRARY.get(str(b.get("library")), [])
        if not fs:
            miss("field", "libretexts", f"{b.get('library')}: {b.get('subject')}")
            continue
        recs.append({"source": "libretexts", "language": LIB_LANG.get(str(b.get("library")), "eng"), "field": None, "fields": fs,
                     "levels": [5, 6, 7], "kind": "structured", "nc": bool(NC.search(lic)) or not OPEN_LICENCES.search(lic.replace("cc", "cc ")), "d75": "libretexts"})
    # storybook sites: literacy, language acquisition and literature at levels 0 and 1
    story = {}
    if rd.get("storyweaver", {}).get("languages"):
        story["storyweaver"] = rd["storyweaver"]["languages"]
    # StoryWeaver ignores the language filter (every name answered 10,000 books, D75 addendum 7): only the languages of the
    # 2,000 books that its search gives are known to have books
    if rd.get("storyweaver", {}).get("languages"):
        story["storyweaver"] = {k: v for k, v in rd["storyweaver"]["languages"].items() if v}
    names = rd2.get("african_storybook_language_names", {})
    if rd.get("african_storybook", {}).get("lang_values") and names:
        asb = {}
        for v, n in rd["african_storybook"]["lang_values"].items():
            for i in [x.strip() for x in v.split(",") if x.strip()]:
                for nm in names.get(i, [])[:1]:
                    asb[nm] = asb.get(nm, 0) + n
        story["african_storybook"] = asb
    g = rd.get("global_digital_library", {}).get("data")
    if isinstance(g, list):
        story["global_digital_library"] = {}
        for x in g:
            if isinstance(x, dict) and x.get("count"):
                key = x.get("slug") if lang_code(x.get("slug") or "") else x.get("name")
                story["global_digital_library"][key] = x["count"]
    for src in ("storyweaver", "african_storybook", "bloom_library", "global_digital_library"):
        read[src] = src in story
        for name, n in story.get(src, {}).items():
            if not n:
                continue
            lg = lang_code(name)
            if not lg:
                miss("language", src, name)
                continue
            recs.append({"source": src, "language": lg, "field": None, "fields": ["0021", "0231", "0232"], "levels": [0, 1],
                         "kind": "structured", "books": n, "d75": "storybooks"})
    return recs, read


def full() -> dict:
    fields, langs = A.load_taxonomy()
    catalog = load_catalog()
    ev, tally = evidence_names("none")
    unmatched = {}
    recs, read = source_records(unmatched)
    # the D75 sources replace what step 1 knew of them
    replaced = set()
    if read.get("wikibooks_wikiversity"):
        replaced |= {"wikibooks", "wikiversity"}
    if read.get("phet"):
        replaced |= {"phet"}
    def keep(r):
        if r["source"] in replaced:
            return False
        if r["source"] == "kiwix_library" and M.parse(r["url"])[0] in replaced:
            return False
        if r["source"] == "openstax" and read.get("openstax"):
            return False
        if r["source"] == "open_textbook_library" and read.get("open_textbook_library"):
            return False
        if r["source"] == "libretexts" and read.get("libretexts"):
            return False
        if r["source"] == "kiwix_library" and M.parse(r["url"])[0] == "libretexts.org" and read.get("libretexts"):
            return False
        return True
    base = [r for r in ev if keep(r)]
    # licences: the D75 sources are open (CC BY), except Open Textbook Library books marked non-commercial
    d75 = [{**x, "source": "wikipedia"} for x in recs if not x.get("nc")]
    d75_nc = [{**x, "source": "wikipedia"} for x in recs]
    res = {"reading": "full (D75): step 1 plus the approved sources", "exploratory": True, "sources_read": read,
           "records_by_source": {s: sum(1 for x in recs if x["source"] == s) for s in sorted({x["source"] for x in recs})},
           "unmatched": {s: {k: sorted(v)[:400] for k, v in d.items()} for s, d in unmatched.items()},
           "unmatched_counts": {s: {k: len(v) for k, v in d.items()} for s, d in unmatched.items()}}
    res["full"] = short(analyse(base + d75, fields, langs, catalog))
    five = [x for x in d75 if x.get("d75") != "wikimedia" or x.get("books", 0) >= 5]
    res["sensitivity_wikibooks_wikiversity_at_least_5_books"] = short(analyse(base + five, fields, langs, catalog))
    res["sensitivity_including_non_commercial"] = short(analyse(base + d75_nc, fields, langs, catalog))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("reading", choices=["names", "full"])
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    if a.reading == "full":
        r = full()
        write_json(a.out / "reading_full.json", r)
        print(json.dumps({k: r[k] for k in ("sources_read", "records_by_source", "unmatched_counts")}, indent=1))
        sys.exit(0)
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
