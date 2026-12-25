# Vidya Open: packs of the lessons written for open-curriculum topics after the registration freeze (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
# Content licence: CC BY-SA 4.0.
"""Builds the topic packs: packs/topics-<field>-<level>.json, one for each ISCED-F detailed field and level that has such
a lesson. The lessons come from scripts/added_content/gap_collect.py (drafts, corrections and moves, as recorded in
DECISIONS.md D69) and are passed in as rows; this module reads no draft file itself.

The rules are those of vidya/subjects/added.py (registered plan, section 6d-5; decision D45):
  * no pack of version 0.1.0 and no added pack (plusNN-en.json) is touched: these lessons live in packs of their own;
  * the frozen fact check is applied unchanged: a lesson is shown to learners only when every one of its facts has 3
    independent publisher families, or a named expert approved it; until then its status is "held" (reviewers can read it);
  * every lesson is logged with its fingerprint (data/topics/additions.json);
  * results on these lessons are reported apart and are never pooled with the confirmatory run.
A topic pack is not loaded when the app starts. The app lists it from the index and downloads it when it is opened, like an
England-curriculum course; its file name does not end in "-en", so nothing that handles the starter packs picks it up.
The exercises are derived exactly as in vidya/subjects/added.py (the same function).

Easy words: this turns the new lessons into files the app can open. One file for each subject and level, fetched only
when someone opens it. A lesson stays hidden from learners until three publishers confirm its facts."""
from __future__ import annotations

import json
import random
import zlib
from collections import defaultdict
from pathlib import Path

from .. import AUTHOR, MASTER_SEED
from ..apply_verification import _review_for, lesson_fingerprint, load_approvals
from ..provenance import ROOT, canonical_json, read_json_or_gz, sha256_bytes, write_json
from . import added

TOPICS_VERSION = "0.2.0"
VERIFY_FILE = ROOT / "runs" / "verify3_gaps" / "fact_verification.json"
LEVEL_NAMES = ["Early childhood", "Primary", "Lower secondary", "Upper secondary", "Post-secondary", "Short tertiary",
               "Bachelor's", "Master's", "Doctorate"]
RULE = "registered plan section 6d-5 (D45): reported separately, never pooled with the confirmatory run"


def pack_id(field: str, level: int) -> str:
    return f"topics-{field}-{level}"


def field_names() -> dict:
    rows = json.loads((ROOT / "data" / "taxonomy" / "isced_f_2013.json").read_text(encoding="utf-8"))
    return {r["detailed"]: r["detailed_name"] for r in rows}


def shown(s: dict) -> bool:
    """A learner may open this lesson: the fact check verified every fact, or a named expert approved its facts (plan 6d-5, D45)."""
    rv = s.get("review") or {}
    return (s.get("verification") or {}).get("status") == "verified" or bool(rv.get("facts") == "approved" and rv.get("reviewer"))


def order_key(r: dict) -> tuple:
    """The order of the request list (related topics stay together), then the lesson id."""
    return (str(r["rid"]), int(r["lesson"].get("topic") or 0), r["lesson"]["id"])


def load_verification(path: Path = VERIFY_FILE) -> dict:
    """The result of every fact, from the full file or from its gzip copy (the copy the repository holds)."""
    if not path.exists() and not path.with_name(path.name + ".gz").exists():
        return {}
    return {r["fact_id"]: r for r in read_json_or_gz(path) if not r["planted_false"]}


def attach_verification(rows: list[dict], skills: list[dict], res: dict, count: dict | None = None) -> None:
    """The rule of added.attach_verification(): "verified" only when every fact is verified by 3 publisher families and none
    contradicts it. A result counts only when its fact text equals the lesson's fact as it is now (no stale result).
    count, when given, receives how many facts had a result for this text, for another text, or none."""
    for r, s in zip(rows, skills):
        l = r["lesson"]
        got = []
        for k, f in enumerate(l["facts"]):
            x = res.get(f"{r['ref']}#f{k + 1}")
            got.append(x if x and x["raw"] == f else None)
            if count is not None:
                key = "checked_as_it_is_now" if got[-1] else "checked_with_another_text" if x else "not_checked"
                count[key] = count.get(key, 0) + 1
        if not any(got):
            continue                                            # not checked yet: stays "held" with the note of added._skill
        ok = all(x and x["status"] == "verified" for x in got)
        s["verification"] = {
            "status": "verified" if ok else "held", "n_facts": len(got),
            "n_verified": sum(1 for x in got if x and x["status"] == "verified"),
            "n_min_publishers": min((x["n_publishers"] for x in got if x), default=0),
            "independence_rule": "3 publisher families (strict, D14)",
            "checked_utc": max((x["checked_utc"] for x in got if x), default=None),
            "recheck": {"mode": "continuous", "safety_net_max_age_days": 30},
            "note": "Written after the registration freeze (plan 6d-5, D69); checked with the frozen verifier, reported apart from the confirmatory run.",
            "facts": [{"fact": x["fact"], "status": x["status"], "publishers": x["publishers_supporting"],
                       "evidence": [{"publisher": e["publisher"], "url": e["url"], "sentence_sha256": e["window_sha256"]} for e in x["supports"]]}
                      for x in got if x]}


def build(rows: list[dict], seed: int = MASTER_SEED, out_dir=None, provenance: dict | None = None, verification: dict | None = None,
          log_path: Path | None = None, only=None) -> dict:
    """rows: the output of gap_collect.collect() without the lessons that are set aside. Returns one entry per pack.
    only: pack ids to build (a test builds a few packs; the questions of a pack use terms of its whole broad field, so all
    rows are still passed in). With `only`, no log is written."""
    out_dir = Path(out_dir) if out_dir else ROOT / "packs"
    res = load_verification() if verification is None else verification
    names = field_names()
    ids = [r["lesson"]["id"] for r in rows]
    if len(ids) != len(set(ids)):
        raise SystemExit("topic lessons: a lesson id is used twice")
    by_box, by_broad = defaultdict(list), defaultdict(list)
    for r in rows:
        if r["lesson"]["level"] != r["level"]:
            raise SystemExit(f"{r['ref']}: the lesson's level differs from its box")
        by_box[(r["field"], r["level"])].append(r)
        by_broad[r["field"][:2]].append(r)
    # far pool for the glossary questions: every term of the same broad field, in a fixed order
    far = {bc: list(dict.fromkeys((g["term"], g["definition"]) for r in sorted(rs, key=order_key) for g in r["lesson"]["glossary"]))
           for bc, rs in by_broad.items()}
    out, log, count = {}, [], {"checked_as_it_is_now": 0, "checked_with_another_text": 0, "not_checked": 0}
    approvals = load_approvals()                                # reviews/approvals.json: approvals by named experts, each for one exact lesson text
    for (field, level) in sorted(by_box):
        mine = sorted(by_box[(field, level)], key=order_key)
        pid = pack_id(field, level)
        if only is not None and pid not in only:
            continue
        lessons = [{**r["lesson"], "field": field} for r in mine]
        rng = random.Random(seed ^ zlib.crc32(pid.encode()))
        skills = [added._skill(l, lessons, far[field[:2]], rng) for l in lessons]
        for r, s in zip(mine, skills):
            s["added"] = {"version": TOPICS_VERSION, "kind": "topic", "decision": "D69", "ref": r["ref"], "sources": list(r.get("sources") or [])}
            s["verification"]["note"] = "Written after the registration freeze (plan 6d-5, D69). Not yet through the 3-source check."
        attach_verification(mine, skills, res, count)
        # the second way of the rule: a named expert approved the lesson (never a lesson with a fact that a source contradicts)
        conflicts = {s["id"] for s in skills if any(f["status"] == "conflict" for f in s["verification"].get("facts") or [])}
        for s in skills:
            rv = _review_for({"id": pid}, s, approvals, conflicts)
            if rv:
                s["review"] = rv
        facts = [{"id": f"{l['id']}#f{k + 1}", "skill": l["id"], "text": added.clean(f)} for l in lessons for k, f in enumerate(l["facts"])]
        g = added.gates(lessons, skills)
        if not all(g.values()):
            raise SystemExit(f"{pid}: gates failed {g}")
        content = {"skills": skills, "facts": facts}
        nv = sum(s["verification"]["status"] == "verified" for s in skills)
        ns = sum(shown(s) for s in skills)
        pack = {"format": "vidya-pack/1", "id": pid, "title": f"{names[field]}: topic lessons, {LEVEL_NAMES[level]}", "language": "eng",
                "direction": "ltr", "isced_fields": [field], "isced_levels": [level], "version": TOPICS_VERSION, "licence": "CC BY-SA 4.0",
                "author": AUTHOR, "requires_verification": True,
                "added_after_freeze": {"rule": RULE, **(provenance or {})},
                "topics": {"decision": "D69", "field": field, "field_name": names[field], "level": level, "lessons": len(skills), "lessons_verified": nv, "lessons_shown": ns},
                "stats": {"skills": len(skills), "items": sum(len(s["items"]) for s in skills), "facts": len(facts)},
                "content_sha256": sha256_bytes(canonical_json(content)), **content}
        write_json(out_dir / f"{pid}.json", pack, pretty=False)
        out[pid] = {"field": field, "level": level, "lessons": len(skills), "lessons_verified": nv, "lessons_shown": ns, "items": pack["stats"]["items"],
                    "facts": len(facts), "gates": g, "content_sha256": pack["content_sha256"]}
        log += [[pid, s["id"], r["ref"], lesson_fingerprint(s)] for r, s in zip(mine, skills)]
    if only is not None:
        return out
    write_json(Path(log_path) if log_path else ROOT / "data" / "topics" / "additions.json",
               {"version": TOPICS_VERSION, "rule": "plan section 6d-5 (D45)", "decision": "D69", **(provenance or {}),
                "lessons": len(log), "lessons_verified": sum(v["lessons_verified"] for v in out.values()),
                "lessons_shown": sum(v["lessons_shown"] for v in out.values()), "facts": count, "packs": out,
                "columns": ["pack", "lesson", "ref", "lesson_sha256"], "additions": log}, pretty=False)
    return out
