# Vidya Open: turn the finished confirmatory fact-check run into the registered decisions (written before any result exists)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python3 scripts/confirmatory/analyse_run.py
Reads   runs/confirmatory/study4/partial.jsonl   (Study 4: true facts and planted false facts, seed 20261115)
        runs/external/summary_sealed.json        (plan 6d-4: sealed claims written by others)
Counts them and calls the frozen function vidya.study.confirmatory.analyse(), unchanged. Nothing is decided here.
  P1a = planted false facts verified, all planted facts of the run (deviation DEV-3: the registered result)
  P1b = sealed ARC false claims verified
  halueval, pubhealth = sealed false claims verified
  P2, H3, H5 are not part of this run and are passed as missing ("not run").
Also written, as said in DEV-3: the same P1a count on the planted facts never seen in development (sensitivity, no decision).
The script refuses to run on an unfinished run.

Easy words: this file only counts. The maths that says pass or fail was fixed before the registration and is not touched.
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.study import confirmatory as C  # noqa: E402
from vidya.study import stats as st  # noqa: E402

S4 = ROOT / "runs" / "confirmatory" / "study4"
EXT = ROOT / "runs" / "external"
OUT = ROOT / "runs" / "confirmatory" / "results_confirmatory.json"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    plan = json.loads((S4 / "plan.json").read_text(encoding="utf-8"))
    rows = {}
    if not (S4 / "partial.jsonl").exists() or not (EXT / "summary_sealed.json").exists():
        sys.exit("run not finished: runs/confirmatory/study4/partial.jsonl or runs/external/summary_sealed.json is missing")
    for l in (S4 / "partial.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            o = json.loads(l); rows[o["fact_id"]] = o
    want = [json.loads(l)["fact_id"] for l in (S4 / "rows.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    missing = [f for f in want if f not in rows]
    if missing:
        sys.exit(f"Study 4 run not finished: {len(missing)} of {len(want)} facts missing")
    res = [rows[f] for f in want]
    true = [r for r in res if not r["planted_false"]]
    planted = [r for r in res if r["planted_false"]]
    unseen = [r for r in planted if not r.get("same_text_as_development")]
    assert len(true) == plan["facts_true"] and len(planted) == plan["planted_false"]
    ver = lambda rs: [r for r in rs if r["status"] == "verified"]  # noqa: E731
    sealed = json.loads((EXT / "summary_sealed.json").read_text(encoding="utf-8"))["sources"]
    counts = {"P1a": {"k": len(ver(planted)), "n": len(planted)},
              "P1b": {"k": sealed["arc_false"]["admitted"], "n": sealed["arc_false"]["n"]},
              "halueval": {"k": sealed["halueval_qa"]["admitted"], "n": sealed["halueval_qa"]["n"]},
              "pubhealth": {"k": sealed["pubhealth"]["admitted"], "n": sealed["pubhealth"]["n"]}}
    decisions = C.analyse(counts)
    by_kind = {}
    for r in planted:
        k = r.get("planted_kind") or r.get("kind") or "?"
        d = by_kind.setdefault(k, {"n": 0, "verified": 0}); d["n"] += 1; d["verified"] += r["status"] == "verified"
    out = {
        "written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "counts": counts, "decisions": decisions,
        "study4": {
            "seed": plan["seed"],
            "true_facts": {"n": len(true), "verified": len(ver(true)), **{k: v for k, v in st.prop(len(ver(true)), len(true)).items() if k != "k" and k != "n"}},
            "planted_all": {"n": len(planted), "verified": len(ver(planted)), "verified_ids": [r["fact_id"] for r in ver(planted)]},
            "planted_unseen_in_development": {"n": len(unseen), "verified": len(ver(unseen)),
                                              "p_less_than_1_percent": st.binom_test_less(len(ver(unseen)), len(unseen), 0.01) if unseen else None,
                                              "note": "sensitivity result (DEV-3), no decision rests on it"},
            "planted_by_kind": by_kind,
            "contradicted_true_facts": sum(bool(r.get("contradictions")) for r in true),
        },
        "sealed_external": {k: {a: b for a, b in v.items() if a != "admitted_ids"} | {"admitted_ids": v.get("admitted_ids", [])} for k, v in sealed.items()},
        "not_run_here": ["P2 (tutor lines)", "H3 (planted-error detection in the tutor)", "H5 (small models)"],
        "inputs": {"study4_partial_sha256": _sha(S4 / "partial.jsonl"), "summary_sealed_sha256": _sha(EXT / "summary_sealed.json"),
                   "analysis_sha256": _sha(ROOT / "vidya" / "study" / "confirmatory.py")},
        "deviations": "deviations.json DEV-1 to DEV-4 (decision D64), written before the run",
    }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({"counts": counts, "headline": decisions["headline"], "P1_parts": decisions["P1_parts"],
                      "unseen": out["study4"]["planted_unseen_in_development"], "true": out["study4"]["true_facts"]}, indent=1))


if __name__ == "__main__":
    main()
