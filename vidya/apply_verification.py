# Vidya Open: attach 3-source verification results to the subject packs (learner gate)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""A lesson is shown to learners only if EVERY one of its facts is 'verified' (>= 3 independent publishers, no contradiction).
Packs carry only references (publisher, URL, SHA-256 of the supporting sentence), never copied source text."""
from __future__ import annotations

import json

from .provenance import ROOT, canonical_json, sha256_bytes, write_json


def lesson_fingerprint(skill: dict) -> str:
    """SHA-256 of what a reviewer reads: title, lesson text, facts and exercises (not the verification or review fields)."""
    keep = {k: skill.get(k) for k in ("id", "title", "body", "easy", "deep", "example", "facts", "glossary", "items", "story")}
    return sha256_bytes(canonical_json(keep))


def load_approvals() -> list[dict]:
    f = ROOT / "reviews" / "approvals.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def _review_for(pack: dict, skill: dict, approvals: list[dict], conflicts: set[str]) -> dict | None:
    """A named human approval, valid only for the exact text that was read. Never overrides a contradiction."""
    src = (pack.get("translation") or {}).get("source_pack")
    out = {}
    for a in approvals:
        if a.get("lesson") != skill["id"] or not a.get("reviewer") or not a.get("date"):
            continue
        if a.get("kind") == "facts" and a.get("pack") in (pack["id"], src) and skill["id"] not in conflicts:
            if a.get("pack") == pack["id"] and a.get("lesson_sha256") != lesson_fingerprint(skill):
                continue                                          # the text changed after the review
            out.update({"facts": "approved", "reviewer": a["reviewer"], "role": a.get("role", ""), "date": a["date"]})
        if a.get("kind") == "translation" and a.get("pack") == pack["id"] and a.get("lesson_sha256") == lesson_fingerprint(skill):
            out.update({"translation": "approved", "translation_reviewer": a["reviewer"], "translation_date": a["date"]})
    return out or None


def apply() -> dict:
    res = json.loads((ROOT / "runs" / "verify3" / "fact_verification.json").read_text())
    real = {r["fact_id"]: r for r in res if not r["planted_false"]}
    approvals = load_approvals()
    summary, english = {}, {}
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        pack = json.loads(f.read_text())
        if not pack.get("requires_verification"):
            continue
        shown = 0
        conflicts = set()
        for s in pack["skills"]:
            rows = [real.get(f"{s['id']}#f{k + 1}") for k in range(len(s["facts"]))]
            ok = all(r and r["status"] == "verified" for r in rows)
            if any(r and r["status"] == "conflict" for r in rows):
                conflicts.add(s["id"])
            s["verification"] = {
                "status": "verified" if ok else "held", "n_facts": len(rows),
                "n_verified": sum(1 for r in rows if r and r["status"] == "verified"),
                "n_min_publishers": min((r["n_publishers"] for r in rows if r), default=0),
                "independence_rule": "3 publisher families (strict, D14)",
                "checked_utc": max((r["checked_utc"] for r in rows if r), default=None), "recheck": {"mode": "continuous", "safety_net_max_age_days": 30},
                "facts": [{"fact": r["fact"], "status": r["status"], "publishers": r["publishers_supporting"],
                           "evidence": [{"publisher": e["publisher"], "url": e["url"], "sentence_sha256": e["window_sha256"]} for e in r["supports"]]}
                          for r in rows if r]}
            s.pop("review", None)
            rv = _review_for(pack, s, approvals, conflicts)
            if rv:
                s["review"] = rv
            shown += ok or bool(rv and rv.get("facts") == "approved")
        content = {"skills": pack["skills"], "facts": pack["facts"]}
        pack["content_sha256"] = sha256_bytes(canonical_json(content))
        write_json(f, pack, pretty=False)
        english[pack["id"]] = ({s["id"]: s["verification"] for s in pack["skills"]}, conflicts)
        summary[pack["id"]] = {"lessons": len(pack["skills"]), "lessons_verified_shown": shown,
                               "lessons_all_facts_verified": sum(s["verification"]["status"] == "verified" for s in pack["skills"]),
                               "lessons_expert_approved": sum(bool(s.get("review", {}).get("facts")) for s in pack["skills"])}
    # translated packs carry the verification of their English source (the facts are the same facts)
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith("-en.json") or f.name.endswith(".build_report.json"):
            continue
        pack = json.loads(f.read_text(encoding="utf-8"))
        src = (pack.get("translation") or {}).get("source_pack")
        if src not in english:
            continue
        ver, conflicts = english[src]
        for s in pack["skills"]:
            if s["id"] in ver:
                s["verification"] = ver[s["id"]]
            s.pop("review", None)
            rv = _review_for(pack, s, approvals, conflicts)
            if rv:
                s["review"] = rv
                if rv.get("translation") == "approved":
                    s.setdefault("translation", {})["status"] = "reviewed"
        pack["content_sha256"] = sha256_bytes(canonical_json({"skills": pack["skills"], "facts": pack["facts"]}))
        write_json(f, pack, pretty=False)
    return summary


if __name__ == "__main__":
    import sys
    if "--fingerprints" in sys.argv:
        for f in sorted((ROOT / "packs").glob("*.json")):
            if not f.name.endswith(".build_report.json"):
                pk = json.loads(f.read_text(encoding="utf-8"))
                for s in pk["skills"]:
                    print(pk["id"], s["id"], lesson_fingerprint(s))
    else:
        print(json.dumps(apply(), indent=1))
