"""Full Atlas (exploratory, D75 step 2): the nine sources the author approved on 25 December 2026.

Stages (each run on GitHub by .github/workflows/atlas-full.yml, results on a branch atlas-full-<stage>-<run id>):
  robots   the robots.txt of every host, with the rule of decision D33 (helper of scripts/confirmatory/study1_fetch.py);
  index    for hosts that passed: one request to each address that the download would use, keeping only its HTTP status,
           type, size, SHA-256 and shape (JSON keys, or the addresses of API and data links of an HTML page), never the page itself.
One request at a time, 5 seconds apart; a 403, 429 or 503 ends the reading of that host. User-Agent of the project.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts" / "confirmatory"))
import study1_fetch as F  # noqa: E402

UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
PAUSE = 5.0
D = "https://dumps.wikimedia.org/{db}/latest/{db}-latest-{t}.sql.gz"
SOURCES = {
    "storyweaver": {"hosts": ["https://storyweaver.org.in"],
                    "addresses": ["https://storyweaver.org.in/", "https://storyweaver.org.in/api/v1/books/filters",
                                  "https://storyweaver.org.in/api/v1/books-search?page=1&per_page=24"]},
    "african_storybook": {"hosts": ["https://www.africanstorybook.org"],
                          "addresses": ["https://www.africanstorybook.org/", "https://www.africanstorybook.org/booklist.php"]},
    "bloom_library": {"hosts": ["https://bloomlibrary.org", "https://api.bloomlibrary.org"],
                      "addresses": ["https://bloomlibrary.org/", "https://api.bloomlibrary.org/v1/"]},
    "global_digital_library": {"hosts": ["https://digitallibrary.io", "https://api.digitallibrary.io"],
                               "addresses": ["https://digitallibrary.io/", "https://api.digitallibrary.io/book-api/v1/languages"]},
    "phet": {"hosts": ["https://phet.colorado.edu"],
             "addresses": ["https://phet.colorado.edu/services/metadata/1.3/simulations?format=json&summary"]},
    "openstax": {"hosts": ["https://openstax.org"],
                 "addresses": ["https://openstax.org/apps/cms/api/v2/pages/?type=books.Book&fields=title,book_subjects,book_state&limit=250"]},
    "open_textbook_library": {"hosts": ["https://open.umn.edu"],
                              "addresses": ["https://open.umn.edu/opentextbooks/subjects", "https://open.umn.edu/opentextbooks/textbooks.json"]},
    "libretexts": {"hosts": ["https://libretexts.org", "https://commons.libretexts.org"],
                   "addresses": ["https://libretexts.org/", "https://commons.libretexts.org/catalog"]},
    "wikibooks_wikiversity_data_files": {"hosts": ["https://dumps.wikimedia.org"],
                                         "addresses": [D.format(db=db, t=t) for db in ("enwikibooks", "dewikiversity")
                                                       for t in ("page", "categorylinks", "linktarget", "langlinks")]},
}


def robots(out: Path) -> int:
    res = {}
    for sid, s in SOURCES.items():
        res[sid] = [F.robots_verdict(h + "/robots.txt", a, UA) for h in s["hosts"] for a in s["addresses"] if a.startswith(h)]
        for v in res[sid]:
            v["passes_d33"] = bool(v["allowed_for_our_agent"]) and not v["ai_crawlers_refused_by_name"]
        time.sleep(PAUSE)
    F.write(out / "robots.json", res)
    print(json.dumps({k: [(v["target_url"], v.get("status"), v["passes_d33"], v["ai_crawlers_refused_by_name"]) for v in vs]
                      for k, vs in res.items()}, indent=1))
    return 0


def shape(body: bytes, ctype: str) -> dict:
    if "json" in ctype or body[:1] in (b"{", b"["):
        try:
            j = json.loads(body)
        except Exception:
            return {"json": "not parseable"}
        def keys(x, d=0):
            if d > 2:
                return type(x).__name__
            if isinstance(x, dict):
                return {k: keys(v, d + 1) for k, v in list(x.items())[:25]}
            if isinstance(x, list):
                return [len(x), keys(x[0], d + 1) if x else None]
            return type(x).__name__
        return {"json": keys(j)}
    if "html" in ctype:
        links = sorted(set(re.findall(r'href="([^"]*(?:api|json|catalog|download|opds|csv|export|language)[^"]*)"', body.decode("utf-8", "replace"), re.I)))
        return {"html_links": links[:60]}
    return {}


def index(out: Path, robots_json: Path) -> int:
    rob = json.loads(robots_json.read_text())
    res = {}
    for sid, s in SOURCES.items():
        ok = {v["target_url"] for v in rob.get(sid, []) if v["passes_d33"]}
        res[sid] = []
        for a in s["addresses"]:
            if a not in ok:
                res[sid].append({"address": a, "read": False, "why": "robots.txt (rule D33)"})
                continue
            rec = {"address": a, "read": True}
            try:
                if a.endswith(".sql.gz"):
                    req = urllib.request.Request(a, headers={"User-Agent": UA}, method="HEAD")
                    with urllib.request.urlopen(req, timeout=60) as r:
                        rec.update(status=r.status, bytes=int(r.headers.get("content-length") or 0), type=r.headers.get("content-type"))
                else:
                    st, body, h = F.get(a, UA)
                    rec.update(status=st, bytes=len(body), type=h.get("content-type"), sha256=hashlib.sha256(body).hexdigest(),
                               **shape(body, h.get("content-type") or ""))
            except urllib.error.HTTPError as ex:
                rec.update(status=ex.code)
            except Exception as ex:
                rec.update(status=None, error=str(ex)[:200])
            res[sid].append(rec)
            time.sleep(PAUSE)
            if rec.get("status") in (403, 429, 503):
                break
    F.write(out / "index.json", res)
    print(json.dumps({k: [(r["address"], r.get("status"), r.get("bytes")) for r in v] for k, v in res.items()}, indent=1))
    return 0


# ----------------------------------------------------------------------------- downloads (D75 addendum 2)
import gzip  # noqa: E402

_TUPLE = re.compile(r"\((?:'(?:[^'\\]|\\.)*'|[^'()])*\)")
_FIELD = re.compile(r"'((?:[^'\\]|\\.)*)'|(NULL)|([-+0-9.eE]+)")


def _unesc(x: str) -> str:
    return re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t", "0": "\0"}.get(m.group(1), m.group(1)), x)


def sql_rows(gz: bytes):
    """(columns, rows) of a MediaWiki table dump; columns from its CREATE TABLE statement."""
    text = gzip.decompress(gz).decode("utf-8", "replace")
    m = re.search(r"CREATE TABLE `[^`]+` \((.*?)\n\)", text, re.S)
    cols = re.findall(r"^\s*`([^`]+)`", m.group(1), re.M) if m else []
    rows = []
    # each INSERT statement runs from its VALUES to the ";" that ends a line; the rows may stand on lines of their own
    # (the dumps of December 2026 put one row on each line: D75 addendum 5)
    for m in re.finditer(r"INSERT INTO `[^`]+`(?:\s*\([^)]*\))?\s+VALUES\s*(.*?);\s*$", text, re.S | re.M):
        body = m.group(1)
        for t in _TUPLE.finditer(body):
            row = []
            for f in _FIELD.finditer(t.group(0)[1:-1]):
                row.append(_unesc(f.group(1)) if f.group(1) is not None else (None if f.group(2) else f.group(3)))
            rows.append(row)
    return cols, rows


def _get_slow(url: str, log: list) -> bytes | None:
    try:
        st, body, h = F.get(url, UA, timeout=300)
        log.append({"address": url, "status": st, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest(), "utc": F.now()})
        return body
    except urllib.error.HTTPError as ex:
        log.append({"address": url, "status": ex.code, "utc": F.now()})
        if ex.code in (403, 429, 503):
            raise SystemExit(f"asked to slow down or refused at {url}: reading ends (rule of D73 addendum 1)")
    except Exception as ex:
        log.append({"address": url, "status": None, "error": str(ex)[:200], "utc": F.now()})
    finally:
        time.sleep(PAUSE)
    return None


def wikimedia(out: Path) -> int:
    """For each open Wikibooks and Wikiversity edition: the books (main-namespace pages grouped by the part of the title
    before the first '/', redirects left out) and, for each category of a book, the number of books and its English name."""
    sites = json.loads((ROOT / "runs" / "confirmatory" / "study1" / "fetch" / "datafiles_sites.json").read_text())
    eds = [x for x in sites if x["project"] in ("wikibooks", "wikiversity") and not x["closed"] and not x["not_a_language_edition"]]
    log, res = [], {}
    for e in eds:
        db = e["dbname"]
        raw = {t: _get_slow(D.format(db=db, t=t), log) for t in ("page", "categorylinks", "linktarget", "langlinks")}
        if not raw["page"] or not raw["categorylinks"]:
            res[db] = {"read": False}
            continue
        pc, pr = sql_rows(raw["page"])
        ix = {c: i for i, c in enumerate(pc)}
        book_of, cat_page = {}, {}
        for r in pr:
            ns, title = r[ix["page_namespace"]], r[ix["page_title"]]
            if ns == "0" and r[ix["page_is_redirect"]] == "0":
                book_of[r[ix["page_id"]]] = title.split("/")[0]
            elif ns == "14":
                cat_page[title] = r[ix["page_id"]]
        cc, cr = sql_rows(raw["categorylinks"])
        cx = {c: i for i, c in enumerate(cc)}
        target = {}
        if "cl_to" not in cx and raw["linktarget"]:
            lc, lr = sql_rows(raw["linktarget"])
            lx = {c: i for i, c in enumerate(lc)}
            target = {r[lx["lt_id"]]: r[lx["lt_title"]] for r in lr if r[lx["lt_namespace"]] == "14"}
        books_in = {}
        for r in cr:
            b = book_of.get(r[cx["cl_from"]])
            if b is None:
                continue
            cat = r[cx["cl_to"]] if "cl_to" in cx else target.get(r[cx["cl_target_id"]])
            if cat:
                books_in.setdefault(cat, set()).add(b)
        english = {}
        if raw["langlinks"]:
            gc, gr = sql_rows(raw["langlinks"])
            gx = {c: i for i, c in enumerate(gc)}
            en = {r[gx["ll_from"]]: r[gx["ll_title"]] for r in gr if r[gx["ll_lang"]] == "en"}
            english = {c: en[pid].split(":", 1)[-1] for c, pid in cat_page.items() if pid in en}
        res[db] = {"read": True, "project": e["project"], "iso639_3": e["iso639_3"], "books": len(set(book_of.values())),
                   "categories": {c: {"books": len(b), "english": (c if db.startswith("en") else english.get(c))}
                                  for c, b in sorted(books_in.items())}}
        print(db, res[db]["books"], len(books_in), flush=True)
    F.write(out / "wikimedia_books.json", res)
    F.write(out / "wikimedia_log.json", log)
    return 0


def _walk(x, keys, found, d=0):
    if d > 6:
        return
    if isinstance(x, dict):
        for k, v in x.items():
            if any(w in k.lower() for w in keys):
                found.setdefault(k, []).append(v if not isinstance(v, (dict, list)) else json.dumps(v)[:300])
            _walk(v, keys, found, d + 1)
    elif isinstance(x, list):
        for v in x:
            _walk(v, keys, found, d + 1)


def sites(out: Path) -> int:
    log, res = [], {}
    # PhET: each simulation, the subject-like fields it carries, and the locales it is translated into
    b = _get_slow(SOURCES["phet"]["addresses"][0], log)
    if b:
        j = json.loads(b)
        sims = []
        for p in j.get("projects", []):
            for sim in p.get("simulations", []):
                f = {}
                _walk(sim, ("subject", "categor", "topic", "grade", "level"), f)
                locs = sorted({ls.get("locale") for ls in sim.get("localizedSimulations", []) if isinstance(ls, dict) and ls.get("locale")})
                sims.append({"name": sim.get("name"), "fields": {k: v[:5] for k, v in f.items()}, "locales": locs})
        res["phet"] = {"simulations": sims, "shape_of_one": sorted(j["projects"][0]["simulations"][0].keys()) if j.get("projects") else None}
    # OpenStax: title, subjects, state, locale of every book
    b = _get_slow("https://openstax.org/apps/cms/api/v2/pages/?type=books.Book&fields=title,book_subjects,book_state,locale&limit=250", log)
    if b:
        j = json.loads(b)
        res["openstax"] = [{"title": i.get("title"), "subjects": [s.get("subject_name") or s for s in i.get("book_subjects", [])],
                            "state": i.get("book_state"), "locale": i.get("meta", {}).get("locale") or i.get("locale")} for i in j.get("items", [])]
    # StoryWeaver: the filter lists, then the number of books in each language
    b = _get_slow("https://storyweaver.org.in/api/v1/books/filters", log)
    if b:
        flt = json.loads(b)["data"]
        key = flt["language"]["queryKey"]
        langs = flt["language"]["queryValues"]
        res["storyweaver"] = {"levels": flt.get("level", {}).get("queryValues"), "language_key": key, "languages": {}}
        for lg in langs:
            name = lg.get("name") if isinstance(lg, dict) else lg
            qv = lg.get("queryValue", name) if isinstance(lg, dict) else lg
            bb = _get_slow(f"https://storyweaver.org.in/api/v1/books-search?{key}={urllib.parse.quote(str(qv))}&page=1&per_page=1", log)
            if bb:
                res["storyweaver"]["languages"][name] = json.loads(bb).get("metadata", {}).get("hits")
    # structure of the pages that need a reader of their own (no page copy is kept)
    for sid, url in (("african_storybook", "https://www.africanstorybook.org/booklist.php"), ("global_digital_library", "https://digitallibrary.io/"),
                     ("bloom_library", "https://bloomlibrary.org/"), ("libretexts", "https://commons.libretexts.org/catalog")):
        b = _get_slow(url, log)
        if not b:
            continue
        t = b.decode("utf-8", "replace")
        res.setdefault("structure", {})[sid] = {
            "tags": sorted({m for m in re.findall(r"<([a-zA-Z][a-zA-Z0-9-]*)", t)})[:60],
            "classes": [c for c, _ in __import__("collections").Counter(re.findall(r'class="([^"]{1,40})"', t)).most_common(40)],
            "data_attributes": sorted(set(re.findall(r"\b(data-[a-z-]+)=", t)))[:40],
            "addresses_in_page": sorted(set(re.findall(r"https?://[a-zA-Z0-9.-]+(?:/[a-zA-Z0-9_./-]*)?(?:api|graphql|parse|books|catalog)[a-zA-Z0-9_./-]*", t)))[:40],
            "scripts": sorted(set(re.findall(r'<script[^>]+src="([^"]+)"', t)))[:20],
            "has_next_data": "__NEXT_DATA__" in t}
    F.write(out / "sites.json", res)
    F.write(out / "sites_log.json", log)
    return 0


def otl(out: Path) -> int:
    """Open Textbook Library: every book's language, licence and subjects; its robots.txt asks for 120 s between requests.
    One GitHub job may run 6 hours, so the reading is done in parts: each part starts at the address in OTL_FROM (empty:
    the first page), stores its tables after every page, and stops before 330 minutes, writing the next address to
    otl_next.json for the next part (D75 addendum 8)."""
    start = time.time()
    log, books, n = [], [], 0
    url = os.environ.get("OTL_FROM", "").strip() or "https://open.umn.edu/opentextbooks/textbooks.json"
    if not url.startswith("https://open.umn.edu/opentextbooks/textbooks.json"):
        raise SystemExit("OTL_FROM must be an address of the Open Textbook Library list")
    first = url
    while url and n < 400:
        b = _get_slow(url, log)
        n += 1
        if not b:
            break
        j = json.loads(b)
        for x in j.get("data", []):
            books.append({"id": x.get("id"), "language": x.get("language"), "license": x.get("license"),
                          "subjects": [s.get("name") if isinstance(s, dict) else s for s in x.get("subjects", [])]})
        url = j.get("links", {}).get("next")
        F.write(out / "otl_books.json", books)
        F.write(out / "otl_log.json", log)
        F.write(out / "otl_next.json", {"first_address_of_this_part": first, "next_address": url, "pages": n,
                                          "finished": not url})
        if url and time.time() - start > 330 * 60:
            break
        if url:
            time.sleep(120 - PAUSE)
    F.write(out / "otl_books.json", books)
    F.write(out / "otl_log.json", log)
    return 0


_ROBOTS: dict = {}


def _allowed(url: str) -> bool:
    import urllib.robotparser
    host = re.match(r"https?://[^/]+", url).group(0)
    if host not in _ROBOTS:
        v = F.robots_verdict(host + "/robots.txt", url, UA)
        rp = None
        if v.get("status") == 200:
            st, body, _ = F.get(host + "/robots.txt", UA)
            rp = urllib.robotparser.RobotFileParser()
            rp.parse(body.decode("utf-8", "replace").splitlines())
        _ROBOTS[host] = (v, rp)
        time.sleep(PAUSE)
    v, rp = _ROBOTS[host]
    if v["ai_crawlers_refused_by_name"]:
        return False
    return True if rp is None and v.get("allowed_for_our_agent") else bool(rp and rp.can_fetch(F.AGENT, url))


def _tokens(t: str) -> dict:
    C = __import__("collections").Counter
    return {"json_keys": [k for k, _ in C(re.findall(r'"([A-Za-z_][A-Za-z0-9_]{1,30})"\s*:', t)).most_common(50)],
            "js_keys": [k for k, _ in C(re.findall(r"\b([A-Za-z_][A-Za-z0-9_]{1,30})\s*:", t)).most_common(30)],
            "addresses": sorted(set(re.findall(r"https?://[A-Za-z0-9.-]+[A-Za-z0-9_./?=&-]*", t)))[:80],
            "api_paths": sorted(set(re.findall(r"[\"'`](/[A-Za-z0-9_./-]*(?:api|parse|graphql|search|books|catalog|language)[A-Za-z0-9_./-]*)", t)))[:80]}


def discover(out: Path) -> int:
    """How each source that needs its own reader gives its data: keys, addresses and API paths found in its answers
    and in its own scripts (only these words are kept, never the files)."""
    log, res = [], {}
    asks = {
        "storyweaver": ["https://storyweaver.org.in/api/v1/languages", "https://storyweaver.org.in/api/v1/books/filters?languages=true"],
        "phet": ["https://phet.colorado.edu/services/metadata/1.3/simulations?format=json"],
        "african_storybook": ["https://www.africanstorybook.org/booklist.php"],
        "bloom_library": ["https://bloomlibrary.org/static/index-sbwrm9D5.js"],
        "libretexts": ["https://commons.libretexts.org/assets/index-D3rGApsi.js", "https://commons.libretexts.org/env.js?v=2.162.2"],
        "global_digital_library": ["https://digitallibrary.io/_next/static/immutable/chunks/" + c for c in (
            "00z4pmesk2f4f.js", "01n8_z9y9qaj9.js", "0c0hxoamwjsbw.js", "0h0x62hq9dqhe.js", "0k46l0-jsw7tw.js", "196ie6subltr7.js",
            "19fmdmpn891rk.js", "2-qk6wn3pw9-g.js", "378n7f_8ly-6m.js", "3pm23-e5mmnk_.js")],
    }
    for sid, urls in asks.items():
        res[sid] = []
        for u in urls:
            if not _allowed(u):
                res[sid].append({"address": u, "read": False, "why": "robots.txt (rule D33)"})
                continue
            b = _get_slow(u, log)
            if b is None:
                res[sid].append({"address": u, "read": True, "status": log[-1].get("status")})
                continue
            t = b.decode("utf-8", "replace")
            rec = {"address": u, "read": True, "bytes": len(b), **_tokens(t)}
            if sid == "phet":
                j = json.loads(b)
                rec["top_keys"] = sorted(j.keys())
                sim = j["projects"][0]["simulations"][0]
                ls = sim.get("localizedSimulations")
                rec["localized_type"] = type(ls).__name__
                rec["localized_sample"] = (sorted(ls[0].keys()) if isinstance(ls, list) and ls else (list(ls.keys())[:5] if isinstance(ls, dict) else None))
                rec["subjects_sample"] = sim.get("subjects")
                rec["common_keys"] = sorted(j.get("common", {}).keys())
            if sid == "storyweaver":
                try:
                    j = json.loads(b)
                    d = j.get("data", j)
                    rec["shape"] = {k: (type(v).__name__, len(v) if isinstance(v, (list, dict)) else None) for k, v in (d.items() if isinstance(d, dict) else [])}
                    if isinstance(d, list):
                        rec["n"], rec["sample_keys"] = len(d), sorted(d[0].keys()) if d and isinstance(d[0], dict) else None
                except Exception as ex:
                    rec["json"] = str(ex)[:100]
            res[sid].append(rec)
    F.write(out / "discover.json", res)
    F.write(out / "discover_log.json", log)
    return 0



def _shape(x, d=0):
    if d > 3:
        return type(x).__name__
    if isinstance(x, dict):
        return {k: _shape(v, d + 1) for k, v in list(x.items())[:20]}
    if isinstance(x, list):
        return [len(x), _shape(x[0], d + 1) if x else None]
    return type(x).__name__


def _json(u, log):
    if not _allowed(u):
        log.append({"address": u, "read": False, "why": "robots.txt (rule D33)"})
        return None
    b = _get_slow(u, log)
    if b is None:
        return None
    try:
        return json.loads(b)
    except Exception:
        log[-1]["json"] = False
        return b


def readers(out: Path) -> int:
    """Second readers (D75 addendum 3): the data addresses found by the discovery stage. Kept: derived counts, subjects, languages."""
    log, res = [], {}
    # PhET: subject names from its own category list, the locales of each simulation
    j = _json("https://phet.colorado.edu/services/metadata/1.3/simulations?format=json", log)
    if isinstance(j, dict):
        cats = j.get("categories")
        res["phet_categories_shape"] = _shape(cats)
        names = {}
        def collect(c):
            if isinstance(c, dict):
                if "id" in c:
                    nm = c.get("name") or c.get("strings", {}).get("en") if isinstance(c.get("strings"), dict) else c.get("name")
                    if not nm and isinstance(c.get("strings"), dict):
                        nm = json.dumps(c["strings"])[:120]
                    names[c["id"]] = nm
                for v in c.values():
                    collect(v)
            elif isinstance(c, list):
                for v in c:
                    collect(v)
        collect(cats)
        res["phet_categories"] = {str(k): v for k, v in names.items()}
        sims = []
        for pr in j.get("projects", []):
            for sim in pr.get("simulations", []):
                ls = sim.get("localizedSimulations") or {}
                sims.append({"name": sim.get("name"), "subjects": sim.get("subjects"), "low": sim.get("lowGradeLevel"),
                             "high": sim.get("highGradeLevel"), "locales": sorted(ls.keys()) if isinstance(ls, dict) else []})
        res["phet_simulations"] = sims
    # African Storybook: the books of its book list, by language and level (values of the page's book objects)
    if _allowed("https://www.africanstorybook.org/booklist.php"):
        b = _get_slow("https://www.africanstorybook.org/booklist.php", log)
        if b:
            t = b.decode("utf-8", "replace")
            C = __import__("collections").Counter
            res["african_storybook"] = {"lang_values": dict(C(re.findall(r"\blang\s*:\s*['\"]([^'\"]*)['\"]", t))),
                                        "level_values": dict(C(re.findall(r"\blevel\s*:\s*['\"]?([^'\",}]*)", t))),
                                        "books": len(re.findall(r"\bid\s*:\s*['\"]?\d+", t))}
    # Global Digital Library: its language list
    j = _json("https://digitallibrary.io/api/language", log)
    res["global_digital_library"] = {"shape": _shape(j), "data": j if isinstance(j, (list, dict)) and len(json.dumps(j)) < 200000 else None}
    # Bloom Library: candidate addresses of its public interface
    res["bloom_library"] = {}
    for u in ("https://api.bloomlibrary.org/v1/languages", "https://api.bloomlibrary.org/v1/language", "https://api.bloomlibrary.org/v1/books?limit=1"):
        j = _json(u, log)
        res["bloom_library"][u] = {"status": log[-1].get("status"), "shape": _shape(j) if isinstance(j, (list, dict)) else None}
    # LibreTexts: its catalogue interface
    res["libretexts"] = {}
    for u in ("https://commons.libretexts.org/api/v1/commons/catalog?activePage=1&limit=1", "https://commons.libretexts.org/api/v1/commons/mastercatalog?limit=1"):
        j = _json(u, log)
        res["libretexts"][u] = {"status": log[-1].get("status"), "shape": _shape(j) if isinstance(j, (list, dict)) else None}
    # StoryWeaver: every book's language and level, 100 to a page if the site allows it
    C = __import__("collections").Counter
    langs, levels, page, total = C(), C(), 1, None
    while True:
        j = _json(f"https://storyweaver.org.in/api/v1/books-search?page={page}&per_page=100", log)
        if not isinstance(j, dict) or not j.get("data"):
            break
        md = j.get("metadata", {})
        total = md.get("totalPages")
        for bk in j["data"]:
            langs[bk.get("language")] += 1
            levels[bk.get("level")] += 1
        if page == 1 and md.get("perPage") not in (100, "100"):
            res["storyweaver_note"] = f"the site gives {md.get('perPage')} books to a page; reading stopped after page 1"
            break
        page += 1
        if not total or page > int(total) or page > 2000:
            break
    res["storyweaver"] = {"languages": dict(langs), "levels": dict(levels), "pages_read": page - 1, "total_pages": total}
    F.write(out / "readers.json", res)
    F.write(out / "readers_log.json", log)
    return 0



def readers2(out: Path) -> int:
    """Third readers (D75 addendum 4): LibreTexts' master catalogue, African Storybook's language names, StoryWeaver by language."""
    log, res = [], {}
    j = _json("https://commons.libretexts.org/api/v1/commons/mastercatalog", log)
    if isinstance(j, dict):
        res["libretexts"] = [{"library": b.get("library"), "subject": b.get("subject"), "license": b.get("license"),
                              "tags": b.get("libraryTags"), "id": b.get("bookID")} for b in j.get("books", [])]
    # African Storybook: the names of its language numbers, from the pairs of number and name in the book list page
    rd = json.loads(sorted(ROOT.glob("runs/atlas_full/readers_*/readers.json"))[-1].read_text())
    ids = {x.strip() for v in rd.get("african_storybook", {}).get("lang_values", {}) for x in v.split(",") if x.strip()}
    if _allowed("https://www.africanstorybook.org/booklist.php"):
        b = _get_slow("https://www.africanstorybook.org/booklist.php", log)
        if b:
            t = b.decode("utf-8", "replace")
            pairs = {}
            for m in re.finditer(r"['\"]?(\d{2,6})['\"]?\s*[:,=]\s*\{?\s*(?:name|title|label|lang(?:uage)?_?name)?\s*:?\s*['\"]([^'\"<>{}]{2,60})['\"]", t):
                if m.group(1) in ids:
                    pairs.setdefault(m.group(1), set()).add(m.group(2))
            for m in re.finditer(r"value=['\"](\d{2,6})['\"][^>]*>\s*([^<]{2,60})<", t):
                if m.group(1) in ids:
                    pairs.setdefault(m.group(1), set()).add(m.group(2).strip())
            res["african_storybook_language_names"] = {k: sorted(v)[:5] for k, v in pairs.items()}
            res["african_storybook_ids_without_name"] = sorted(ids - set(pairs))
        for u in ("https://www.africanstorybook.org/languages.php", "https://www.africanstorybook.org/api/languages"):
            jj = _json(u, log)
            res.setdefault("african_storybook_language_pages", {})[u] = {"status": log[-1].get("status"), "shape": _shape(jj) if isinstance(jj, (list, dict)) else (len(jj) if isinstance(jj, bytes) else None)}
            if isinstance(jj, bytes):
                t2 = jj.decode("utf-8", "replace")
                for m in re.finditer(r"value=['\"](\d{2,6})['\"][^>]*>\s*([^<]{2,60})<", t2):
                    if m.group(1) in ids:
                        res.setdefault("african_storybook_language_names", {}).setdefault(m.group(1), []).append(m.group(2).strip())
    # StoryWeaver: the number of books for each candidate language name (names seen in its first 2,000 books and in the
    # Global Digital Library's list; the site's own filter list holds no languages)
    cands = sorted(set(rd.get("storyweaver", {}).get("languages", {})) |
                   {x["name"] for x in (rd.get("global_digital_library", {}).get("data") or []) if isinstance(x, dict) and x.get("name")})
    res["storyweaver_by_language"] = {}
    for nm in cands:
        jj = _json(f"https://storyweaver.org.in/api/v1/books-search?language={urllib.parse.quote(nm)}&page=1&per_page=1", log)
        if isinstance(jj, dict):
            res["storyweaver_by_language"][nm] = jj.get("metadata", {}).get("hits")
    F.write(out / "readers2.json", res)
    F.write(out / "readers2_log.json", log)
    return 0



def wmdiag(out: Path) -> int:
    """Why the Wikimedia reader found no books (D75 addendum 5): the form of the four tables of one small edition, with
    every letter replaced by 'a' and every digit by '0', so that no text of the pages is kept."""
    log, res = [], {}
    for t in ("page", "categorylinks", "linktarget", "langlinks"):
        raw = _get_slow(D.format(db="afwikibooks", t=t), log)
        if not raw:
            continue
        text = gzip.decompress(raw).decode("utf-8", "replace")
        lines = text.split("\n")
        ins = [l for l in lines if l.startswith("INSERT")]
        cols, rows = sql_rows(raw)
        mask = lambda x: re.sub(r"[0-9]", "0", re.sub(r"[^\W\d_]", "a", x))
        res[t] = {"lines": len(lines), "insert_lines": len(ins), "columns": cols, "rows_read": len(rows),
                  "create_table": mask(text[text.find("CREATE TABLE"):text.find("CREATE TABLE") + 900]) if "CREATE TABLE" in text else None,
                  "line_starts": sorted({mask(l[:30]) for l in lines if l.strip()})[:40],
                  "first_insert_form": mask(ins[0][:400]) if ins else None}
    F.write(out / "wmdiag.json", res)
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["robots", "index", "wikimedia", "sites", "otl", "discover", "readers", "readers2", "wmdiag"])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.stage == "index":
        sys.exit(index(a.out, a.out / "robots.json"))
    sys.exit({"robots": robots, "wikimedia": wikimedia, "sites": sites, "otl": otl, "discover": discover, "readers": readers, "readers2": readers2, "wmdiag": wmdiag}[a.stage](a.out))
