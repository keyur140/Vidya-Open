# Vidya Open: OpenStax open textbooks (Rice University, CC BY 4.0) from the public GitHub source files
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Downloads book modules once into data/_cache/openstax/<slug>.json (never bundled into lesson packs:
packs store only a reference + SHA-256 of the supporting sentence)."""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from ..provenance import ROOT, sha256_bytes

RAW = "https://raw.githubusercontent.com/openstax/{repo}/main/{path}"
CACHE = ROOT / "data" / "_cache" / "openstax"
UA = "VidyaOpen/0.1 (open-science research; ORCID 0009-0008-5261-043X)"
BOOKS = {  # repo -> slugs used for verification
    "osbooks-biology-bundle": ["concepts-biology", "biology-2e"],
    "osbooks-chemistry-bundle": ["chemistry-2e"],
    "osbooks-physics": ["physics"],
    "osbooks-astronomy": ["astronomy-2e"],
    "osbooks-anatomy-physiology": ["anatomy-and-physiology-2e"],
    "osbooks-microbiology": ["microbiology"],
    "osbooks-us-history": ["us-history"],
    "osbooks-world-history": ["world-history-volume-1", "world-history-volume-2"],
    "osbooks-american-government": ["american-government-4e"],
    "osbooks-introduction-political-science": ["introduction-political-science"],
    "osbooks-writing-guide": ["writing-guide"],
    "osbooks-principles-economics-bundle": ["principles-economics-3e", "principles-microeconomics-3e", "principles-macroeconomics-3e"],
    "osbooks-principles-finance": ["principles-finance-2e"],
    "osbooks-introduction-python-programming": ["introduction-python-programming"],
    "osbooks-workplace-software-skills": ["workplace-software-skills"],
    "osbooks-introduction-anthropology": ["introduction-anthropology"],
    "osbooks-introduction-philosophy": ["introduction-philosophy-2e"],
    "osbooks-psychology": ["psychology-2e"],
    "osbooks-college-success": ["college-success-2e"],
    "osbooks-prealgebra-bundle": ["healthcare-foundations", "prealgebra-2e", "elementary-algebra-2e", "intermediate-algebra-2e"],
    # added 2026-11-12 (decision D21): more open textbooks, same publisher family (Rice University)
    "osbooks-college-algebra-bundle": ["college-algebra-2e", "algebra-and-trigonometry-2e", "precalculus-2e"],
    "osbooks-calculus-bundle": ["calculus-volume-1", "calculus-volume-2", "calculus-volume-3"],
    "osbooks-introductory-statistics-bundle": ["introductory-statistics-2e", "introductory-business-statistics-2e"],
    "osbooks-statistics": ["statistics"],
    "osbooks-contemporary-math": ["contemporary-mathematics"],
    "osbooks-principles-data-science": ["principles-data-science"],
    "osbooks-introduction-sociology": ["introduction-sociology-3e"],
    "osbooks-principles-accounting-bundle": ["principles-financial-accounting", "principles-managerial-accounting"],
    "osbooks-principles-marketing": ["principles-marketing"],
    "osbooks-entrepreneurship": ["entrepreneurship"],
    "osbooks-business-ethics": ["business-ethics"],
    "osbooks-lifespan-development": ["lifespan-development"],
    "osbooks-university-physics-bundle": ["university-physics-volume-1", "university-physics-volume-2", "university-physics-volume-3"],
    "osbooks-organic-chemistry": ["organic-chemistry"],
    "osbooks-chemistry-bundle-af": ["chemistry-atoms-first-2e"],
    "osbooks-introduction-intellectual-property": ["introduction-intellectual-property"],
}
REPO_ALIAS = {"osbooks-chemistry-bundle-af": "osbooks-chemistry-bundle"}


def get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def cnxml_text(x: str) -> tuple[str, str]:
    title = re.search(r"<title>(.*?)</title>", x, re.S)
    body = re.sub(r"<(m:math|math)\b.*?</\1>", " ", x, flags=re.S)
    body = re.sub(r"<(figure|media|image)\b.*?</\1>", " ", body, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    body = html.unescape(re.sub(r"\s+", " ", body)).strip()
    return (html.unescape(title.group(1)).strip() if title else ""), body


def fetch_book(repo: str, slug: str) -> dict:
    out = CACHE / f"{slug}.json"
    if out.exists():
        return json.loads(out.read_text())
    coll = get(RAW.format(repo=repo, path=f"collections/{slug}.collection.xml")).decode()
    mods = list(dict.fromkeys(re.findall(r'document="(m\d+)"', coll)))

    def one(m):
        try:
            t, b = cnxml_text(get(RAW.format(repo=repo, path=f"modules/{m}/index.cnxml")).decode("utf-8", "replace"))
            return m, {"title": t, "text": b}
        except Exception as ex:
            return m, {"error": str(ex)}
    with ThreadPoolExecutor(12) as ex:
        data = dict(ex.map(one, mods))
    book = {"slug": slug, "repo": repo, "licence": "CC BY 4.0 (check per book)", "modules": data,
            "url": f"https://openstax.org/details/books/{slug}"}
    CACHE.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(book).encode()
    out.write_bytes(raw)
    return book


def fetch_all() -> dict:
    rep = {}
    for repo, slugs in BOOKS.items():
        for s in slugs:
            try:
                b = fetch_book(REPO_ALIAS.get(repo, repo), s)
                ok = sum("text" in v for v in b["modules"].values())
                rep[s] = {"modules": len(b["modules"]), "ok": ok, "sha256": sha256_bytes((CACHE / f"{s}.json").read_bytes())}
            except Exception as ex:
                rep[s] = {"error": str(ex)}
            print(s, rep[s].get("ok", rep[s].get("error")), flush=True, file=sys.stderr)
    return rep


if __name__ == "__main__":
    print(json.dumps(fetch_all(), indent=1))
