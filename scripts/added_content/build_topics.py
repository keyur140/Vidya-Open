# Vidya Open: build the packs of the lessons written for open-curriculum topics, then the app copy (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage:
  python3 scripts/added_content/build_topics.py            packs/topics-<field>-<level>.json, data/topics/additions.json, then the app
  python3 scripts/added_content/build_topics.py --no-app   the packs and the log only
  python3 scripts/added_content/build_topics.py --check    build again in a temporary folder and compare with packs/ (writes nothing)

The lessons are the list that gap_collect.py checks as a whole and that the fact check read: it is put together from the
stored drafts, corrections and moves with gap_collect.collect(), and when the file of that list
(scripts/added_content/runs/gaps/all_gap_lessons.jsonl, not kept in the repository) is there, the two must be equal.
Lessons named in runs/gaps/set_aside.json are left out. The fact-check results (runs/verify3_gaps/fact_verification.json) are attached by vidya/subjects/topics.py: a
result counts only for a fact whose text is the text that was checked. The log (data/topics/additions.json) says how many
facts that is, and gives the fingerprint of the lesson list beside the one the fact check recorded in its manifest.

Easy words: this makes the files of the new lessons for the app. It takes exactly the lessons that were read, corrected
and fact-checked, and nothing else."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))
os.chdir(ROOT)

GAPS = HERE / "runs" / "gaps"
LIST = GAPS / "all_gap_lessons.jsonl"
MANIFEST = ROOT / "runs" / "verify3_gaps" / "manifest_real.json"
DATE = "2026-12-25"                                              # the day the packs were first built (kept fixed: a rebuild gives the same bytes)


def lesson_rows() -> tuple[list[dict], str]:
    """The lesson list, put together from the stored drafts, corrections and moves, and its fingerprint (sha256 of the lines
    as gap_collect.py writes them). When the list file is there it must be the same list, or it is out of date."""
    import gap_collect
    rows = gap_collect.collect()
    sha = hashlib.sha256("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode("utf-8")).hexdigest()
    if LIST.exists() and hashlib.sha256(LIST.read_bytes()).hexdigest() != sha:
        raise SystemExit("all_gap_lessons.jsonl is older than the stored corrections: run scripts/added_content/gap_collect.py first")
    return rows, sha


def set_aside() -> set:
    f = GAPS / "set_aside.json"
    return {x if isinstance(x, str) else x["ref"] for x in json.loads(f.read_text(encoding="utf-8"))["lessons"]} if f.exists() else set()


def provenance(rows: list[dict], kept: list[dict], sha: str) -> dict:
    by = Counter(r["writer"] for r in kept)
    prov = {
        "date": DATE,
        "drafting": "claude-opus-5-5 through the Message Batches API on the author's laptop (two rounds) and writer runs of the "
                    "cloud session; the model names of every step are recorded in DECISIONS.md, decision D69",
        "lessons_by_writer": {k: by[k] for k in sorted(by)},
        "lesson_list": "scripts/added_content/runs/gaps/all_gap_lessons.jsonl (built by scripts/added_content/gap_collect.py)",
        "lesson_list_sha256": sha,
        "lessons_set_aside": len(rows) - len(kept),
        "review": "every lesson was read blind at least once and the findings were corrected; sample audit 795 failed and is kept "
                  "in the record; sample audit 796 passed with 0 serious and 92 minor findings in 689 lessons, and the minor ones "
                  "were corrected; every accepted answer was read by two readers (DECISIONS.md D69, BENCHMARKS.md)",
        "fact_check": "runs/verify3_gaps (frozen verifier, registered settings; D69 addenda 19 to 22)",
    }
    if MANIFEST.exists():                                        # a lesson may be corrected after the fact check read the list; a result then counts
        checked = json.loads(MANIFEST.read_text(encoding="utf-8"))["inputs"]["lessons"]["sha256"]   # only for a fact whose text is unchanged
        prov["fact_check_read_lesson_list_sha256"] = checked    # (vidya/subjects/topics.py; the counts are in "facts" of the log)
        prov["lesson_list_equals_fact_check_input"] = checked == sha
    return prov


def build(out_dir=None, log_path=None, only=None) -> dict:
    from vidya.subjects import topics
    rows, sha = lesson_rows()
    aside = set_aside()
    kept = [r for r in rows if r["ref"] not in aside]
    return topics.build(kept, out_dir=out_dir, log_path=log_path, provenance=provenance(rows, kept, sha), only=only)


def check() -> int:
    """Build everything again in a temporary folder and compare each file with packs/ and the log with data/topics/."""
    with tempfile.TemporaryDirectory() as tmp:
        out = build(out_dir=tmp, log_path=Path(tmp) / "additions.log.json")
        sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()   # noqa: E731
        bad = [pid for pid in out if not (ROOT / "packs" / f"{pid}.json").exists() or sha(Path(tmp) / f"{pid}.json") != sha(ROOT / "packs" / f"{pid}.json")]
        extra = sorted(p.stem for p in (ROOT / "packs").glob("topics-*.json") if p.stem not in out)
        log = (ROOT / "data" / "topics" / "additions.json")
        log_same = log.exists() and sha(log) == sha(Path(tmp) / "additions.log.json")
    print(json.dumps({"packs": len(out), "lessons": sum(v["lessons"] for v in out.values()),
                      "lessons_verified": sum(v["lessons_verified"] for v in out.values()),
                      "packs_that_differ": bad, "packs_not_in_the_list": extra, "log_equal": log_same}))
    return 0 if not bad and not extra and log_same else 1


def main() -> None:
    if "--check" in sys.argv[1:]:
        sys.exit(check())
    for old in sorted((ROOT / "packs").glob("topics-*.json")):   # a box that lost its last lesson must not leave a pack behind
        old.unlink()
    out = build()
    print(json.dumps({"packs": len(out), "lessons": sum(v["lessons"] for v in out.values()),
                      "lessons_verified": sum(v["lessons_verified"] for v in out.values()),
                      "items": sum(v["items"] for v in out.values()), "facts": sum(v["facts"] for v in out.values())}))
    if "--no-app" not in sys.argv[1:]:
        from vidya import build_app
        build_app.build()


if __name__ == "__main__":
    main()
