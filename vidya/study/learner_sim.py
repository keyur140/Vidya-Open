# Vidya Open: Exploratory Study E1, synthetic learners testing the app's mastery rule
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Question: when the app says a learner has 'mastered' a lesson, how often does the learner actually not know it yet?
How much practice does mastery take?

No humans are involved. Simulated learners follow Bayesian Knowledge Tracing (BKT), a standard model of learning:
each learner either knows a skill or not; they answer correctly with probability 1 - slip if they know it, or with
probability `guess` if they do not; after each attempt with feedback they may learn it (probability p_learn).
`guess` for each skill is taken from the REAL item formats in the maths pack (typed number ~ 0.01, 4 choices = 0.25,
2 choices = 0.5). The same simulated answer sequences are scored by several mastery rules, including the app's own.

Known-answer checks: (1) a perfect learner with no guessing never gets false mastery; (2) for a pure guesser the
simulated false-mastery rate matches an exact dynamic-programming calculation. Status: EXPLORATORY (synthetic).
"""
from __future__ import annotations

import json
from functools import lru_cache

import numpy as np

from .. import MASTER_SEED
from ..provenance import ROOT
from . import stats as st

MAX_ATTEMPTS = 40
TYPED_GUESS = 0.01


# ------------------------------------------------------------------ mastery rules (APP mirrors app/js/mathcore.js)
def rule_app(h, guess=0.0):
    """App rule v2 (decision D5): needs more evidence when lucky guessing is easier."""
    last = lambda n: len(h) >= n and all(h[-n:])
    h10 = h[-10:]
    if guess >= 0.45:
        return last(8)
    if guess >= 0.2:
        return last(6) or (len(h10) >= 10 and sum(h10) >= 9)
    return last(5) or (len(h10) >= 8 and sum(h10) >= 8)


def rule_app_v1(h):
    """Previous app rule (before D5), kept for comparison."""
    last10, last5 = h[-10:], h[-5:]
    return (len(last5) == 5 and all(last5)) or (len(last10) >= 8 and sum(last10) >= 8)


def rule_8of10(h):
    last10 = h[-10:]
    return len(last10) >= 10 and sum(last10) >= 8


def rule_3row(h):
    return len(h) >= 3 and all(h[-3:])


def rules_for(guess):
    return {"app v2 (guess-aware, current)": lambda h: rule_app(h, guess), "app v1 (before D5)": rule_app_v1,
            "8 of last 10": rule_8of10, "3 in a row": rule_3row}


# ------------------------------------------------------------------ guessing rate per skill from the real pack
def skill_guess(skill, young=False):
    g = []
    for it in skill["items"]:
        if it["type"] == "choice":
            g.append(1 / len(it["choices"]))
        elif it["type"] == "text":
            g.append(TYPED_GUESS)
        elif young and skill["level"] == 0 and it["type"] == "int" and it["answer"].isdigit() and int(it["answer"]) <= 20:
            g.append(0.25)  # the app shows 4 big answer buttons to young learners
        else:
            g.append(TYPED_GUESS)
    return float(np.mean(g)) if g else TYPED_GUESS


# ------------------------------------------------------------------ simulation
def simulate(rng, n, guess, rules, p_init=(2, 8), p_learn=(2, 8), slip=(1, 9)):
    """Returns per-rule dict of arrays: attempts at declaration (nan if never) and known-at-declaration."""
    out = {name: {"attempts": [], "false_mastery": [], "declared": 0} for name in rules}
    for _ in range(n):
        pi, pl, ps = rng.beta(*p_init), rng.beta(*p_learn), rng.beta(*slip)
        known = rng.random() < pi
        hist, states, done = [], [], {name: False for name in rules}
        for t in range(MAX_ATTEMPTS):
            correct = rng.random() < ((1 - ps) if known else guess)
            hist.append(1 if correct else 0)
            states.append(known)
            for name, rule in rules.items():
                if not done[name] and rule(hist):
                    done[name] = True
                    out[name]["declared"] += 1
                    out[name]["attempts"].append(t + 1)
                    out[name]["false_mastery"].append(not known)
            if all(done.values()):
                break
            if not known and rng.random() < pl:
                known = True
    return out


def summarise(o, n):
    k_false = int(sum(o["false_mastery"]))
    a = np.array(o["attempts"]) if o["attempts"] else np.array([np.nan])
    return {"declared": st.prop(o["declared"], n), "false_mastery_among_declared": st.prop(k_false, o["declared"]),
            "attempts_median": float(np.nanmedian(a)), "attempts_iqr": [float(np.nanpercentile(a, 25)), float(np.nanpercentile(a, 75))]}


# ------------------------------------------------------------------ exact known-answer calculation
def exact_pure_guesser(p, rule=rule_app_v1, n=MAX_ATTEMPTS):
    """Exact probability that a learner answering correctly with constant probability p (never learning)
    is declared 'mastered' within n attempts. DP over the last 10 outcomes."""
    @lru_cache(maxsize=None)
    def go(hist, t):
        if t == n:
            return 0.0
        tot = 0.0
        for c, pr in ((1, p), (0, 1 - p)):
            h = (hist + (c,))[-10:]
            tot += pr * (1.0 if rule(list(h)) else go(h, t + 1))
        return tot
    return go((), 0)


def validate(seed=MASTER_SEED) -> dict:
    rng = np.random.default_rng(seed)
    checks = {}
    # W1: perfect learner (knows nothing at start, learns instantly after 1st attempt, never slips, no guessing)
    o = simulate(rng, 500, 0.0, {"app": lambda h: rule_app(h, 0.0)}, p_init=(1, 1e6), p_learn=(1e6, 1), slip=(1, 1e6))
    checks["W1_no_guessing_no_false_mastery"] = sum(o["app"]["false_mastery"]) == 0
    # W2: pure guesser, p = 0.5, never learns -> every declaration is false; rate matches exact DP
    n = 20000
    o = simulate(rng, n, 0.5, {"app": rule_app_v1}, p_init=(1, 1e6), p_learn=(1, 1e6), slip=(1, 1))
    sim = o["app"]["declared"] / n
    ex = exact_pure_guesser(0.5)
    se = (ex * (1 - ex) / n) ** 0.5
    checks["W2_pure_guesser_matches_exact_DP_within_4SE"] = abs(sim - ex) <= 4 * se
    checks["W2_all_declarations_false"] = all(o["app"]["false_mastery"])
    # W3: v2 rule for 2-choice items, pure guesser: exact DP (needs 8 in a row) and simulation agree
    ex2 = exact_pure_guesser(0.5, rule=lambda h: rule_app(h, 0.5))
    o2 = simulate(rng, n, 0.5, {"v2": lambda h: rule_app(h, 0.5)}, p_init=(1, 1e6), p_learn=(1, 1e6), slip=(1, 1))
    sim2 = o2["v2"]["declared"] / n
    checks["W3_v2_pure_guesser_matches_exact_DP_within_4SE"] = abs(sim2 - ex2) <= 4 * (ex2 * (1 - ex2) / n) ** 0.5
    return {"checks": checks, "passed": all(checks.values()), "exact_p_declared_pure_guesser_p05": ex, "simulated": sim,
            "exact_v2_pure_guesser_p05": ex2, "simulated_v2": sim2}


def run(n_per_group: int = 4000, seed: int = MASTER_SEED) -> dict:
    pack = json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))
    groups = {"typed answers": [], "4 choices": [], "2 choices": []}
    for s in pack["skills"]:
        if not s["items"]:
            continue
        for young in (False, True):
            if young and s["level"] != 0:
                continue
            g = skill_guess(s, young)
            key = "2 choices" if g >= 0.45 else "4 choices" if g >= 0.2 else "typed answers"
            groups[key].append(f"{s['id']}{' (young)' if young else ''}")
    guess_of = {"typed answers": TYPED_GUESS, "4 choices": 0.25, "2 choices": 0.5}
    rng = np.random.default_rng(seed)
    res = {}
    for gname, guess in guess_of.items():
        o = simulate(rng, n_per_group, guess, rules_for(guess))
        res[gname] = {"guess": guess, "skills": groups[gname], "rules": {r: summarise(v, n_per_group) for r, v in o.items()}}
    app = {g: res[g]["rules"]["app v2 (guess-aware, current)"]["false_mastery_among_declared"]["p"] for g in res}
    return {"status": "EXPLORATORY (synthetic learners, BKT)", "n_per_group": n_per_group, "max_attempts": MAX_ATTEMPTS,
            "priors": {"p_init": "Beta(2,8)", "p_learn": "Beta(2,8)", "slip": "Beta(1,9)"},
            "validation": validate(seed), "groups": res, "headline_app_false_mastery": app}
