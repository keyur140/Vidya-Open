# Vidya Open: cross-check of Oak National Academy key points against OTHER publisher families (decision D36)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
Oak lessons are shown on Oak's authority (D36). This tool counts how many OTHER independent publisher families also
confirm each key point, using the same strict checker as everything else (verify3 v7: lexical guards + three NLI judges).

Rules
- Oak never confirms itself: every corpus in Oak's family ("UK public sector") is switched off for these checks, so a
  UK government page cannot count either. Only other families (Wikimedia, US Government, EU, Canada, OpenStax, ...) count.
- A lesson's count is the SMALLEST count over its key points (conservative: the label never claims more than its
  weakest key point). Each key point's own result is kept in the record.
- Staged and resumable: results are appended to runs/oak/crosscheck.jsonl; a key point already checked is skipped.
  Order: Key Stage 1, 2, 3, 4; within a stage maths, science, English, then the other subjects.
- Contradictions are recorded and the lesson is flagged for a teacher; Oak lessons are not hidden by this tool.

In plain words: for each Oak lesson, we ask other, unrelated publishers whether they say the same thing, and we write
down how many agree. Oak and other UK government sites are not allowed to vote.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from . import verify3 as V
from .provenance import sha256_bytes
from .sources3.corpora import FAMILY

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "runs" / "oak" / "crosscheck.jsonl"
OAK_FAMILY = "UK public sector"
SUBJECT_ORDER = ["oak-maths", "oak-science", "oak-english"]


def enabled() -> set[str]:
    local = {n for n in V.LOCAL_ORDER if FAMILY.get(n) != OAK_FAMILY}
    return local | {"openstax", "nasa", "medlineplus"}


def queue() -> list[dict]:
    rows = []
    for f in sorted((ROOT / "packs").glob("oak-*-ks*.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        course, ks = p["id"].rsplit("-ks", 1)
        rank = (int(ks), SUBJECT_ORDER.index(course) if course in SUBJECT_ORDER else len(SUBJECT_ORDER))
        for s in p["skills"]:
            for i, fact in enumerate(s["facts"]):
                rows.append({"pack": p["id"], "skill": s["id"], "i": i, "raw": fact, "fact_sha256": sha256_bytes(fact.encode()), "_rank": rank})
    rows.sort(key=lambda r: r["_rank"])
    return rows


def done() -> set[str]:
    if not OUT.exists():
        return set()
    return {json.loads(l)["fact_sha256"] for l in OUT.read_text(encoding="utf-8").split("\n") if l.strip()}


def run(limit: int | None = None) -> dict:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    seen, ena, ox = done(), enabled(), V.OpenStaxIndex()
    todo = [r for r in queue() if r["fact_sha256"] not in seen][: limit or None]
    print(f"oak crosscheck: {len(seen)} done, {len(todo)} to do now; families allowed exclude '{OAK_FAMILY}'", flush=True)
    with OUT.open("a", encoding="utf-8") as fh:
        for n, r in enumerate(todo, 1):
            res = V.verify_fact(r["raw"], ox, ena)
            fams = [f for f in res["publishers_supporting"] if f != OAK_FAMILY]
            fh.write(json.dumps({k: r[k] for k in ("pack", "skill", "i", "fact_sha256")} | {
                "other_families": fams, "n_other_families": len(fams), "contradictions": len(res["contradictions"]),
                "supports": [{k: s[k] for k in ("publisher", "family", "url", "window_sha256")} for s in res["supports"]],
                "checked_utc": res["checked_utc"], "checker": "verify3 v7"}, ensure_ascii=False) + "\n")
            fh.flush()
            if n % 20 == 0:
                print(f"  {n}/{len(todo)}", flush=True)
                if V.MATCH_MODE == "meaning":
                    from .nli import judge, judge2, judge3
                    judge().save(); judge2().save(); judge3().save()
    if V.MATCH_MODE == "meaning":
        from .nli import judge, judge2, judge3
        judge().save(); judge2().save(); judge3().save()
    return {"checked_now": len(todo), "total_done": len(done())}


def lesson_results() -> dict:
    """skill id -> {'other_families': min count, 'facts_checked', 'facts_total', 'contradictions'} (used by oak_courses)."""
    if not OUT.exists():
        return {}
    by = {}
    for l in OUT.read_text(encoding="utf-8").split("\n"):
        if l.strip():
            r = json.loads(l)
            by.setdefault(r["skill"], {})[r["i"]] = r
    return by


if __name__ == "__main__":
    print(run(int(sys.argv[1]) if len(sys.argv) > 1 else None))
