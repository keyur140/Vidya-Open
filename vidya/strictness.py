# Vidya Open — strictness table (pass rules for the sealed outside test) and the exploratory support curve.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code). See LICENSE and ETHICAL_CHARTER.md.
"""Two things, both written before the sealed outside test is opened.

1. The pass-rule table: for the sealed ARC false set (n from the sealed manifest), how many admitted false claims each
   candidate pass rule allows, and how likely the test is to pass if the checker's real admission rate is p. Pure arithmetic
   (exact binomial and one-sided Clopper-Pearson); it reads no sealed claim.
2. The support curve (exploratory, development part only): how many false and true claims would be admitted if the
   rule needed 1, 2 or 3 independent publisher families instead of 3. The frozen checker is not changed.

Easy words: before we open the sealed test, we write down exactly what score counts as a pass, and we show on the practice part
how much stricter or looser the "three sources" rule makes the checker.
"""
from __future__ import annotations

import json
from pathlib import Path

from scipy.stats import beta, binom

ROOT = Path(__file__).resolve().parents[1]
EXT = ROOT / "runs" / "external"
SETS = ["arc_false", "arc_true", "pubhealth", "pubhealth_true", "halueval_qa", "halueval_true"]
BOUNDS = [0.01, 0.02, 0.03, 0.05]          # candidate maximum false-admission rates
TRUE_RATES = [0.0, 0.0005, 0.001, 0.0025, 0.005, 0.01]


def upper95(k: int, n: int) -> float:
    return 1.0 if k >= n else float(beta.ppf(0.95, k + 1, n - k))


def ci95(k: int, n: int) -> list[float]:
    if n == 0:
        return [0.0, 1.0]
    lo = 0.0 if k == 0 else float(beta.ppf(0.025, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(0.975, k + 1, n - k))
    return [round(lo, 4), round(hi, 4)]


def pass_rules(n: int) -> list[dict]:
    rows = []
    for b in BOUNDS:
        kmax = -1
        while kmax + 1 <= n and upper95(kmax + 1, n) < b:
            kmax += 1
        rows.append({"rule": f"upper 95% bound < {b:.0%}", "bound": b, "max_admitted": kmax,
                     "upper95_at_max": round(upper95(kmax, n), 4) if kmax >= 0 else None,
                     "p_pass_if_rate": {f"{p:.2%}": round(float(binom.cdf(kmax, n, p)), 3) if kmax >= 0 else 0.0
                                        for p in TRUE_RATES}})
    return rows


def support_curve() -> dict:
    out = {}
    for s in SETS:
        f = EXT / f"result_dev_{s}.jsonl"
        if not f.exists():
            continue
        rows = [json.loads(l) for l in f.read_text(encoding="utf-8").splitlines() if l.strip()]
        n = len(rows)
        out[s] = {"n": n, "contradicted": sum(1 for r in rows if r.get("contradicted")),
                  "admitted_if_families_needed": {str(t): {"k": (k := sum(1 for r in rows if r["n_votes"] >= t and not r.get("contradicted"))),
                                                            "share": round(k / n, 4) if n else 0, "ci95": ci95(k, n)}
                                                   for t in (1, 2, 3)}}
    return out


def run(write: bool = True) -> dict:
    man = json.loads((EXT / "sealed_manifest.json").read_text(encoding="utf-8"))
    n = man["sources"]["arc_false"]["sealed"]["n"]
    res = {"sealed_arc_false_n": n, "pass_rules": pass_rules(n), "support_curve_dev": support_curve(),
           "note": "Pass-rule table is arithmetic only and reads no sealed claim. Support curve uses the 20% development part only; "
                   "the frozen checker (3 families) is unchanged."}
    if write:
        (EXT / "strictness.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    return res


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
