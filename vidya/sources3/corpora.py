# Vidya Open: local, dated snapshots of independent publishers, searchable offline (SQLite FTS5)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Local corpora for the 3-source fact check.

Why local: a snapshot has a date and a SHA-256, needs no request limits, and gives the same answer on every run.
Source text is cached under data/_cache (never bundled or redistributed); packs keep only URL + sentence hash.

Corpora (publisher -> family used for the independence rule):
  simplewiki  Simple English Wikipedia, official Wikimedia dataset snapshot 2023-11-01   -> Wikimedia
  wordnet     Princeton WordNet 3.0 definitions                                           -> Princeton University
  foldoc      Free On-line Dictionary of Computing (Denis Howe, GFDL)                     -> FOLDOC
  mdn         MDN Web Docs glossary (Mozilla, CC BY-SA), fetched from the public GitHub   -> Mozilla
  who_un      WHO fact sheets and the UN's Universal Declaration page (seed pages)        -> United Nations system
  uk_public   NHS pages and the national curriculum for England on GOV.UK (OGL)           -> UK public sector
  usgov_seed  NOAA ocean facts and USGS FAQs (seed pages)                                 -> US Government
  tate        Tate art terms (seed pages)                                                 -> Tate
"""
from __future__ import annotations

import io
import json
import re
import sqlite3
import zipfile
from pathlib import Path

from ..provenance import ROOT, sha256_file

DIR = ROOT / "data" / "_cache" / "corpora"
UA_NOTE = "honest User-Agent; robots.txt respected; sites that refuse automated access (HTTP 403) are not used"

SEEDS = {
    "who_un": [
        "https://www.who.int/news-room/fact-sheets/detail/antimicrobial-resistance",
        "https://www.who.int/news-room/fact-sheets/detail/oral-health",
        "https://www.who.int/news-room/fact-sheets/detail/healthy-diet",
        "https://www.who.int/news-room/fact-sheets/detail/immunization-coverage",
        "https://www.who.int/news-room/fact-sheets/detail/burns",
        "https://www.who.int/news-room/fact-sheets/detail/cardiovascular-diseases-(cvds)",
        "https://www.who.int/news-room/fact-sheets/detail/drinking-water",
        "https://www.who.int/news-room/fact-sheets/detail/sanitation",
        "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
        "https://www.who.int/news-room/fact-sheets/detail/malnutrition",
        "https://www.who.int/news-room/fact-sheets/detail/climate-change-and-health",
        "https://www.who.int/news-room/fact-sheets/detail/mental-health-strengthening-our-response",
        "https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-what-is-vaccination",
        "https://www.un.org/en/about-us/universal-declaration-of-human-rights",
        "https://www.un.org/en/about-us/un-charter/chapter-1",
        "https://www.un.org/en/global-issues/human-rights",
        "https://www.un.org/en/global-issues/climate-change",
    ],
    "uk_public": [
        "https://www.nhs.uk/conditions/antibiotics/",
        "https://www.nhs.uk/vaccinations/why-vaccination-is-important-and-the-safest-way-to-protect-yourself/",
        "https://www.nhs.uk/conditions/burns-and-scalds/treatment/",
        "https://www.nhs.uk/conditions/cuts-and-grazes/",
        "https://www.nhs.uk/live-well/healthy-teeth-and-gums/how-to-keep-your-teeth-clean/",
        "https://www.nhs.uk/live-well/best-way-to-wash-your-hands/",
        "https://www.nhs.uk/live-well/eat-well/food-guidelines-and-food-labels/the-eatwell-guide/",
        "https://www.nhs.uk/live-well/eat-well/food-types/starchy-foods-and-carbohydrates/",
        "https://www.nhs.uk/conditions/vitamins-and-minerals/vitamin-c/",
        "https://www.nhs.uk/conditions/fluoride/",
    ],
    "usgov_seed": [
        "https://oceanservice.noaa.gov/facts/biggestocean.html",
        "https://oceanservice.noaa.gov/facts/howmanyoceans.html",
        "https://oceanservice.noaa.gov/facts/climate_weather.html",
        "https://oceanservice.noaa.gov/facts/watercycle.html",
        "https://oceanservice.noaa.gov/facts/tectonics.html",
        "https://www.usgs.gov/faqs/what-difference-between-magma-and-lava",
        "https://www.usgs.gov/faqs/what-a-tectonic-plate",
        "https://www.usgs.gov/faqs/what-difference-between-weather-and-climate-change",
        "https://www.usgs.gov/faqs/what-a-greenhouse-gas",
    ],
    "tate": [
        "https://www.tate.org.uk/art/art-terms/p/perspective",
        "https://www.tate.org.uk/art/art-terms/c/colour",
        "https://www.tate.org.uk/art/art-terms/c/complementary-colours",
        "https://www.tate.org.uk/art/art-terms/c/composition",
        "https://www.tate.org.uk/art/art-terms/v/vanishing-point",
        "https://www.tate.org.uk/art/art-terms/p/portrait",
        "https://www.tate.org.uk/art/art-terms/l/landscape",
        "https://www.tate.org.uk/art/art-terms/s/sculpture",
        "https://www.tate.org.uk/art/art-terms/a/abstract-art",
    ],
}
GOVUK_DOCS = [f"national-curriculum-in-england-{s}-programmes-of-study/national-curriculum-in-england-{s}-programmes-of-study" for s in
              ("english", "mathematics", "science", "history", "geography", "computing", "art-and-design", "music", "citizenship",
               "design-and-technology", "languages", "physical-education")]
MDN_TERMS = ("algorithm bug bit byte binary variable loop function array string boolean compile compiler cpu hardware software "
             "input output operating_system internet browser server html css javascript python url http https protocol encryption "
             "password phishing database cache cookie api class object method parameter argument recursion syntax debug "
             "computer_programming program statement expression operator conditional keyword identifier null pixel ram").split()

FAMILY = {"simplewiki": "Wikimedia", "wordnet": "Princeton University", "foldoc": "FOLDOC", "mdn": "Mozilla", "who_un": "United Nations system",
          "uk_public": "UK public sector", "usgov_seed": "US Government", "tate": "Tate"}
PUBLISHER = {"simplewiki": "Wikimedia Foundation (Simple English Wikipedia, 2023-11-01 snapshot)", "wordnet": "Princeton University (WordNet 3.0)",
             "foldoc": "FOLDOC (Free On-line Dictionary of Computing)", "mdn": "Mozilla (MDN Web Docs glossary)",
             "who_un": "United Nations system (WHO, UN)", "uk_public": "UK public sector (NHS, GOV.UK national curriculum)",
             "usgov_seed": "US Government (NOAA, USGS)", "tate": "Tate (art terms)"}


class LocalCorpus:
    """One publisher's snapshot in an SQLite FTS5 table (BM25 ranking, Porter stemming)."""

    def __init__(self, name: str):
        self.name, self.path = name, DIR / f"{name}.sqlite"
        self.db = sqlite3.connect(self.path) if self.path.exists() else None

    @property
    def ready(self) -> bool:
        return self.db is not None

    def count(self) -> int:
        return self.db.execute("select count(*) from docs").fetchone()[0] if self.db else 0

    def search(self, query: str, n: int = 6):
        if not self.db:
            return []
        terms = [t for t in re.findall(r"[A-Za-z0-9]+", query) if len(t) > 1][:8]
        if not terms:
            return []
        q = " OR ".join(f'"{t}"' for t in terms)
        try:
            return self.db.execute("select url, text from docs where docs match ? order by bm25(docs, 0.0, 4.0, 1.0) limit ?", (q, n)).fetchall()
        except sqlite3.OperationalError:
            return []

    def lookup(self, title: str, n: int = 2):
        """Documents whose title is exactly this term (for dictionaries and encyclopedias)."""
        if not self.db:
            return []
        return self.db.execute("select url, text from docs where title = ? collate nocase limit ?", (title, n)).fetchall()


def _write(name: str, rows) -> int:
    DIR.mkdir(parents=True, exist_ok=True)
    p = DIR / f"{name}.sqlite"
    if p.exists():
        p.unlink()
    db = sqlite3.connect(p)
    db.execute("create virtual table docs using fts5(url unindexed, title, text, tokenize='porter unicode61')")
    n = 0
    batch = []
    for url, title, text in rows:
        if text and len(text) > 20:
            batch.append((url, title, text))
            n += 1
            if len(batch) >= 5000:
                db.executemany("insert into docs values (?,?,?)", batch)
                batch = []
    db.executemany("insert into docs values (?,?,?)", batch)
    db.commit()
    db.close()
    return n


def build_simplewiki() -> int:
    import pyarrow.parquet as pq
    f = DIR / "simplewiki-20231101.parquet"

    def rows():
        for b in pq.ParquetFile(f).iter_batches(batch_size=2000, columns=["url", "title", "text"]):
            d = b.to_pydict()
            for u, t, x in zip(d["url"], d["title"], d["text"]):
                yield u, t, x[:20000]
    return _write("simplewiki", rows())


def build_wordnet() -> int:
    z = zipfile.ZipFile(DIR / "wordnet.zip")

    def rows():
        for pos in ("noun", "verb", "adj", "adv"):
            for line in io.TextIOWrapper(z.open(f"wordnet/data.{pos}"), encoding="utf-8"):
                if line.startswith("  ") or " | " not in line:
                    continue
                head, gloss = line.rstrip("\n").split(" | ", 1)
                f = head.split()
                words = [f[4 + 2 * i].replace("_", " ") for i in range(int(f[3], 16))]
                definition = gloss.split('; "')[0].strip()
                for w in words[:4]:
                    # one sentence per headword: "<word>: <definition>." (the dictionary's own pairing of word and definition)
                    yield f"https://wordnet.princeton.edu/ (WordNet 3.0, {pos} {f[0]}: {w})", w, f"{w[:1].upper() + w[1:]}: {definition}."
    return _write("wordnet", rows())


def build_foldoc() -> int:
    text = (DIR / "foldoc.txt").read_text(encoding="utf-8", errors="replace")

    def rows():
        term, body = None, []
        for line in text.split("\n"):
            if line and not line[0].isspace():
                if term and body:
                    yield f"https://foldoc.org/{term.replace(' ', '+')}", term, f"{term}: " + re.sub(r"\s+", " ", " ".join(body)).strip()
                term, body = line.strip(), []
            elif term:
                body.append(re.sub(r"[{}<>]", "", line.strip()))
        if term and body:
            yield f"https://foldoc.org/{term.replace(' ', '+')}", term, f"{term}: " + re.sub(r"\s+", " ", " ".join(body)).strip()
    return _write("foldoc", rows())


def _fetch_pages(urls, strip, get):
    for u in urls:
        try:
            html = get(u).decode("utf-8", errors="replace")
        except Exception as ex:                                # a page that moved or refuses access is skipped and reported
            print(f"    skipped {u}: {ex}", flush=True)
            continue
        m = re.search(r"(?is)<title[^>]*>(.*?)</title>", html)
        yield u, (re.sub(r"\s+", " ", m.group(1)).strip() if m else u), strip(html)


# D33 (2026-11-15): who.int blocks AI crawlers in its robots.txt; under the project rule ("respect sites that block AI crawlers")
# its pages are no longer read. The United Nations pages (un.org) stay.
SEEDS["who_un"] = [u for u in SEEDS["who_un"] if "who.int" not in u]


def build_seeds(name: str) -> int:
    from ..verify3 import _get, _strip_html
    if name == "uk_public":
        def rows():
            yield from _fetch_pages(SEEDS[name], _strip_html, _get)
            for d in GOVUK_DOCS:
                try:
                    j = json.loads(_get("https://www.gov.uk/api/content/government/publications/" + d))
                except Exception as ex:
                    print(f"    skipped gov.uk {d}: {ex}", flush=True)
                    continue
                yield "https://www.gov.uk/government/publications/" + d, j.get("title", d), _strip_html((j.get("details") or {}).get("body", ""))
        return _write(name, rows())
    return _write(name, _fetch_pages(SEEDS[name], _strip_html, _get))


def build_mdn(extra_terms=()) -> int:
    from ..verify3 import _get

    def rows():
        for t in dict.fromkeys(list(MDN_TERMS) + [re.sub(r"[^a-z0-9]+", "_", x.lower()).strip("_") for x in extra_terms]):
            if not t:
                continue
            try:
                md = _get(f"https://raw.githubusercontent.com/mdn/content/main/files/en-us/glossary/{t}/index.md").decode("utf-8", errors="replace")
            except Exception:
                continue                                       # no glossary entry with that name
            body = md.split("---", 2)[-1]
            body = re.sub(r"\{\{[Gg]lossary\(\"([^\"]+)\"(?:,\s*\"([^\"]+)\")?\)\}\}", lambda m: m.group(2) or m.group(1), body)
            body = re.sub(r"\{\{[^}]*\}\}|\[([^\]]+)\]\([^)]*\)", lambda m: m.group(1) or "", body)
            body = re.sub(r"[*_`#>]", "", body)
            yield f"https://developer.mozilla.org/en-US/docs/Glossary/{t}", t.replace("_", " "), re.sub(r"\s+", " ", body).strip()
    return _write("mdn", rows())


def build_all(extra_terms=()) -> dict:
    out = {}
    for name, fn in (("simplewiki", build_simplewiki), ("wordnet", build_wordnet), ("foldoc", build_foldoc), ("mdn", lambda: build_mdn(extra_terms)),
                     ("who_un", lambda: build_seeds("who_un")), ("uk_public", lambda: build_seeds("uk_public")),
                     ("usgov_seed", lambda: build_seeds("usgov_seed")), ("tate", lambda: build_seeds("tate"))):
        try:
            out[name] = {"documents": fn(), "publisher": PUBLISHER[name], "family": FAMILY[name]}
        except Exception as ex:
            out[name] = {"documents": 0, "error": str(ex), "publisher": PUBLISHER[name], "family": FAMILY[name]}
        print(f"  corpus {name}: {out[name]}", flush=True)
    for raw in ("simplewiki-20231101.parquet", "wordnet.zip", "foldoc.txt"):
        if (DIR / raw).exists():
            out.setdefault("snapshots_sha256", {})[raw] = sha256_file(DIR / raw)
    (DIR / "corpora_manifest.json").write_text(json.dumps(out, indent=1))
    return out


# ---------------------------------------------------------------- added 2026-11-12 (decision D21)
FAMILY.update({"wiktionary": "Wikimedia", "mathsisfun": "Math is Fun", "canada": "Government of Canada", "esa": "European Space Agency",
               "icrc": "International Committee of the Red Cross", "eu": "European Union", "fao_ilo": "United Nations system",
               "uk_more": "UK public sector", "us_more": "US Government"})
PUBLISHER.update({"wiktionary": "Wikimedia Foundation (English Wiktionary, via kaikki.org extraction)",
                  "mathsisfun": "Math is Fun (Rod Pierce)", "canada": "Government of Canada (canada.ca)", "esa": "European Space Agency (esa.int)",
                  "icrc": "International Committee of the Red Cross (icrc.org)", "eu": "European Union (europa.eu)",
                  "fao_ilo": "United Nations system (FAO, ILO, World Bank)", "uk_more": "UK public sector (Met Office, Bank of England, National Archives)",
                  "us_more": "US Government (CDC)"})
KAIKKI = "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl"


def build_wiktionary() -> int:
    """Streams the English Wiktionary extraction once (about 3.4 GB) and keeps only each word's glosses."""
    import subprocess
    from ..verify3 import UA
    proc = subprocess.Popen(["curl", "-sSL", "--retry", "5", "-A", UA, KAIKKI], stdout=subprocess.PIPE)

    def rows():
        for line in proc.stdout:
            try:
                e = json.loads(line)
            except Exception:
                continue
            if e.get("lang_code") != "en":
                continue
            w = e.get("word", "")
            for k, sense in enumerate(e.get("senses", [])[:6]):
                for g in sense.get("glosses", [])[:1]:
                    if len(g) > 8:
                        yield (f"https://en.wiktionary.org/wiki/{w.replace(' ', '_')} (sense {k + 1}, {e.get('pos', '')})", w,
                               f"{w[:1].upper() + w[1:]}: {g.rstrip('.')}.")
    n = _write("wiktionary", rows())
    proc.wait()
    return n


def build_mathsisfun(limit=2500, gap=2.0) -> int:
    """Pages listed in the site's own sitemap: the definitions section and the main topic folders. 2 s between requests."""
    import time
    from ..verify3 import _get, _strip_html
    sm = _get("https://www.mathsisfun.com/sitemap.xml").decode("utf-8", "replace")
    urls = re.findall(r"<loc>\s*(https?://www\.mathsisfun\.com/[^<\s]+)\s*</loc>", sm)
    keep = re.compile(r"/(definitions|numbers|algebra|geometry|data|measure|money|calculus|sets|physics|time|fractions?|percentage|"
                      r"whole-numbers|decimals?|prime|multiplication|addition|subtraction|division|place-value|sequences|[a-z-]+)\.?[a-z-]*\.html?$")
    urls = [u for u in dict.fromkeys(urls) if keep.search(u) and "worksheets" not in u and "games" not in u][:limit]
    print(f"    mathsisfun: {len(urls)} pages", flush=True)

    def rows():
        from ..verify3 import CACHE as _VC
        from ..provenance import sha256_bytes as _sh
        for i, u in enumerate(urls):
            cached = (_VC / (_sh(u.encode())[:24] + ".bin")).exists()
            try:
                h = _get(u).decode("utf-8", "replace")
            except Exception:
                continue
            h = re.sub(r"(?is)<(nav|header|footer|aside|script|style)\b.*?</\1>", " ", h)
            m = re.search(r"(?is)<title[^>]*>(.*?)</title>", h)
            yield u, (re.sub(r"\s+", " ", m.group(1)).strip() if m else u), _strip_html(h)
            if i % 200 == 0:
                print(f"    mathsisfun {i}/{len(urls)}", flush=True)
            if not cached:
                time.sleep(gap)                            # wait only after a real request (pages already cached need no wait)
    return _write("mathsisfun", rows())


SEEDS.update({
    "canada": ["https://www.canada.ca/en/health-canada/services/healthy-living/your-health/lifestyles/hand-washing.html",
               "https://www.canada.ca/en/public-health/services/vaccination-children.html",
               "https://www.canada.ca/en/health-canada/services/canada-food-guide.html",
               "https://www.canada.ca/en/environment-climate-change/services/climate-change/causes.html",
               "https://www.canada.ca/en/environment-climate-change/services/water-overview/basics/hydrologic-cycle.html",
               "https://www.canada.ca/en/financial-consumer-agency/services/budget.html",
               "https://www.canada.ca/en/financial-consumer-agency/services/savings-investments/compound-interest.html",
               "https://www.canada.ca/en/financial-consumer-agency/services/credit-reports-score.html",
               "https://www.canada.ca/en/immigration-refugees-citizenship/corporate/publications-manuals/discover-canada/read-online/how-canadians-govern-themselves.html",
               "https://www.canada.ca/en/canadian-heritage/services/rights-canadians.html",
               "https://www.canada.ca/en/health-canada/services/food-nutrition/healthy-eating.html",
               "https://www.canada.ca/en/public-health/services/infectious-diseases.html"],
    "esa": ["https://www.esa.int/Science_Exploration/Space_Science/Jupiter", "https://www.esa.int/Science_Exploration/Space_Science/Mars",
            "https://www.esa.int/Science_Exploration/Space_Science/Our_Solar_System", "https://www.esa.int/Science_Exploration/Space_Science/The_Sun",
            "https://www.esa.int/Science_Exploration/Space_Science/Mercury", "https://www.esa.int/Science_Exploration/Space_Science/Saturn",
            "https://www.esa.int/Science_Exploration/Space_Science/Venus", "https://www.esa.int/Applications/Observing_the_Earth/The_greenhouse_effect",
            "https://www.esa.int/Science_Exploration/Space_Science/The_Moon", "https://www.esa.int/kids/en/learn/Our_Universe/Planets_and_moons/The_Earth"],
    "icrc": ["https://www.icrc.org/en/law-and-policy/geneva-conventions-and-their-commentaries", "https://www.icrc.org/en/document/what-international-humanitarian-law",
             "https://www.icrc.org/en/law-and-policy/international-humanitarian-law", "https://www.icrc.org/en/who-we-are/history"],
    "eu": ["https://european-union.europa.eu/principles-countries-history/history-eu_en", "https://european-union.europa.eu/principles-countries-history/principles-and-values/aims-and-values_en",
           "https://european-union.europa.eu/institutions-law-budget/institutions-and-bodies/search-all-eu-institutions-and-bodies/european-parliament_en",
           "https://european-union.europa.eu/principles-countries-history/eu-countries_en", "https://climate.ec.europa.eu/climate-change/causes-climate-change_en",
           "https://european-union.europa.eu/institutions-law-budget/euro/countries-using-euro_en"],
    "fao_ilo": ["https://www.fao.org/soils-portal/en/", "https://www.fao.org/pollination/en/", "https://www.fao.org/agroecology/overview/en/",
                "https://www.fao.org/water/en/", "https://www.fao.org/food-loss-and-food-waste/flw-data/en/", "https://www.ilo.org/topics/child-labour",
                "https://www.ilo.org/topics/occupational-safety-and-health", "https://www.worldbank.org/en/topic/poverty/overview"],
    "uk_more": ["https://www.metoffice.gov.uk/weather/learn-about/weather/how-weather-works", "https://www.metoffice.gov.uk/weather/learn-about/weather/types-of-weather/rain",
                "https://www.metoffice.gov.uk/weather/climate/climate-explained/what-is-climate", "https://www.metoffice.gov.uk/weather/learn-about/weather/atmosphere",
                "https://www.metoffice.gov.uk/weather/climate-change/what-is-climate-change", "https://www.bankofengland.co.uk/knowledgebank/what-is-inflation",
                "https://www.bankofengland.co.uk/knowledgebank/what-is-money", "https://www.bankofengland.co.uk/knowledgebank/what-are-interest-rates",
                "https://www.nationalarchives.gov.uk/education/resources/magna-carta/"],
    "us_more": ["https://www.cdc.gov/clean-hands/about/index.html", "https://www.cdc.gov/clean-hands/data-research/facts-stats/index.html",
                "https://www.cdc.gov/vaccines/basics/index.html", "https://www.cdc.gov/physical-activity-basics/guidelines/index.html",
                "https://www.cdc.gov/oral-health/prevention/index.html", "https://www.cdc.gov/nutrition/features/healthy-eating-tips.html"],
})


def build_new() -> dict:
    out = {}
    for name in ("canada", "esa", "icrc", "eu", "fao_ilo", "uk_more", "us_more"):
        try:
            out[name] = build_seeds(name)
        except Exception as ex:
            out[name] = str(ex)
        print(f"  corpus {name}: {out[name]}", flush=True)
    return out


if __name__ == "__main__":
    import sys
    what = sys.argv[1:] or ["all"]
    if "all" in what:
        build_all()
    if "new" in what:
        build_new()
    if "wiktionary" in what:
        print("  wiktionary:", build_wiktionary(), flush=True)
    if "mathsisfun" in what:
        print("  mathsisfun:", build_mathsisfun(), flush=True)
