# Vidya Open — reading grade (Flesch–Kincaid grade level) with a fixed, dependency-free syllable rule.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Flesch–Kincaid grade = 0.39 × (words / sentences) + 11.8 × (syllables / words) − 15.59 (Kincaid et al., 1975).

Syllables are counted by a fixed rule (vowel groups, a silent final "e", "-le" endings, minimum 1), so anyone gets the same
number on any machine with no downloaded word list. It is an estimate for English only; it is used to compare two versions of
the same sentence, never as an exact school year.

Easy words: a number that says roughly which school year can read a sentence. Lower is easier.
"""
from __future__ import annotations

import re

_WORD = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?")
_SENT = re.compile(r"[.!?]+(?:\s|$)")


def syllables(word: str) -> int:
    w = word.lower().strip("'")
    if len(w) <= 3:
        return 1
    w = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", w)     # silent endings: "makes", "jumped", "make"
    w = re.sub(r"^y", "", w)
    return max(1, len(re.findall(r"[aeiouy]{1,2}", w)))


def words(text: str) -> list[str]:
    return _WORD.findall(text or "")


def grade(text: str) -> float:
    ws = words(text)
    if not ws:
        return 0.0
    n_sent = max(1, len(_SENT.findall(text.strip() + (" " if text.strip()[-1:] not in ".!?" else ""))) or 1)
    syl = sum(syllables(w) for w in ws)
    return round(0.39 * len(ws) / n_sent + 11.8 * syl / len(ws) - 15.59, 2)
