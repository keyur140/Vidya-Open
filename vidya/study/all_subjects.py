# Vidya Open: exploratory run across ALL subject packs (verification, verifier gate, search, readability, journeys)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""EXPLORATORY / DEVELOPMENT. No humans involved."""
from __future__ import annotations

import json
from collections import Counter, defaultdict

import numpy as np

from ..provenance import ROOT
from . import exploratory, stats as st, tutor_eval


def packs():
    return [json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "packs").glob("*-en.json"))]


def verification_summary() -> dict:
    f = ROOT / "runs" / "verify3" / "fact_verification.json"
    if not f.exists():
        return {"status": "not run"}
    res = json.loads(f.read_text())
    real = [r for r in res if not r["planted_false"]]
    false = [r for r in res if r["planted_false"]]
    by_pack = defaultdict(list)
    for r in real:
        by_pack[r["pack"]].append(r)
    pub_support = Counter(p for r in real for p in r["publishers_supporting"])
    dist = Counter(r["n_publishers"] for r in real)
    out = {
        "facts_checked": len(real), "planted_false_checked": len(false),
        "facts_verified_3plus": st.prop(sum(r["status"] == "verified" for r in real), len(real)),
        "facts_with_conflict": st.prop(sum(r["status"] == "conflict" for r in real), len(real)),
        "planted_false_verified": st.prop(sum(r["status"] == "verified" for r in false), len(false)),
        "planted_false_any_support": st.prop(sum(r["n_publishers"] > 0 for r in false), len(false)),
        "publisher_count_distribution": {str(k): dist.get(k, 0) for k in range(0, 6)},
        "support_rate_by_publisher": {p: st.prop(n, len(real)) for p, n in pub_support.most_common()},
        # A publisher counts as "asked" for a fact only if it answered (no error, not skipped). Wikipedia is asked only when decisive.
        "asked_by_publisher": {p: {"asked": sum(1 for r in real if str(r["checked"].get(p, "")).endswith("documents")),
                                   "supported": sum(1 for r in real if any(x["publisher"] == p for x in r["supports"])),
                                   "errors": sum(1 for r in real if str(r["checked"].get(p, "")).startswith("error")),
                                   "not_asked": sum(1 for r in real if str(r["checked"].get(p, "")).startswith("not asked"))}
                               for p in sorted({p for r in real for p in r["checked"]})},
        "facts_with_1plus_publisher": st.prop(sum(r["n_publishers"] >= 1 for r in real), len(real)),
        "planted_false_by_kind": {k: {"n": sum(1 for r in false if r.get("planted_kind", "curated swap or number change") == k),
                                      "verified": sum(1 for r in false if r.get("planted_kind", "curated swap or number change") == k and r["status"] == "verified"),
                                      "any_support": sum(1 for r in false if r.get("planted_kind", "curated swap or number change") == k and r["n_publishers"] > 0)}
                                  for k in sorted({r.get("planted_kind", "curated swap or number change") for r in false})},
        "facts_with_any_lookup_error": sum(1 for r in real if any(str(v).startswith("error") for v in r["checked"].values())),
        "by_pack": {k: {"facts": len(v), "verified": sum(r["status"] == "verified" for r in v),
                        "two_or_more": sum(r["n_publishers"] >= 2 for r in v), "conflict": sum(r["status"] == "conflict" for r in v)}
                    for k, v in sorted(by_pack.items())},
        "checked_utc_range": [min(r["checked_utc"] for r in res), max(r["checked_utc"] for r in res)],
        "examples_verified": [{"fact": r["fact"], "publishers": r["publishers_supporting"]} for r in real if r["status"] == "verified"][:12],
        "examples_held": [{"fact": r["fact"], "publishers": r["publishers_supporting"]} for r in real if r["status"] == "held"][:12],
        "false_examples": [{"fact": r["fact"], "status": r["status"], "publishers": r["publishers_supporting"]} for r in false][:10],
    }
    return out


def run() -> dict:
    P = packs()
    gate, retr, read, journey = {}, {}, {}, {}
    for p in P:
        g = tutor_eval.gate_test(p)
        gate[p["id"]] = {"detect": g["H3_detection"], "false_reject": g["H4_false_rejection"], "n_cases": g["n_cases"]}
        retr[p["id"]] = tutor_eval.retrieval_test(p)
        e2 = exploratory.e2_readability(p)
        read[p["id"]] = {"too_hard": e2["lessons_more_than_2_grades_above_age"], "median_grade": float(np.median([r["fk_grade"] for r in e2["rows"]])),
                         "rows": e2["rows"]}
        j = exploratory.e3_journey(n_learners=400, pack=p)
        journey[p["id"]] = {"lessons": j["lessons"], "median_total": j["median_total_questions_whole_course"],
                            "all_mastered": j["share_learners_mastering_every_lesson"], "false_after_review": j["false_mastery_overall_after_review"]}
    tot = lambda key, sub: (sum(v[key]["k"] for v in sub.values()), sum(v[key]["n"] for v in sub.values()))
    dk, dn = tot("detect", gate)
    fk, fn = tot("false_reject", gate)
    return {"status": "EXPLORATORY (all subjects, before OSF freeze)",
            "packs": {p["id"]: {"title": p["title"], "lessons": len(p["skills"]), "items": p["stats"]["items"], "facts": p["stats"]["facts"],
                                "levels": p["isced_levels"], "requires_verification": bool(p.get("requires_verification")),
                                "lessons_shown": sum(1 for s in p["skills"] if not p.get("requires_verification") or s.get("verification", {}).get("status") == "verified")}
                      for p in P},
            "verifier_gate_all": {"detect": st.prop(dk, dn), "false_reject": st.prop(fk, fn), "by_pack": gate},
            "retrieval": retr, "readability": {k: {kk: vv for kk, vv in v.items() if kk != "rows"} for k, v in read.items()},
            "readability_rows": [r for v in read.values() for r in v["rows"]],
            "journeys": journey, "verification": verification_summary()}
