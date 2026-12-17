# Vidya Open: download + parse public sources into Atlas evidence records
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Each fetcher downloads a raw snapshot once (cached + SHA-256 hashed), then a pure parser
turns it into evidence records: {source, language (ISO 639-3), field (ISCED-F detailed or 'all'),
levels [ISCED], kind ('reference'|'structured'), count}.

Parsers are pure functions so they are unit-tested on fixtures without internet.
"""
from __future__ import annotations

import csv
import io
import json
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from ..provenance import ROOT, sha256_bytes, write_json

CACHE = ROOT / "data" / "_cache"
SNAPSHOTS = ROOT / "data" / "catalog" / "snapshots.json"
UA = "VidyaOpen/0.1 (open-science research; https://orcid.org/0009-0008-5261-043X)"

URLS = {
    "wikimedia_sitematrix": "https://meta.wikimedia.org/w/api.php?action=sitematrix&format=json&smtype=language",
    "kiwix_opds": "https://library.kiwix.org/catalog/v2/entries?count=-1",
    "gutenberg_catalog": "https://www.gutenberg.org/cache/epub/feeds/pg_catalog.csv",
}

# Wikipedia threshold for 'reference coverage' (preregistered; sensitivity at 1k and 100k).
WIKI_ARTICLE_THRESHOLD = 10_000


# ----------------------------------------------------------------------------- download
def download(key: str, url: str | None = None, refresh: bool = False) -> bytes:
    url = url or URLS[key]
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / f"{key}.raw"
    if path.exists() and not refresh:
        data = path.read_bytes()
    else:
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=120) as r:
            data = r.read()
        path.write_bytes(data)
    snaps = json.loads(SNAPSHOTS.read_text()) if SNAPSHOTS.exists() else {}
    snaps[key] = {"url": url, "sha256": sha256_bytes(data), "bytes": len(data),
                  "retrieved_utc": snaps.get(key, {}).get("retrieved_utc") if path.exists() and not refresh and key in snaps
                  else time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    write_json(SNAPSHOTS, snaps)
    return data


# ----------------------------------------------------------------------------- language codes
def _lang_index():
    import pycountry
    a2 = {l.alpha_2: l.alpha_3 for l in pycountry.languages if hasattr(l, "alpha_2")}
    a3 = {l.alpha_3 for l in pycountry.languages}
    # ISO 639-2/B codes some catalogues use
    b = {"fre": "fra", "ger": "deu", "chi": "zho", "per": "fas", "dut": "nld", "gre": "ell", "arm": "hye",
         "baq": "eus", "bur": "mya", "cze": "ces", "geo": "kat", "ice": "isl", "mac": "mkd", "mao": "mri",
         "may": "msa", "rum": "ron", "slo": "slk", "tib": "bod", "wel": "cym", "alb": "sqi"}
    return a2, a3, b


# Wikimedia uses some non-ISO codes; map the common ones, otherwise drop (reported as unmapped).
WIKI_CODE_MAP = {"simple": "eng", "be-tarask": "bel", "zh-yue": "yue", "zh-classical": "lzh", "zh-min-nan": "nan",
                 "als": "gsw", "bat-smg": "sgs", "fiu-vro": "vro", "roa-rup": "rup", "nds-nl": "nds",
                 "map-bms": "jav", "roa-tara": "nap", "cbk-zam": "cbk", "eml": "egl", "nrm": "nrf", "no": "nob",
                 "sh": "hbs", "mo": "ron", "tl": "tgl"}


def to_iso639_3(code: str) -> str | None:
    a2, a3, b = _lang_index()
    code = (code or "").strip().lower()
    if not code:
        return None
    if code in WIKI_CODE_MAP:
        return WIKI_CODE_MAP[code]
    base = code.split("-")[0].split("_")[0]
    if len(base) == 2 and base in a2:
        return a2[base]
    if len(base) == 3:
        if base in a3:
            return base
        if base in b:
            return b[base]
    return None


# ----------------------------------------------------------------------------- parsers
WIKI_PROJECTS = {"wiki": "wikipedia", "wikibooks": "wikibooks", "wikiversity": "wikiversity", "wiktionary": "wiktionary"}
WIKI_LEVELS = {"wikipedia": [3, 4, 5, 6], "wikibooks": [2, 3, 4, 5, 6], "wikiversity": [3, 4, 5, 6, 7], "wiktionary": [1, 2, 3]}
WIKI_KIND = {"wikipedia": "reference", "wikibooks": "structured", "wikiversity": "structured", "wiktionary": "reference"}


def parse_sitematrix(raw: bytes) -> tuple[list[dict], list[str]]:
    """Open (non-closed) Wikimedia projects per language. Article-count threshold is applied later
    by `apply_wiki_threshold` when statistics are available."""
    data = json.loads(raw)["sitematrix"]
    recs, unmapped = [], []
    for k, v in data.items():
        if k in ("count", "specials"):
            continue
        iso = to_iso639_3(v.get("code", ""))
        for site in v.get("site", []):
            proj = WIKI_PROJECTS.get(site.get("code"))
            if not proj or "closed" in site:
                continue
            if iso is None:
                unmapped.append(v.get("code"))
                continue
            recs.append({"source": proj, "language": iso, "field": "all" if proj != "wiktionary" else "0231",
                         "levels": WIKI_LEVELS[proj], "kind": WIKI_KIND[proj], "count": None,
                         "url": site.get("url")})
    return recs, sorted(set(unmapped))


def apply_wiki_threshold(recs: list[dict], article_counts: dict[str, int], threshold: int = WIKI_ARTICLE_THRESHOLD) -> list[dict]:
    """Keep a wiki only if its article count (by URL) meets the preregistered threshold.
    If counts are missing for a URL, the record is dropped (conservative)."""
    out = []
    for r in recs:
        n = article_counts.get(r.get("url"))
        if n is not None and n >= threshold:
            out.append({**r, "count": n})
    return out


ATOM = "{http://www.w3.org/2005/Atom}"


def parse_kiwix_opds(raw: bytes) -> list[dict]:
    root = ET.fromstring(raw)
    recs = []
    for e in root.iter(f"{ATOM}entry"):
        langs = (e.findtext(f"{ATOM}language") or "").split(",")
        cat = (e.findtext(f"{ATOM}category") or "").lower()
        name = e.findtext(f"{ATOM}name") or e.findtext(f"{ATOM}title") or ""
        field, levels, kind = _kiwix_category(cat, name.lower())
        for lg in langs:
            iso = to_iso639_3(lg)
            if iso:
                recs.append({"source": "kiwix_library", "language": iso, "field": field, "levels": levels,
                             "kind": kind, "count": 1, "url": name})
    return recs


def _kiwix_category(cat: str, name: str):
    # Deterministic mapping from Kiwix categories to ISCED-F; reference vs structured learning.
    if "ted" in cat or "ted" in name:
        return "all", [3, 4, 5, 6], "reference"
    if any(w in cat + name for w in ("wikibooks", "wikiversity", "phet", "khan", "openstax", "libretexts")):
        return "all", [1, 2, 3, 5, 6], "structured"
    if "gutenberg" in cat + name:
        return "0232", [3, 4, 5, 6], "reference"
    if "wiktionary" in cat + name:
        return "0231", [1, 2, 3], "reference"
    if "stack_exchange" in cat or "stackexchange" in name:
        return "all", [5, 6, 7], "reference"
    return "all", [3, 4, 5, 6], "reference"


# Library of Congress Classification (class letters) -> ISCED-F detailed field. Longest prefix wins.
LOCC_TO_ISCED = {
    "B": "0223", "BF": "0313", "BL": "0221", "BM": "0221", "BP": "0221", "BQ": "0221", "BR": "0221", "BS": "0221",
    "BT": "0221", "BV": "0221", "BX": "0221", "C": "0222", "D": "0222", "E": "0222", "F": "0222",
    "G": "0532", "GE": "0521", "GN": "0314", "GV": "1014", "H": "0314", "HA": "0542", "HB": "0311", "HC": "0311",
    "HD": "0311", "HE": "1041", "HF": "0413", "HG": "0412", "HJ": "0411", "J": "0312", "K": "0421", "L": "0111",
    "M": "0215", "N": "0213", "NA": "0731", "P": "0232", "QA": "0541", "QB": "0533", "QC": "0533", "QD": "0531",
    "QE": "0532", "QH": "0511", "QK": "0511", "QL": "0511", "QM": "0912", "QP": "0511", "QR": "0511",
    "R": "0912", "RK": "0911", "RS": "0916", "RT": "0913", "S": "0811", "SB": "0812", "SD": "0821", "SF": "0811",
    "SH": "0831", "SK": "0522", "T": "0714", "TA": "0732", "TC": "0732", "TD": "0712", "TE": "0732", "TF": "1041",
    "TG": "0732", "TH": "0732", "TJ": "0715", "TK": "0713", "TL": "0716", "TN": "0724", "TP": "0711", "TR": "0211",
    "TS": "0722", "TT": "0214", "TX": "1013", "U": "1031", "V": "1031", "Z": "0322",
}


def locc_to_isced(locc: str) -> str | None:
    locc = locc.strip().upper()
    if not locc or locc[0] == "A":
        return None
    letters = "".join(ch for ch in locc if ch.isalpha())[:2]
    return LOCC_TO_ISCED.get(letters) or LOCC_TO_ISCED.get(letters[:1])


def parse_gutenberg_catalog(raw: bytes) -> list[dict]:
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8", errors="replace")))
    counts: dict[tuple, int] = {}
    for row in reader:
        if row.get("Type", "Text") != "Text":
            continue
        childrens = "child" in (row.get("Bookshelves", "") or "").lower()
        levels = (1,) if childrens else (3, 4, 5, 6)
        langs = [to_iso639_3(x) for x in (row.get("Language") or "").split(";")]
        fields = {locc_to_isced(x) for x in (row.get("LoCC") or "").split(";")} - {None}
        for lg in filter(None, langs):
            for f in fields:
                counts[(lg, f, levels)] = counts.get((lg, f, levels), 0) + 1
    return [{"source": "gutenberg", "language": lg, "field": f, "levels": list(lv), "kind": "reference", "count": n}
            for (lg, f, lv), n in sorted(counts.items())]


# ----------------------------------------------------------------------------- orchestration
def fetch_all(refresh: bool = False, wiki_stats: bool = True) -> dict:
    """Download every source, parse, and write data/catalog/evidence.json (needs internet once)."""
    evidence, report = [], {}
    raw = download("wikimedia_sitematrix", refresh=refresh)
    wiki, unmapped = parse_sitematrix(raw)
    counts = {}
    if wiki_stats:
        for url in sorted({r["url"] for r in wiki}):
            try:
                q = f"{url}/w/api.php?action=query&meta=siteinfo&siprop=statistics&format=json"
                req = urllib.request.Request(q, headers={"User-Agent": UA})
                with urllib.request.urlopen(req, timeout=60) as r:
                    counts[url] = json.loads(r.read())["query"]["statistics"]["articles"]
                time.sleep(0.2)  # be polite to Wikimedia
            except Exception as ex:  # recorded, never silently ignored
                report.setdefault("wiki_stat_errors", []).append(f"{url}: {ex}")
        write_json(CACHE / "wiki_article_counts.json", counts)
    evidence += apply_wiki_threshold(wiki, counts)
    report["wikimedia"] = {"projects": len(wiki), "kept_after_threshold": len(evidence), "unmapped_codes": unmapped}
    for key, parser in (("kiwix_opds", parse_kiwix_opds), ("gutenberg_catalog", parse_gutenberg_catalog)):
        try:
            recs = parser(download(key, refresh=refresh))
            evidence += recs
            report[key] = {"records": len(recs)}
        except Exception as ex:
            report[key] = {"error": str(ex)}
    write_json(ROOT / "data" / "catalog" / "evidence.json", evidence)
    return report


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Fetch public sources (needs internet once).")
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--no-wiki-stats", action="store_true")
    a = ap.parse_args()
    print(json.dumps(fetch_all(a.refresh, not a.no_wiki_stats), indent=1))
