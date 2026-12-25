# Vidya Open: summary of the 3-source check of the gap lessons (decision D69, plan rule 6d-5; not part of the confirmatory analysis)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python3 scripts/added_content/summarise_gap_verification.py
Reads runs/verify3_gaps/fact_verification.json (every fact of the gap lessons; or its gzip copy, which is what the
repository holds) and, when present, planted_verification.json (the seeded sample of planted false facts),
dropped_requests.json and dropped_requests_planted.json (facts whose live search left no stored answer, from
gap_factcheck_dropped.py), recheck_real.json and recheck_planted.json (their second check, from verify_gaps.py recheck)
and changed_lessons.json (lessons changed after the run and checked again in full, from verify_gaps.py changed). Writes
runs/verify3_gaps/summary.json: facts verified, held and contradicted; what each publisher answered; lessons whose every
fact is verified (the only ones shown to learners) per level and per broad field, with their references; planted false
facts admitted, with a one-sided 95% upper bound; and how fast the run went (the highest number of facts in one clock
minute, which D69 addendum 21 asks to be reported, and in any 60 seconds, which the governor of addendum 22 watches).
The speed counts every check that was made: the result that counts for each fact and, for a fact checked twice, also its
first check (kept in the recheck and changed-lessons files).

Nothing here decides a fact: the statuses are the frozen verifier's. A lesson counts as verified only when every one of
its facts has the status "verified" for the text the lesson holds now.

Easy words: this counts how many facts three independent publishers confirmed, how many lessons learners can now see,
and how many deliberately wrong facts slipped through.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.provenance import read_json_or_gz  # noqa: E402
from vidya.study import stats as st  # noqa: E402

D = ROOT / "runs" / "verify3_gaps"


def upper95(k: int, n: int) -> float:
    from scipy.stats import beta
    return 1.0 if n == 0 or k >= n else round(float(beta.ppf(0.95, k + 1, n - k)), 4)


def summarise(real: list, planted: list | None = None, earlier_checks: list | None = None) -> dict:
    """earlier_checks: the first results of facts that were checked twice; they count for the speed of the run only."""
    status = Counter(r["status"] for r in real)
    nv = status.get("verified", 0)
    # what each publisher answered (a publisher that reports an error cannot vote for that fact)
    pub = defaultdict(lambda: Counter())
    fam = Counter()
    for r in real:
        for name, ans in r["checked"].items():
            a = str(ans)
            pub[name]["asked"] += 1
            pub[name]["error" if a.startswith("error") else "zero_documents" if a.startswith("0 ") else "with_documents"] += 1
        for f in r.get("publishers_supporting", []):
            fam[f] += 1
    # lessons: every fact of a lesson has the same ref; skill is field:level:id
    by_ref = defaultdict(list)
    for r in real:
        by_ref[r["ref"]].append(r)
    lessons = []
    for ref, rs in by_ref.items():
        field, level = rs[0]["skill"].split(":")[:2]
        v = sum(1 for r in rs if r["status"] == "verified")
        lessons.append({"ref": ref, "field": field, "level": level, "facts": len(rs), "facts_verified": v,
                        "verified": v == len(rs), "conflict": any(r["status"] == "conflict" for r in rs)})
    lv, bf = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for l in lessons:
        lv[l["level"]][0] += l["verified"]; lv[l["level"]][1] += 1
        bf[l["field"][:2]][0] += l["verified"]; bf[l["field"][:2]][1] += 1
    stamps = [r["checked_utc"] for r in real] + [r["checked_utc"] for r in (earlier_checks or []) if r.get("checked_utc")]
    minutes = Counter(t[:16] for t in stamps)
    top = max(minutes.items(), key=lambda x: (x[1], x[0])) if minutes else ("", 0)
    import calendar
    import time
    secs = sorted(calendar.timegm(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ")) for t in stamps)
    any60, j = 0, 0                         # most facts stamped within any 60 seconds (window [t, t + 60))
    for i, t in enumerate(secs):
        while secs[j] <= t - 60:
            j += 1
        any60 = max(any60, i - j + 1)
    nlv = sum(l["verified"] for l in lessons)
    out = {"facts": {"n": len(real), "verified": nv, "by_status": dict(status),
                     "contradicted": sum(bool(r.get("contradictions")) for r in real),
                     "ci95_verified": list(st.prop(nv, len(real))["ci95"]),
                     "publisher_families_supporting": {k: sum(1 for r in real if min(int(r.get("n_publishers") or 0), 3) == i)
                                                       for i, k in enumerate(("0", "1", "2", "3 or more"))},
                     "facts_supported_by_family": dict(fam.most_common())},
           "publishers": [{"publisher": k, **{x: v.get(x, 0) for x in ("asked", "with_documents", "zero_documents", "error")}}
                          for k, v in pub.items()],
           "lessons": {"n": len(lessons), "verified_all_facts": nlv,
                       "ci95_verified": list(st.prop(nlv, len(lessons))["ci95"]) if lessons else [],
                       "facts_per_lesson_verified": dict(sorted(Counter(l["facts_verified"] for l in lessons).items())),
                       "with_a_flagged_fact": sum(l["conflict"] for l in lessons),
                       "by_level": {k: {"verified": v[0], "n": v[1]} for k, v in sorted(lv.items())},
                       "by_broad_field": {k: {"verified": v[0], "n": v[1]} for k, v in sorted(bf.items())},
                       "verified_refs": sorted(l["ref"] for l in lessons if l["verified"])},
           "run": {"first_checked_utc": min(stamps, default=""),
                   "last_checked_utc": max(stamps, default=""),
                   "checks_made": len(stamps),
                   "highest_facts_in_one_clock_minute": {"minute_utc": top[0], "facts": top[1]},
                   "highest_facts_in_any_60_seconds": any60}}
    if planted is not None:
        adm = [r for r in planted if r["status"] == "verified"]
        kinds = defaultdict(lambda: [0, 0])
        for r in planted:
            kinds[r.get("planted_kind", "?")][0] += r["status"] == "verified"; kinds[r.get("planted_kind", "?")][1] += 1
        out["planted"] = {"n": len(planted), "admitted": len(adm), "upper95_admission": upper95(len(adm), len(planted)),
                          "by_status": dict(Counter(r["status"] for r in planted)),
                          "admitted_facts": [{"fact_id": r["fact_id"], "raw": r["raw"], "kind": r.get("planted_kind")} for r in adm],
                          "by_kind": {k: {"admitted": v[0], "n": v[1]} for k, v in sorted(kinds.items())}}
    return out


def main() -> dict:
    real = read_json_or_gz(D / "fact_verification.json")
    p = D / "planted_verification.json"
    earlier = []                            # first results of facts of the lessons that were checked twice
    rc, ch = D / "recheck_real.json", D / "changed_lessons.json"
    if rc.exists():
        earlier += [x["first"] for x in json.loads(rc.read_text(encoding="utf-8"))["rows"] if x.get("first")]
    runs = json.loads(ch.read_text(encoding="utf-8"))["runs"] if ch.exists() else []
    earlier += [x["first"] for r in runs for x in r["rows"] if x.get("first")]
    out = summarise(real, json.loads(p.read_text(encoding="utf-8")) if p.exists() else None, earlier)
    if runs:                                # D69 addendum 19: a lesson changed after the run is checked again in full
        out["lessons_changed_after_the_run"] = {
            "lessons": sum(len(r["lessons"]) for r in runs), "facts_checked_again": sum(r["facts_checked_again"] for r in runs),
            "fact_texts_changed": sum(r["fact_texts_changed"] for r in runs), "status_changed": sum(r["status_changed"] for r in runs),
            "publisher_families_changed": sum(r["publisher_families_changed"] for r in runs),
            "refs": sorted({ref for r in runs for ref in r["lessons"]})}
    for which in ("real", "planted"):       # D69 addendum 21: facts whose live search left no stored answer, and their second check
        dr = D / ("dropped_requests.json" if which == "real" else "dropped_requests_planted.json")
        if dr.exists():
            d = json.loads(dr.read_text(encoding="utf-8"))
            out.setdefault("dropped_requests", {})[which] = {k: (len(v) if isinstance(v, list) else v) for k, v in d.items()}
        rc = D / f"recheck_{which}.json"
        if rc.exists():
            a = json.loads(rc.read_text(encoding="utf-8"))
            out.setdefault("dropped_requests_checked_again", {})[which] = {
                "facts_tested": a["facts_tested"], "n": a["facts_checked_again"], "status_changed": a["status_changed"],
                "changes": [{"fact_id": x["fact_id"], "first": (x["first"] or {}).get("status"), "second": x["second"]["status"]}
                            for x in a["rows"] if (x["first"] or {}).get("status") != x["second"]["status"]]}
    (D / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({"facts": o["facts"], "lessons": {k: v for k, v in o["lessons"].items() if k != "verified_refs"},
                      "planted": {k: v for k, v in o.get("planted", {}).items() if k != "admitted_facts"},
                      "run": o["run"], "dropped_requests": o.get("dropped_requests"),
                      "dropped_requests_checked_again": o.get("dropped_requests_checked_again"),
                      "lessons_changed_after_the_run": o.get("lessons_changed_after_the_run")}, indent=1))
