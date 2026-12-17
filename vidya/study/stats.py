# Vidya Open: statistics helpers (exact, deterministic)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import numpy as np
from scipy import stats


def clopper_pearson(k: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    if n == 0:
        return (float("nan"), float("nan"))
    lo = 0.0 if k == 0 else stats.beta.ppf(alpha / 2, k, n - k + 1)
    hi = 1.0 if k == n else stats.beta.ppf(1 - alpha / 2, k + 1, n - k)
    return (float(lo), float(hi))


def prop(k: int, n: int) -> dict:
    lo, hi = clopper_pearson(k, n)
    return {"k": int(k), "n": int(n), "p": (k / n) if n else float("nan"), "ci95": [lo, hi]}


def binom_test_greater(k: int, n: int, p0: float) -> float:
    return float(stats.binomtest(k, n, p0, alternative="greater").pvalue) if n else float("nan")


def binom_test_less(k: int, n: int, p0: float) -> float:
    return float(stats.binomtest(k, n, p0, alternative="less").pvalue) if n else float("nan")


def mcnemar_exact(b: int, c: int) -> float:
    """Exact one-sided McNemar: H1 says discordant pairs favour b (b > c)."""
    n = b + c
    return float(stats.binomtest(b, n, 0.5, alternative="greater").pvalue) if n else 1.0


def gini(values) -> float:
    x = np.sort(np.asarray(values, dtype=float))
    if x.size == 0 or x.sum() == 0:
        return 0.0
    n = x.size
    return float((2 * np.arange(1, n + 1) - n - 1).dot(x) / (n * x.sum()))


def holm(pvals: dict[str, float], alpha: float = 0.05) -> dict[str, dict]:
    items = sorted(pvals.items(), key=lambda kv: kv[1])
    m, out, stop = len(items), {}, False
    for i, (name, p) in enumerate(items):
        thr = alpha / (m - i)
        reject = (not stop) and p <= thr
        stop = stop or not reject
        out[name] = {"p": p, "holm_threshold": thr, "reject_h0": reject}
    return out
