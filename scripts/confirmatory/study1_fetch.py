#!/usr/bin/env python3
# Vidya Open: Study 1 (the Free Education Atlas), the single download of the registered plan. Decision D73.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The steps around the registered download program. They run once, on a GitHub runner, started by hand
(.github/workflows/atlas-fetch.yml). The registered program itself (vidya/fetch/sources.py at the registered commit)
is not in this file and is not changed: the workflow runs it as written, `python -m vidya.fetch.sources`.

  robots     before anything is downloaded: the robots.txt of every site, read with the project's User-Agent.
             Exit 3: the Kiwix or the Gutenberg catalogue may not be read by a program, so nothing is downloaded.
             Exit 4: Wikimedia's file refuses AI crawlers by name, which the author did not know when deciding (D73).
  derive     after the registered program: tables made from its raw downloads with the registered parser. They hold
             names, addresses and counts, no third-party text. The raw downloads are not kept (their SHA-256 is).
  datafiles  the cross-check that D73 adds: the list of language editions from Wikimedia's public site lists and the
             article counter of each edition from Wikimedia's official data files. No live programming interface.

Nothing in this file looks at a result of the Atlas: no coverage is computed here."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
import urllib.robotparser
from pathlib import Path

# the list of decision D33 (vidya/sources3/govsources.py): a site that refuses these by name has opted out of AI use
AI_BOTS = ("gptbot", "claudebot", "claude-web", "anthropic-ai", "ccbot", "google-extended", "chatgpt-user",
           "perplexitybot", "cohere-ai", "bytespider")
AGENT = "VidyaOpen"
FAMILIES = {"wikipedia": "wiki", "wikibooks": "wikibooks", "wikiversity": "wikiversity", "wiktionary": "wiktionary"}
LIST_URL = "https://noc.wikimedia.org/conf/dblists/{name}.dblist"
STATS_URL = "https://dumps.wikimedia.org/{db}/latest/{db}-latest-site_stats.sql.gz"
CODE_RENAMED = {"be-x-old": "be-tarask"}      # the database is still called be_x_old; the edition's code is be-tarask
# sites that the registered program's site list keeps apart from the language editions ("specials") or does not hold
NOT_LANGUAGE_LISTS = ("special", "private", "fishbowl")
PAUSE = 5.0                                   # seconds between two requests to the data files (one connection); 0.5 in the first run (D73 addendum 1)
ASKED_TO_SLOW_DOWN = (403, 429, 503)          # one such answer ends the reading: it is not asked again (D73 addendum 1)
MAX_FAILURES_IN_A_ROW = 5


def now() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def frozen_sources(frozen: Path):
    """The registered module, imported from the checkout of the registered commit."""
    sys.path.insert(0, str(frozen))
    from vidya.fetch import sources as S
    assert Path(S.__file__).resolve().is_relative_to(frozen.resolve()), "the registered module must come from the registered checkout"
    return S


def get(url: str, ua: str, timeout: int = 90):
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read(), {k.lower(): v for k, v in r.headers.items()}


def write(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8")


# ----------------------------------------------------------------------------- robots.txt
def robots_verdict(robots_url: str, target_url: str, ua: str) -> dict:
    """The rule of decision D33, as vidya/sources3/govsources.py applies it: (2) robots.txt allows our User-Agent for the
    address we read, (3) robots.txt does not refuse a well-known AI crawler by name. A file that cannot be read counts
    as a refusal; a missing file (404, 410) refuses nothing."""
    rec = {"robots_url": robots_url, "target_url": target_url, "checked_utc": now()}
    try:
        status, body, _ = get(robots_url, ua)
    except urllib.error.HTTPError as ex:
        status, body = ex.code, b""
    except Exception as ex:
        return {**rec, "status": None, "allowed_for_our_agent": False, "ai_crawlers_refused_by_name": [],
                "note": f"robots.txt not readable: {str(ex)[:200]}"}
    rec["status"] = status
    if status in (404, 410):
        return {**rec, "allowed_for_our_agent": True, "ai_crawlers_refused_by_name": [], "note": "no robots.txt: nothing is disallowed"}
    if status != 200:
        return {**rec, "allowed_for_our_agent": False, "ai_crawlers_refused_by_name": [], "note": f"robots.txt answered HTTP {status}"}
    txt = body.decode("utf-8", "replace")
    rp = urllib.robotparser.RobotFileParser()
    rp.parse(txt.splitlines())
    base = re.match(r"https?://[^/]+", robots_url).group(0)
    agents = [a.strip().lower() for a in re.findall(r"(?im)^\s*user-agent:\s*(\S+)", txt)]
    refused = sorted({a for a in agents if a in AI_BOTS and not rp.can_fetch(a, base + "/")})
    return {**rec, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
            "allowed_for_our_agent": bool(rp.can_fetch(AGENT, target_url)), "ai_crawlers_refused_by_name": refused,
            "crawl_delay_seconds": rp.crawl_delay(AGENT)}


def robots(frozen: Path, out: Path) -> int:
    S = frozen_sources(frozen)
    sites = {
        "wikimedia_live_interface": ("https://meta.wikimedia.org/robots.txt", S.URLS["wikimedia_sitematrix"]),
        "kiwix_catalogue": ("https://library.kiwix.org/robots.txt", S.URLS["kiwix_opds"]),
        "gutenberg_catalogue": ("https://www.gutenberg.org/robots.txt", S.URLS["gutenberg_catalog"]),
        "wikimedia_data_files": ("https://dumps.wikimedia.org/robots.txt", STATS_URL.format(db="enwiki")),
        "wikimedia_site_lists": ("https://noc.wikimedia.org/robots.txt", LIST_URL.format(name="closed")),
    }
    v = {k: robots_verdict(r, t, S.UA) for k, (r, t) in sites.items()}
    ok = lambda k: v[k]["allowed_for_our_agent"] and not v[k]["ai_crawlers_refused_by_name"]   # noqa: E731
    decision = {
        "user_agent": S.UA,
        "kiwix_catalogue_may_be_read": ok("kiwix_catalogue"),
        "gutenberg_catalogue_may_be_read": ok("gutenberg_catalogue"),
        "wikimedia_live_interface_allowed_by_robots_txt": v["wikimedia_live_interface"]["allowed_for_our_agent"],
        "wikimedia_refuses_ai_crawlers_by_name": bool(v["wikimedia_live_interface"]["ai_crawlers_refused_by_name"]),
        "data_files_may_be_read": ok("wikimedia_data_files") and ok("wikimedia_site_lists"),
    }
    code = 0
    if not (decision["kiwix_catalogue_may_be_read"] and decision["gutenberg_catalogue_may_be_read"]):
        code = 3
    elif decision["wikimedia_refuses_ai_crawlers_by_name"]:
        code = 4
    decision["registered_program_is_started"] = code == 0
    write(out / "robots.json", {"sites": v, "decision": decision})
    print(json.dumps(decision, indent=1))
    return code


# ----------------------------------------------------------------------------- tables from the registered download
def derive(frozen: Path, out: Path) -> int:
    S = frozen_sources(frozen)
    cache = frozen / "data" / "_cache"
    raw = (cache / "wikimedia_sitematrix.raw").read_bytes()
    recs, unmapped = S.parse_sitematrix(raw)                     # the registered parser, before the article threshold
    sites = []
    for k, v in json.loads(raw)["sitematrix"].items():
        if k in ("count", "specials"):
            continue
        for site in v.get("site", []):
            proj = S.WIKI_PROJECTS.get(site.get("code"))
            if proj:
                sites.append({"language_code": v.get("code"), "iso639_3": S.to_iso639_3(v.get("code", "")), "project": proj,
                              "url": site.get("url"), "dbname": site.get("dbname"), "closed": "closed" in site})
    sites.sort(key=lambda s: (s["project"], str(s["dbname"])))
    write(out / "wiki_records_before_threshold.json", {"records": recs, "unmapped_codes": unmapped})
    write(out / "wiki_sites.json", sites)
    counts = json.loads((cache / "wiki_article_counts.json").read_text())
    write(out / "wiki_article_counts.json", counts)
    # tallies of the two catalogues: numbers only (what the registered parsers were given)
    import csv
    import io
    import xml.etree.ElementTree as ET
    tallies = {"wikimedia": {"sites_in_the_four_projects": len(sites), "of_these_closed": sum(s["closed"] for s in sites),
                             "records_before_threshold": len(recs), "sites_with_an_article_count": len(counts)}}
    try:
        root = ET.fromstring((cache / "kiwix_opds.raw").read_bytes())
        entries = list(root.iter(f"{S.ATOM}entry"))
        tallies["kiwix"] = {"entries": len(entries), "entries_without_a_language": sum(1 for e in entries if not (e.findtext(f"{S.ATOM}language") or "").strip())}
    except Exception as ex:
        tallies["kiwix"] = {"error": str(ex)[:200]}
    try:
        rows = list(csv.DictReader(io.StringIO((cache / "gutenberg_catalog.raw").read_bytes().decode("utf-8", errors="replace"))))
        tallies["gutenberg"] = {"rows": len(rows), "rows_of_type_text": sum(1 for r in rows if r.get("Type", "Text") == "Text")}
    except Exception as ex:
        tallies["gutenberg"] = {"error": str(ex)[:200]}
    write(out / "source_tallies.json", tallies)
    print(json.dumps(tallies, indent=1))
    return 0


# ----------------------------------------------------------------------------- Wikimedia's official data files
def parse_dblist(text: str) -> list[str]:
    """One database name per line; '#' starts a comment. Anything else stops the step (a technical fault, no data lost)."""
    out = []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        if not re.fullmatch(r"[a-z0-9_]+", line):
            raise ValueError(f"unexpected line in a site list: {line[:60]!r}")
        out.append(line)
    return out


def parse_site_stats(sql: str) -> int | None:
    """The article counter (column ss_good_articles) of the one row of the table site_stats in a MediaWiki table dump.
    This is the counter that the live interface reports as statistics.articles."""
    m = re.search(r"CREATE TABLE `site_stats` \((.*?)\n\)", sql, re.S)
    v = re.search(r"INSERT INTO `site_stats`(?:\s*\([^)]*\))?\s+VALUES\s*\(([^)]*)\)", sql)
    if not m or not v:
        at = sql.find("INSERT INTO")
        raise ValueError(f"no site_stats table or row in the data file; {len(sql)} characters, table found: {bool(m)}, near INSERT: {sql[at:at + 120]!r}")
    cols = re.findall(r"^\s*`(\w+)`", m.group(1), re.M)
    vals = [x.strip() for x in v.group(1).split(",")]
    if len(cols) != len(vals) or "ss_good_articles" not in cols:
        raise ValueError(f"columns {cols} do not fit the row {vals}")
    val = vals[cols.index("ss_good_articles")]
    return None if val.upper() == "NULL" else int(val)


def code_of(db: str, suffix: str) -> str | None:
    if not db.endswith(suffix) or len(db) == len(suffix):
        return None
    code = db[: -len(suffix)].replace("_", "-")
    return CODE_RENAMED.get(code, code)


def datafiles(frozen: Path, out: Path, rawdir: Path) -> int:
    S = frozen_sources(frozen)
    rob = json.loads((out / "robots.json").read_text()) if (out / "robots.json").exists() else None
    if rob and not rob["decision"]["data_files_may_be_read"]:
        write(out / "datafiles_skipped.json", {"reason": "robots.txt of the data files or of the site lists does not allow it", "utc": now()})
        print("data files not read: robots.txt")
        return 0
    delay = PAUSE
    if rob:
        delay = max([PAUSE] + [float(rob["sites"][k].get("crawl_delay_seconds") or 0) for k in ("wikimedia_data_files", "wikimedia_site_lists")])
    lists, names = {}, {}
    for name in list(FAMILIES) + ["closed"] + list(NOT_LANGUAGE_LISTS):
        url = LIST_URL.format(name=name)
        try:
            status, body, _ = get(url, S.UA)
        except urllib.error.HTTPError as ex:
            if name in NOT_LANGUAGE_LISTS and ex.code == 404:    # an optional list that is not published: recorded
                names[name], lists[name] = [], {"url": url, "status": 404, "names": 0, "retrieved_utc": now()}
                time.sleep(delay)
                continue
            raise
        names[name] = parse_dblist(body.decode("utf-8", "replace"))
        lists[name] = {"url": url, "status": status, "sha256": hashlib.sha256(body).hexdigest(), "bytes": len(body),
                       "names": len(names[name]), "retrieved_utc": now()}
        (rawdir / "lists").mkdir(parents=True, exist_ok=True)
        (rawdir / "lists" / f"{name}.dblist").write_bytes(body)
        time.sleep(delay)
    write(out / "datafiles_lists.json", lists)
    closed = set(names["closed"])
    not_language = set().union(*(names[n] for n in NOT_LANGUAGE_LISTS))
    sites, recs, counts, unmapped = [], [], {}, []
    in_a_row = 0
    todo = [(proj, db) for proj, _ in FAMILIES.items() for db in names[proj]]
    for i, (proj, db) in enumerate(todo):
        code = code_of(db, FAMILIES[proj])
        row = {"project": proj, "dbname": db, "language_code": code, "iso639_3": S.to_iso639_3(code or ""), "closed": db in closed,
               "not_a_language_edition": db in not_language}
        if row["closed"] or row["not_a_language_edition"]:
            sites.append(row)
            continue
        url, key = STATS_URL.format(db=db), f"https://dumps.wikimedia.org/{db}/"
        try:
            status, body, headers = get(url, S.UA)
            row.update({"status": status, "sha256": hashlib.sha256(body).hexdigest(), "data_file_last_modified": headers.get("last-modified"),
                        "articles": parse_site_stats(gzip.decompress(body).decode("utf-8", "replace"))})
            (rawdir / "site_stats").mkdir(parents=True, exist_ok=True)
            (rawdir / "site_stats" / f"{db}.sql.gz").write_bytes(body)
            in_a_row = 0
        except urllib.error.HTTPError as ex:                     # 404: this edition has no data file; recorded, not guessed
            row.update({"status": ex.code, "articles": None, "retry_after": ex.headers.get("Retry-After") if ex.headers else None})
            in_a_row = 0 if ex.code == 404 else in_a_row + 1
        except Exception as ex:                                  # recorded, never silently ignored
            row.update({"status": None, "articles": None, "error": str(ex)[:400]})
            in_a_row += 1
        if row.get("status") != 200:
            print(f"  {db}: status {row.get('status')} {row.get('error', '')}", flush=True)
        if row.get("status") in ASKED_TO_SLOW_DOWN or in_a_row >= MAX_FAILURES_IN_A_ROW:
            write(out / "datafiles_stopped.json", {"stopped_at": db, "number_in_the_list": i + 1, "of": len(todo), "status": row.get("status"), "error": row.get("error"),
                                                   "retry_after": row.get("retry_after"), "failures_in_a_row": in_a_row, "utc": now(),
                                                   "editions_read": len(counts), "why": "the site asked for fewer requests, or did not answer several times in a row"})
            write(out / "datafiles_sites_until_the_stop.json", sites + [row])
            print("stopped: see datafiles_stopped.json", flush=True)
            return 5                                             # an incomplete reading makes no table for the analysis
        row["retrieved_utc"] = now()
        sites.append(row)
        if row["iso639_3"] is None:
            unmapped.append(code or db)
        else:
            recs.append({"source": proj, "language": row["iso639_3"], "field": "all" if proj != "wiktionary" else "0231",
                         "levels": S.WIKI_LEVELS[proj], "kind": S.WIKI_KIND[proj], "count": None, "url": key})
            if row.get("articles") is not None:
                counts[key] = row["articles"]
        if (i + 1) % 100 == 0:
            print(f"  {i + 1} of {len(todo)} editions", flush=True)
        time.sleep(delay)
    write(out / "datafiles_sites.json", sites)
    write(out / "datafiles_records_before_threshold.json", {"records": recs, "unmapped_codes": sorted(set(unmapped))})
    write(out / "datafiles_article_counts.json", counts)
    read = [s for s in sites if not s["closed"] and not s["not_a_language_edition"]]
    summary = {"editions_listed": len(todo), "closed": sum(s["closed"] for s in sites),
               "special_private_or_fishbowl": sum(s["not_a_language_edition"] and not s["closed"] for s in sites), "data_file_asked_for": len(read),
               "with_an_article_count": sum(1 for s in read if s.get("articles") is not None),
               "without_a_data_file_or_count": sum(1 for s in read if s.get("articles") is None),
               "unmapped_language_codes": sorted(set(unmapped)), "pause_seconds": delay, "finished_utc": now()}
    write(out / "datafiles_summary.json", summary)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["robots", "derive", "datafiles"])
    ap.add_argument("--frozen", required=True, type=Path, help="checkout of the registered commit")
    ap.add_argument("--out", required=True, type=Path, help="folder for the tables")
    ap.add_argument("--raw", type=Path, help="folder for raw downloads of the data files (not committed)")
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    if a.step == "robots":
        sys.exit(robots(a.frozen, a.out))
    if a.step == "derive":
        sys.exit(derive(a.frozen, a.out))
    sys.exit(datafiles(a.frozen, a.out, a.raw or (a.out / "_raw")))
