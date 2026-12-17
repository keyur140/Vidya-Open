# Vidya Open: tests for interface translations, AI drafts and plural forms (decisions D49, D50)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every shipped interface text keeps its {placeholders}; every AI draft that is shipped is labelled as one; plural forms
use only real CLDR categories and keep {0} except for zero/one/two; no text a learner sees mixes in an English word the
English source does not have (non-Latin scripts)."""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "app" / "data" / "ui"
PH = re.compile(r"\{\d+\}")
CATS = {"zero", "one", "two", "few", "many", "other"}


def files():
    return [f for f in sorted(UI.glob("*.json")) if f.stem != "index"]


def test_placeholders_kept():
    for f in files():
        j = json.loads(f.read_text(encoding="utf-8"))
        for en, tr in j["strings"].items():
            assert sorted(PH.findall(en)) == sorted(PH.findall(tr)), (f.stem, en, tr)


def test_drafts_are_labelled_and_counted():
    for f in files():
        j = json.loads(f.read_text(encoding="utf-8"))
        n = sum(v == "ai-draft" for v in j["source_of"].values())
        assert n == j["from_ai_draft"], f.stem
        assert "not yet checked by a native speaker" in j["status"]


def test_plural_forms_valid():
    for f in files():
        j = json.loads(f.read_text(encoding="utf-8"))
        for en, forms in (j.get("plurals") or {}).items():
            assert en in j["strings"], (f.stem, en)
            assert set(forms) <= CATS and "other" in forms, (f.stem, en)
            for c, t in forms.items():
                assert "{0}" in t or c in ("zero", "one", "two"), (f.stem, en, c)


def test_no_stray_english_in_non_latin_scripts():
    latin = re.compile(r"[A-Za-z]{3,}")
    for iso in ("hin", "guj", "ben", "urd", "arb", "prs", "pbt", "cmn", "amh", "rus"):
        j = json.loads((UI / f"{iso}.json").read_text(encoding="utf-8"))
        for en, tr in j["strings"].items():
            src = {w.lower() for w in latin.findall(en)}
            bad = [w for w in latin.findall(tr) if w.lower() not in src]
            assert not bad, (iso, en, tr, bad)
