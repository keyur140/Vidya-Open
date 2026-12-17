# Vidya Open: tests for the England-curriculum course pipeline (decisions D35, D36, D38, D39)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _packs():
    return sorted((ROOT / "packs").glob("oak-*-ks*.json"))


def test_every_oak_lesson_credits_oak_and_links_to_the_original():
    for f in _packs():
        p = json.loads(f.read_text(encoding="utf-8"))
        assert "Open Government Licence" in p["licence"] and "Oak National Academy" in p["attribution"]
        for s in p["skills"]:
            assert s["source"]["publisher"] == "Oak National Academy"
            assert s["source"]["url"].startswith("https://www.thenational.academy/")


def test_oak_lessons_are_never_labelled_3_source_verified():
    for f in _packs():
        for s in json.loads(f.read_text(encoding="utf-8"))["skills"]:
            st = s["verification"]["status"]
            assert st in ("official-source", "official-confirmed"), st
            assert st != "verified"
            if st == "official-confirmed":                      # claimed only when EVERY key point has outside support
                pf = s["verification"]["per_fact_other_families"]
                assert len(pf) == len(s["facts"]) and all(isinstance(n, int) and n >= 1 for n in pf)


def test_oak_cross_check_never_counts_oaks_own_family():
    from vidya.oak_crosscheck import OAK_FAMILY, enabled
    from vidya.sources3.corpora import FAMILY
    assert all(FAMILY.get(n) != OAK_FAMILY for n in enabled())
    f = ROOT / "runs" / "oak" / "crosscheck.jsonl"
    if f.exists():
        for line in f.read_text(encoding="utf-8").split("\n"):
            if line.strip():
                r = json.loads(line)
                assert OAK_FAMILY not in r["other_families"]
                assert r["n_other_families"] == len(r["other_families"])


def test_key_point_kinds_are_stable_rules():
    from vidya.oak_claims import kind
    assert kind("The Silk Roads were ancient trade routes.") == "statement"
    assert kind("We can use a number line to count on.") == "classroom"
    assert kind("How to spell the common exception words: many and after.") == "classroom"
    assert kind("A quadrat can be used to estimate population size.") == "classroom"
    assert kind("Acceleration is equal to the gradient of a velocity-time graph.") == "statement"


def test_course_titles_file_matches_the_packs():
    titles = json.loads((ROOT / "app" / "data" / "course_titles.json").read_text(encoding="utf-8"))
    ids = {(p["id"], s["id"]) for f in _packs() for p in [json.loads(f.read_text(encoding="utf-8"))] for s in p["skills"]}
    assert ids and {(t[0], t[1]) for t in titles} == ids
    assert all(isinstance(t[2], str) and t[2] for t in titles)
