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
import re
import sys
import time
import urllib.error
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
                    import urllib.request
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


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stage", choices=["robots", "index"])
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)
    sys.exit(robots(a.out) if a.stage == "robots" else index(a.out, a.out / "robots.json"))
