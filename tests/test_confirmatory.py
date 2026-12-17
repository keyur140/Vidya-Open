# Vidya Open: tests for the frozen confirmatory analysis (D52).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
from vidya.study.confirmatory import analyse, dry_run


def test_dry_run_all_scenarios_match():
    assert dry_run(write=False)["all_scenarios_match"]


def test_p1_passes_alone_with_zero_admissions():
    r = analyse({"P1a": {"k": 0, "n": 484}, "P1b": {"k": 0, "n": 349}, "P2": {"k": 60, "n": 400}})
    assert r["primary"]["P1"]["reject_h0"] and not r["primary"]["P2"]["reject_h0"]


def test_p2_not_tested_when_p1_fails():
    r = analyse({"P1a": {"k": 0, "n": 484}, "P1b": {"k": 1, "n": 349}, "P2": {"k": 0, "n": 400}})
    assert not r["primary"]["P2"]["reject_h0"] and r["primary"]["P2"]["status"].startswith("not tested")


def test_pubhealth_is_descriptive_only():
    r = analyse({"pubhealth": {"k": 0, "n": 242}})
    assert "pubhealth" not in r["secondary"] and r["descriptive"]["pubhealth"]["test"].startswith("none")
