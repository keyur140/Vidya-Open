# Vidya Open: the registered tutor-verifier test (Study 2 Part A, preregistration 5.2 and 5.5), run once (written before any result)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage:
  python3 scripts/confirmatory/study2a_confirmatory.py run       # once; refuses if a result already exists
  python3 scripts/confirmatory/study2a_confirmatory.py analyse   # registered decisions with everything run so far
run:     the frozen tutor_eval.gate_test() on the frozen maths pack with the confirmatory seed 20261112 (preregistration 5.5).
         Writes runs/confirmatory/study2a/result.json with the SHA-256 of the pack, the verifier and the test code.
analyse: P2 = genuine lines wrongly rejected (H4), H3 = planted errors detected in the seven detectable categories; together
         with the counts of the fact-check run (runs/confirmatory/results_confirmatory.json, unchanged) they go to the frozen
         vidya.study.confirmatory.analyse(). Writes runs/confirmatory/results_confirmatory_2a.json. H5 is still missing
         ("not run"), so the Holm family of the secondary tests is complete only after the small-model study.

Easy words: this runs the planned test of the tutor's checker once and counts it. Nothing here changes how pass or fail is decided.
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
from vidya.study import tutor_eval as T  # noqa: E402

SEED = 20261112
OUT = ROOT / "runs" / "confirmatory" / "study2a" / "result.json"
FROZEN = ["packs/maths-en.json", "vidya/verifier.py", "vidya/study/tutor_eval.py", "vidya/study/confirmatory.py", "vidya/study/stats.py"]


def _sha(rel: str) -> str:
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def run() -> None:
    if OUT.exists():
        sys.exit(f"refused: {OUT} exists (the registered test runs once)")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    res = T.gate_test(seed=SEED)
    out = {"study": "Study 2 Part A (tutor verifier, planted errors), confirmatory", "seed": SEED, "started_utc": t0,
           "ended_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "frozen_sha256": {f: _sha(f) for f in FROZEN},
           "result": res}
    OUT.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=1))


def analyse() -> None:
    first = json.loads((ROOT / "runs" / "confirmatory" / "results_confirmatory.json").read_text(encoding="utf-8"))
    r = json.loads(OUT.read_text(encoding="utf-8"))["result"]
    counts = dict(first["counts"])
    counts["P2"] = {"k": r["H4_false_rejection"]["k"], "n": r["H4_false_rejection"]["n"]}
    counts["H3"] = {"k": r["H3_detection"]["k"], "n": r["H3_detection"]["n"]}
    dec = C.analyse(counts)
    out = {"written_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "counts": counts, "decisions": dec,
           "study2a": r, "not_run_yet": ["H5 (small models; one Holm family with H3 and HaluEval)"],
           "inputs": {"runs/confirmatory/results_confirmatory.json": hashlib.sha256((ROOT / "runs/confirmatory/results_confirmatory.json").read_bytes()).hexdigest(),
                      str(OUT.relative_to(ROOT)): hashlib.sha256(OUT.read_bytes()).hexdigest()}}
    p = ROOT / "runs" / "confirmatory" / "results_confirmatory_2a.json"
    p.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out["decisions"], indent=1))


if __name__ == "__main__":
    {"run": run, "analyse": analyse}[sys.argv[1] if len(sys.argv) > 1 else ""]()
