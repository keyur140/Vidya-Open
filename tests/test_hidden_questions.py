# Vidya Open: unit tests for D59 build-time removal of questions the app cannot show.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
import json
from pathlib import Path

from vidya import levels

ROOT = Path(__file__).resolve().parents[1]


def _pack(*prompts, svg=None):
    return {"id": "t", "skills": [{"id": "s", "items": [{"id": f"i{k}", "prompt": p, **({"svg": svg} if svg else {})} for k, p in enumerate(prompts)]}]}


def test_bold_lost_is_removed_and_logged():
    pk, log = _pack("Correct the spelling of the word in bold. I like hte cat.", "What is 2 + 2?"), []
    assert levels.drop_broken_items(pk, log) == 1
    assert [i["id"] for i in pk["skills"][0]["items"]] == ["i1"] and log[0]["item"] == "i0"


def test_bold_that_is_marked_is_kept():
    pk = _pack("Correct the spelling of the word in bold. I like **hte** cat.")
    assert levels.drop_broken_items(pk) == 0


def test_picture_below_without_picture_is_removed_but_kept_with_one():
    assert levels.drop_broken_items(_pack("Which fact solves the problem shown below?")) == 1
    assert levels.drop_broken_items(_pack("Which fact solves the problem shown below?", svg="<svg/>")) == 0


def test_built_app_has_no_removed_question():
    rm = json.loads((ROOT / "runs/levels/hidden_questions.json").read_text())["removed"]
    gone = {(r["pack"], r["prompt"]) for r in rm}
    for f in (ROOT / "app/packs").glob("*.json"):
        pk = json.loads(f.read_text())
        for s in pk.get("skills") or []:
            for it in s.get("items") or []:
                assert (pk.get("id"), it.get("prompt")) not in gone
