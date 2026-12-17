# Vidya Open: Exploratory studies E2 (lesson readability) and E3 (whole-course synthetic learner journey)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""EXPLORATORY (not preregistered confirmatory tests). No humans involved.

E2 (readability). Is the lesson text harder to read than the learner's age suggests? Flesch-Kincaid grade, computed with
a transparent vowel-group syllable counter (no downloaded dictionaries; documented limitation: maths symbols and
numbers distort readability formulas). Expected school grade = typical starting age of the lesson - 5 (US grade).

E3 (course journey). Simulated learners (Bayesian Knowledge Tracing) work through ALL lessons in the app's own order with
the app's own mastery rule v2 and one spaced review per mastered lesson (a failed review withdraws mastery, then
the learner practises again). Outputs: practice needed per level, completion, false mastery before and after review.
"""
from __future__ import annotations

import json
import re

import numpy as np
from scipy import stats as sps

from .. import MASTER_SEED
from ..provenance import ROOT
from . import stats as st
from .learner_sim import rule_app, skill_guess

VOWELS = re.compile(r"[aeiouy]+")


def syllables(word: str) -> int:
    w = word.lower()
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)
    w = re.sub(r"^y", "", w)
    return max(1, len(VOWELS.findall(w)))


def fk_grade(text: str) -> float:
    sents = [s for s in re.split(r"[.!?]+\s", text) if s.strip()]
    words = re.findall(r"[A-Za-z]+", text)
    if not words or not sents:
        return 0.0
    syl = sum(syllables(w) for w in words)
    return 0.39 * len(words) / len(sents) + 11.8 * syl / len(words) - 15.59


def start_age(ages: str) -> int:
    return int(re.match(r"\d+", ages).group())


def e2_readability(pack=None) -> dict:
    pack = pack or json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))
    rows = []
    for s in pack["skills"]:
        text = " ".join(s["body"] + [s["example"]["q"]] + s["example"]["steps"])
        if s.get("easy"):
            rows_easy = fk_grade(s["easy"])
        else:
            rows_easy = None
        g = fk_grade(text)
        exp = max(0, start_age(s["ages"]) - 5)
        rows.append({"skill": s["id"], "title": s["title"], "level": s["level"], "start_age": start_age(s["ages"]), "pack": pack["id"],
                     "fk_grade": round(g, 2), "expected_grade": exp, "gap": round(g - exp, 2),
                     "easy_fk_grade": None if rows_easy is None else round(rows_easy, 2)})
    lv = np.array([r["level"] for r in rows])
    gr = np.array([r["fk_grade"] for r in rows])
    rho, p = sps.spearmanr(lv, gr)
    too_hard = [r for r in rows if r["gap"] > 2]
    by_level = {int(L): {"median_fk": float(np.median(gr[lv == L])), "n": int((lv == L).sum())} for L in sorted(set(lv))}
    return {"status": "EXPLORATORY", "n_lessons": len(rows), "spearman_level_vs_grade": {"rho": float(rho), "p": float(p)},
            "lessons_more_than_2_grades_above_age": st.prop(len(too_hard), len(rows)),
            "flagged": sorted(too_hard, key=lambda r: -r["gap"]), "by_level": by_level, "rows": rows,
            "validation": {"simple_text_low_grade": fk_grade("The cat sat on the mat. It was a big cat.") < 2,
                           "complex_text_high_grade": fk_grade("Differentiation characterises instantaneous rates of change of continuous functions. "
                                                               "Consequently, approximation techniques necessitate considerable mathematical sophistication.") > 14}}


LEARN_MEAN = {0: 0.35, 1: 0.30, 2: 0.25, 3: 0.20, 4: 0.18, 5: 0.17, 6: 0.15, 7: 0.12, 8: 0.10}   # simulation assumption: higher levels are learned more slowly (4, 5, 8 interpolated)


def e3_journey(n_learners: int = 1000, max_per_skill: int = 60, seed: int = MASTER_SEED, pack=None) -> dict:
    pack = pack or json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))
    skills = [s for s in pack["skills"] if s["items"]]
    rng = np.random.default_rng(seed)
    levels = sorted({s["level"] for s in skills})
    attempts = np.zeros((n_learners, len(skills)))
    mastered = np.zeros((n_learners, len(skills)), bool)
    false_before = np.zeros((n_learners, len(skills)), bool)
    false_after = np.zeros((n_learners, len(skills)), bool)
    reviews_failed = 0
    for i in range(n_learners):
        ability = rng.normal(0, 0.5)  # some learners learn faster than others
        for j, s in enumerate(skills):
            young = s["level"] == 0
            guess = skill_guess(s, young)
            m = LEARN_MEAN[s["level"]]
            pl = float(np.clip(rng.beta(10 * m, 10 * (1 - m)) * np.exp(ability), 0.01, 0.95))
            slip = rng.beta(1, 12)
            known = rng.random() < 0.1
            hist, t = [], 0
            while t < max_per_skill:
                hist.append(1 if rng.random() < ((1 - slip) if known else guess) else 0)
                t += 1
                if rule_app(hist, guess):
                    break
                if not known and rng.random() < pl:
                    known = True
            ok = rule_app(hist, guess)
            false_before[i, j] = ok and not known
            # one spaced review: answer one question; a wrong answer withdraws mastery and practice resumes
            if ok:
                if not known and rng.random() < pl:   # time passes; some learning from later lessons
                    known = True
                if rng.random() >= ((1 - slip) if known else guess):
                    reviews_failed += 1
                    hist, ok2 = [0], False
                    while t < max_per_skill * 2:
                        hist.append(1 if rng.random() < ((1 - slip) if known else guess) else 0)
                        t += 1
                        if rule_app(hist, guess):
                            ok2 = True
                            break
                        if not known and rng.random() < pl:
                            known = True
                    ok = ok2
            attempts[i, j] = t
            mastered[i, j] = ok
            false_after[i, j] = ok and not known
    lv = np.array([s["level"] for s in skills])
    cum = np.cumsum(attempts, axis=1)
    by_level = {}
    for L in levels:
        idx = np.where(lv == L)[0]
        by_level[int(L)] = {
            "lessons": int(len(idx)),
            "median_questions_for_level": float(np.median(attempts[:, idx].sum(axis=1))),
            "iqr": [float(np.percentile(attempts[:, idx].sum(axis=1), 25)), float(np.percentile(attempts[:, idx].sum(axis=1), 75))],
            "share_lessons_mastered": float(mastered[:, idx].mean()),
            "false_mastery_before_review": st.prop(int(false_before[:, idx].sum()), int(mastered[:, idx].sum() + false_before[:, idx].sum() - (false_before[:, idx] & mastered[:, idx]).sum())),
            "false_mastery_after_review": st.prop(int(false_after[:, idx].sum()), int(mastered[:, idx].sum())),
        }
    return {"status": "EXPLORATORY (synthetic learners)", "n_learners": n_learners, "lessons": len(skills),
            "learning_rate_means_by_level": LEARN_MEAN, "reviews_failed": reviews_failed,
            "median_total_questions_whole_course": float(np.median(cum[:, -1])),
            "share_learners_mastering_every_lesson": st.prop(int(mastered.all(axis=1).sum()), n_learners),
            "false_mastery_overall_before_review": st.prop(int(false_before.sum()), int(false_before.sum() + (mastered & ~false_before).sum())),
            "false_mastery_overall_after_review": st.prop(int(false_after.sum()), int(mastered.sum())),
            "by_level": by_level,
            "journey_curve": {"median": np.median(cum, axis=0).round(1).tolist(), "p25": np.percentile(cum, 25, axis=0).round(1).tolist(),
                              "p75": np.percentile(cum, 75, axis=0).round(1).tolist(), "levels": lv.tolist()}}
