# Vidya Open: choose the meaning-check threshold by the rule fixed in advance (decision D22)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Re-scores the recorded run at thresholds 0.95 ... 0.80 without calling the model again, applies rule D22 and writes
runs/verify3/calibration.json. A family supports a fact at threshold t if its closest sentence reached probability >= t
(and passed the same guards: real sentence, key answer and numbers present). Contradictions are kept exactly as recorded."""
from __future__ import annotations

import json

from .provenance import ROOT

RUN = ROOT / "runs" / "verify3"


def families_at(row, t):
    return {v["family"] for v in (row.get("near") or {}).values() if v and v["e"] >= t}


def status_at(row, t):
    if row["contradictions"]:
        return "conflict"
    return "verified" if len(families_at(row, t)) >= 3 else "held"


def run(t_max=0.95, t_min=0.80, step=0.01, margin=0.02):
    rows = json.loads((RUN / "fact_verification.json").read_text())
    real = [r for r in rows if not r["planted_false"]]
    sets = {k: [r for r in rows if r["planted_false"] and r.get("planted_set", "tuning") == k] for k in ("tuning", "holdout", "fresh")}
    grid, t = [], t_max
    while t >= t_min - 1e-9:
        t = round(t, 2)
        g = {"t": t, "true_verified": sum(status_at(r, t) == "verified" for r in real)}
        for k, rs in sets.items():
            g[f"false_verified_{k}"] = sum(status_at(r, t) == "verified" for r in rs)
        grid.append(g)
        t -= step
    by_t = {g["t"]: g for g in grid}

    def safe(t):
        return all(by_t.get(round(x, 2), {}).get(f"false_verified_{k}", 1) == 0 for x in (t, t - margin) for k in sets)
    allowed = [g["t"] for g in grid if safe(g["t"]) and round(g["t"] - margin, 2) >= t_min - 1e-9]
    # only a continuous run of safe thresholds starting at t_max counts (a safe island below an unsafe value is not allowed)
    chosen = t_max
    for g in grid:
        if g["t"] in allowed:
            chosen = g["t"]
        else:
            break
    out = {"rule": "D22", "real_facts": len(real), "false_sets": {k: len(v) for k, v in sets.items()}, "grid": grid,
           "chosen_threshold": chosen, "true_verified_at_chosen": by_t[chosen]["true_verified"],
           "true_verified_at_0.95": by_t[t_max]["true_verified"]}
    (RUN / "calibration.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    o = run()
    for g in o["grid"]:
        print(g)
    print("chosen", o["chosen_threshold"], "true verified", o["true_verified_at_chosen"])
