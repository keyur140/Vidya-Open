# Vidya Open: tests for the Phase 3 reporting pipeline (decisions D31, D33, D36-D39)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_government_source_has_a_licence_and_a_family():
    from vidya.sources3.govsources import AI_BOTS, EXCLUDED, SOURCES
    for name, s in SOURCES.items():
        fam, pub, lic, lic_page = s[0], s[1], s[2], s[3]
        assert fam and pub and lic and lic_page.startswith("https://")
    assert EXCLUDED and all(isinstance(v, str) and v for v in EXCLUDED.values())   # every exclusion has a written reason
    assert "claudebot" in AI_BOTS and "gptbot" in AI_BOTS                          # we check whether a site bars AI readers


def test_crawler_never_pretends_to_be_a_browser():
    from vidya.sources3.govsources import OUR_AGENT
    import vidya.sources3.govsources as g
    src = Path(g.__file__).read_text(encoding="utf-8")
    assert OUR_AGENT == "VidyaOpen"
    assert "Mozilla" not in src and "Chrome/" not in src and "Safari/" not in src


def test_government_corpora_are_in_the_checkers_source_list():
    from vidya import verify3
    from vidya.sources3.corpora import FAMILY
    for name in ("uk_oak", "uk_nhs", "uk_metoffice", "us_nasa", "us_usgs", "us_cdc", "us_eia", "us_cfpb", "us_nps", "eu_learning"):
        assert name in verify3.LOCAL_ORDER and FAMILY.get(name)
    uk = {n for n in verify3.LOCAL_ORDER if FAMILY.get(n) == "UK public sector"}
    assert len(uk) > 1                                   # several UK sites, but they must share ONE family (D14/D33)


def test_data_cards_exist_for_every_phase3_dataset():
    for card in ("oak_courses.md", "government_sources.md", "locales_numbers.md", "search_words.md"):
        p = ROOT / "data_cards" / card
        t = p.read_text(encoding="utf-8")
        assert "KEYUR SHAILESHKUMAR PATEL" in t and "0009-0008-5261-043X" in t
        assert "In plain words" in t and "@" not in t     # no email anywhere


def test_results_report_mentions_the_new_sections_when_their_runs_exist():
    import run_all
    src = Path(run_all.__file__).read_text(encoding="utf-8")
    for bit in ("England-curriculum courses from Oak", "Open government sources added", "The lesson finder",
                "Numbers in every language", "Teacher review mode"):
        assert bit in src


def test_number_data_never_offers_another_scripts_digits():
    L = json.loads((ROOT / "app" / "data" / "locales.json").read_text(encoding="utf-8"))
    for code, e in L["languages"].items():
        if e.get("nu"):
            assert e["nu"] in L["digits"], (code, e["nu"])


def test_curriculum_bodies_share_one_vote_D43():
    from vidya import verify3 as V
    from vidya.sources3.corpora import PUBLISHER as P
    oak = P["uk_oak"]
    s = lambda pub, fam: {"publisher": pub, "family": fam}
    saved = set(V.CURRICULUM_CORPORA)
    try:
        V.CURRICULUM_CORPORA.add("_test_fr"); P["_test_fr"] = "Test curriculum body (France)"
        cur2 = P["_test_fr"]
        # two curriculum bodies from two countries + one encyclopaedia = 2 votes, not 3
        assert len(V.independent_votes([s(oak, "UK public sector"), s(cur2, "French public sector"), s("W", "Wikimedia")])) == 2
        # but non-curriculum sources from those countries still vote independently (no transitive over-merging)
        assert len(V.independent_votes([s(oak, "UK public sector"), s(cur2, "French public sector"),
                                        s("NHS", "UK public sector"), s("FM", "French public sector"), s("W", "Wikimedia")])) == 3
        # a family never votes twice
        assert len(V.independent_votes([s("A", "X"), s("B", "X"), s("C", "Y")])) == 2
    finally:
        V.CURRICULUM_CORPORA.clear(); V.CURRICULUM_CORPORA.update(saved); P.pop("_test_fr", None)
