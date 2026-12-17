# Vidya Open: tests for the Easy / Standard / Deep levels (D54).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
import glob
import json
from pathlib import Path

from vidya import levels
from vidya.easy_level import accept, numbers, split_sentences, target_grade

ROOT = Path(__file__).resolve().parents[1]


def _app_packs():
    for f in sorted(glob.glob(str(ROOT / "app/packs/*.json"))):
        yield json.loads(Path(f).read_text(encoding="utf-8"))


def _strings(x):
    if isinstance(x, str):
        yield x
    elif isinstance(x, dict):
        for v in x.values():
            yield from _strings(v)
    elif isinstance(x, list):
        for v in x:
            yield from _strings(v)


def test_deep_holds_no_text_only_valid_pointers():
    """Deep may never add a sentence: it holds indices and lesson ids only, and every index points inside the lesson."""
    for p in _app_packs():
        ids = {s["id"] for s in p["skills"]}
        for s in p["skills"]:
            d = (s.get("levels") or {}).get("deep")
            if not d:
                continue
            assert all(x in ids for x in d["prev"] + d["next"])
            assert all(isinstance(x, str) and x in ids for x in _strings(d))          # the only strings are lesson ids
            for pt in d["points"]:
                assert 0 <= pt["b"] < len(s["body"])
                assert all(0 <= k < len(s.get("glossary") or []) for k in pt["g"])
                assert all(0 <= k < len(s.get("mistakes") or []) for k in pt["m"])
                assert all(0 <= k < len(s.get("items") or []) for k in pt["q"])


def test_easy_text_only_from_gate_passed_rows():
    """Every Easy paragraph in the app is rebuilt from rows that passed the gate or were already easy, sentence by sentence."""
    for p in _app_packs():
        if p.get("translation"):
            continue
        ez = levels.easy_results(p["id"])
        for s in p["skills"]:
            for j, txt in ((s.get("levels") or {}).get("easy") or {}).items():
                sents = split_sentences(s["body"][int(j)])
                rows = [ez[s["id"]][(int(j), k)] for k in range(len(sents))]
                assert all(r["orig"] == x for r, x in zip(rows, sents))
                assert all(r["status"] in ("rewritten", "already easy") or r["easy"] == r["orig"] for r in rows)
                assert txt == " ".join(r["easy"] for r in rows)


def test_every_rewritten_row_passes_the_gate_again():
    """Re-check stored rows: a 'rewritten' row must still satisfy numbers, length and readability rules."""
    from vidya.readability import grade
    for f in glob.glob(str(ROOT / "runs/easy/*.jsonl")):
        for l in Path(f).read_text(encoding="utf-8").splitlines():
            r = json.loads(l)
            if r["status"] == "rewritten":
                assert numbers(r["orig"]) == numbers(r["easy"])
                from vidya.easy_level import mean_zipf
                assert (grade(r["easy"]) <= grade(r["orig"]) - 1.0 or grade(r["easy"]) <= r["target"]
                        or (grade(r["easy"]) <= grade(r["orig"]) and mean_zipf(r["easy"]) >= mean_zipf(r["orig"]) + 0.25))
                assert min(r["e_ab"], r["e_ba"]) >= 0.95 and r["c_any"] < 0.5


def test_gate_rules():
    same = {"rel": "same"}
    assert accept("Photosynthesis enables plants to synthesise glucose.", "In photosynthesis, plants make glucose.", same, ["photosynthesis"], 6)[0]
    assert not accept("There are eight planets.", "There are nine planets.", same, [], 2)[1] == "kept"
    assert accept("Mammals nourish offspring.", "Mammals feed babies.", {"rel": "adds"}, [], 2) == (False, "meaning not confirmed")
    assert accept("The compass rose shows directions.", "The compass shows the way.", same, ["compass rose"], 2) == (False, "subject word lost")
    assert numbers("eight planets, 1,000 stars") == numbers("8 planets and 1000 stars")
    assert target_grade("5-6") == 2 and target_grade("14-15") == 8


def test_tiers():
    assert levels.tier("5-6", 0) == "young" and levels.tier("11-12", 2) == "middle" and levels.tier("15-16", 3) == "older"
