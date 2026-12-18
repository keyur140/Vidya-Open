# Vidya Open: the single confirmatory run of Study 4 (preregistration section 6d), written before any result was seen
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Study 4 confirmatory run, once, on the frozen packs, with the frozen verifier (vidya/verify3.py, unchanged).

Registered settings: VIDYA_MATCH=meaning, VIDYA_G4=1, every publisher of verify3.DEFAULT_ENABLED.
Planted false facts: the development generators of vidya/verify3_run.py, unchanged, with the registered confirmatory seed
20261115 in place of the development seed 20261111 (so the three generator groups draw with 20261115, 20261116 and 20261117,
as the development groups drew with +0, +1 and +2). A planted fact whose text equals a true fact or an earlier planted fact
is discarded at creation (registered rule). Planted facts whose text equals a DEVELOPMENT planted fact are kept and flagged
(`same_text_as_development`); the rate is reported both with and without them (deviation recorded in D64 before the run).

Resumable: one line per finished fact in runs/confirmatory/study4/partial.jsonl.
Usage: VIDYA_MATCH=meaning VIDYA_G4=1 python3 scripts/confirmatory/study4_confirmatory.py [plan|run]
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from vidya import verify3 as V  # noqa: E402
from vidya import verify3_run as R  # noqa: E402

SEED = 20261115
OUT = ROOT / "runs" / "confirmatory" / "study4"


def rows() -> list[dict]:
    R.MASTER_SEED = SEED                                   # the only change: the registered confirmatory seed
    all_rows = R.fact_rows()
    real = [r for r in all_rows if not r["planted_false"]]
    seen = {V.parse_fact(r["raw"])[0] for r in real}
    dev = json.loads((ROOT / "runs" / "verify3" / "fact_verification.json").read_text(encoding="utf-8"))
    dev_planted = {V.parse_fact(r["raw"])[0] for r in dev if r["planted_false"]}
    planted = []
    for r in all_rows:
        if not r["planted_false"]:
            continue
        txt = V.parse_fact(r["raw"])[0]
        if txt in seen:
            continue
        seen.add(txt)
        planted.append({**r, "same_text_as_development": txt in dev_planted})
    return real + planted


def main(cmd: str):
    if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
        sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
    rs = rows()
    OUT.mkdir(parents=True, exist_ok=True)
    plan = {"seed": SEED, "facts_true": sum(not r["planted_false"] for r in rs), "planted_false": sum(r["planted_false"] for r in rs),
            "planted_same_text_as_development": sum(r.get("same_text_as_development", False) for r in rs),
            "publishers_enabled": list(V.DEFAULT_ENABLED)}
    (OUT / "plan.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")
    (OUT / "rows.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rs), encoding="utf-8")
    print(json.dumps(plan), flush=True)
    if cmd != "run":
        return
    ox = V.OpenStaxIndex()
    part = OUT / "partial.jsonl"
    done = {}
    if part.exists():
        for l in part.read_text(encoding="utf-8").splitlines():
            if l.strip():
                o = json.loads(l); done[o["fact_id"]] = o
    with part.open("a", encoding="utf-8") as pf:
        for i, r in enumerate(rs, 1):
            if r["fact_id"] in done:
                continue
            res = {**r, **V.verify_fact(r["raw"], ox, set(V.DEFAULT_ENABLED))}
            pf.write(json.dumps(res) + "\n"); pf.flush()
            if i % 20 == 0:
                print(f"  verified {i}/{len(rs)}", flush=True)
                from vidya.nli import judge, judge2, judge3
                judge().save(); judge2().save(); judge3().save()
    from vidya.nli import judge, judge2, judge3
    judge().save(); judge2().save(); judge3().save()
    print("done", flush=True)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "plan")
