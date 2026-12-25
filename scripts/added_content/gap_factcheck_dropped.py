# Vidya Open: which facts of the gap fact check had a live search that failed? (decision D69, addendum 21)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The frozen verifier asks NASA and MedlinePlus over the web and counts a failed search as "0 documents" without an
error. It caches every answer it receives (data/_cache/verify3, one file per URL) and caches nothing when a request
fails. This script builds, with the verifier's own functions, the search URL of every stored fact and looks for its
cached answer, written at most 24 hours before the fact was checked (the verifier's reuse limit) and at most 2 minutes
after. A fact without such an answer had a failed request. An answer that does not have the shape of a search result
(MedlinePlus: an nlmSearchResult with a count; NASA: a JSON list) counts as no answer. For NASA it also looks for the cached
pages of the first two hits. It changes nothing.

Usage: python3 scripts/added_content/gap_factcheck_dropped.py [planted] [OUT.json]
       (prints counts; OUT.json gets the fact ids; with the word planted it tests the sample of planted false facts)
"""
from __future__ import annotations

import calendar
import json
import sys
import time
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from vidya import verify3 as V  # noqa: E402
from vidya.provenance import sha256_bytes  # noqa: E402

OUT = ROOT / "runs" / "verify3_gaps"


def cfile(url: str) -> Path:
    return V.CACHE / (sha256_bytes(url.encode())[:24] + ".bin")


def answered(url: str, t: float) -> bool:
    f = cfile(url)
    return f.exists() and t - 24 * 3600 <= f.stat().st_mtime <= t + 120


def medline_result(url: str) -> bool:
    """The stored answer has the shape of a MedlinePlus search result, not of some other page (for example a notice to slow down)."""
    b = cfile(url).read_bytes()
    return b"<nlmSearchResult" in b and b"<count>" in b


def main(argv):
    which = "planted" if "planted" in argv else "real"
    argv = [a for a in argv if a != "planted"]
    last = {}                                   # one row per fact: the last one stored, in the order verify_gaps.py reads the files
    for f in sorted(OUT.glob(f"partial_{which}*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            try:
                o = json.loads(l)
            except ValueError:
                continue
            last[o["fact_id"]] = o
    rows = list(last.values())
    bad = {"medlineplus": [], "nasa_search": [], "nasa_page": []}
    for o in rows:
        fact, key, _ = V.parse_fact(o["raw"])
        q = urllib.parse.quote(V.query_for(fact, key))
        t = calendar.timegm(time.strptime(o["checked_utc"], "%Y-%m-%dT%H:%M:%SZ"))
        m = f"https://wsearch.nlm.nih.gov/ws/query?db=healthTopics&term={q}&retmax=3"
        if not answered(m, t) or not medline_result(m):
            bad["medlineplus"].append(o["fact_id"])
        u = f"https://science.nasa.gov/wp-json/wp/v2/search?search={q}&per_page=2"
        if not answered(u, t):
            bad["nasa_search"].append(o["fact_id"])
            continue
        try:
            hits = json.loads(cfile(u).read_bytes())
        except ValueError:
            hits = None
        if not isinstance(hits, list):                  # not a list of hits: not a search result
            bad["nasa_search"].append(o["fact_id"])
            continue
        hits = hits[:2]
        if any(not cfile(h["url"]).exists() for h in hits):
            bad["nasa_page"].append(o["fact_id"])
    print(json.dumps({"set": which, "facts": len(rows), **{k: len(v) for k, v in bad.items()}}))
    if argv:
        Path(argv[0]).write_text(json.dumps(bad), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1:])
