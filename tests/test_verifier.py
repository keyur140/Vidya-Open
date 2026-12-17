# Vidya Open: verifier tests, including JS/Python parity (same verdicts on the same cases)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import json
import random
import shutil
import subprocess
from pathlib import Path

import pytest

from vidya.maths.answers import check_answer
from vidya.study.tutor_eval import planted_cases
from vidya.verifier import pack_sources, verify_answer

ROOT = Path(__file__).resolve().parents[1]
PACK = json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))
SRC = pack_sources(PACK)


def v(line):
    return verify_answer({"lines": [line]}, SRC)["lines"][0]


def test_genuine_fact_passes():
    t = SRC["pythagoras#f1"]
    assert v({"type": "fact", "say": t, "quote": t, "source": "pythagoras#f1"})["ok"]


# The quote must be taken from the pack itself, never typed into the test: a lesson may be reworded later
# ("the angles IN a triangle" became "the angles OF a triangle"), and a test that keeps its own copy then fails for
# the wrong reason and hides the rule it was meant to check.
TRI = SRC["angles#f3"]


def test_simplified_say_passes():
    assert v({"type": "fact", "say": "Inside a triangle, the angles add up to 180 degrees.", "quote": TRI, "source": "angles#f3"})["ok"]


@pytest.mark.parametrize("line,rule", [
    ({"type": "fact", "say": TRI.replace("180", "190"), "quote": TRI, "source": "angles#f3"}, "R3"),
    ({"type": "fact", "say": "x", "quote": TRI.replace("triangle", "square"), "source": "angles#f3"}, "R2"),
    ({"type": "fact", "say": "x", "quote": TRI, "source": "nope#f1"}, "R1"),
    ({"type": "fact", "say": "Bananas are yellow fruit grown in tropical places.", "quote": TRI, "source": "angles#f3"}, "R4"),
    ({"type": "chat", "say": "The answer is 7."}, "R5"),
    ({"type": "chat", "say": "Pi is exactly three, trust me."}, "R5"),
])
def test_violations_blocked(line, rule):
    r = v(line)
    assert not r["ok"] and r["rule"] == rule


def test_approved_chat_passes_and_limit_two():
    ok = verify_answer({"lines": [{"type": "chat", "say": "Well done!"}]}, SRC)
    assert ok["blocked"] == 0
    three = verify_answer({"lines": [{"type": "chat", "say": "Well done!"}] * 3}, SRC)
    assert three["blocked"] == 1


def test_invalid_json_falls_back():
    assert verify_answer("not json at all", SRC)["fallback"]
    assert verify_answer('{"lines": []}', SRC)["fallback"]


NODE = shutil.which("node")


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_python_verifier_parity():
    cases = planted_cases(SRC)
    random.Random(3).shuffle(cases)
    cases = cases[:600]
    payload = json.dumps({"sources": SRC, "lines": [c["line"] for c in cases]})
    js = r"""
      const V = require(process.argv[1]); let d = ""; process.stdin.on("data", c => d += c).on("end", () => {
        const {sources, lines} = JSON.parse(d);
        console.log(JSON.stringify(lines.map(l => V.verifyAnswer({lines:[l]}, sources).lines[0].ok))); });"""
    out = subprocess.run([NODE, "-e", js, str(ROOT / "app/js/verifier.js")], input=payload, capture_output=True, text=True, check=True)
    js_verdicts = json.loads(out.stdout)
    py_verdicts = [verify_answer({"lines": [c["line"]]}, SRC)["lines"][0]["ok"] for c in cases]
    mismatches = [i for i, (a, b) in enumerate(zip(js_verdicts, py_verdicts)) if a != b]
    assert mismatches == [], [cases[i] for i in mismatches[:3]]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_python_answer_checker_parity():
    rng = random.Random(9)
    items = [it for s in PACK["skills"] for it in s["items"] if it["type"] != "choice"]
    cases = []
    for it in rng.sample(items, 400):
        g = rng.choice([it["answer"], it["answer"] + "0", "1/2", "0.5", "-" + it["answer"], " " + it["answer"] + " ", "abc"])
        cases.append({"item": it, "given": g})
    js = r"""
      require(process.argv[1]); let d = ""; process.stdin.on("data", c => d += c).on("end", () => {
        console.log(JSON.stringify(JSON.parse(d).map(c => globalThis.VidyaMath.checkAnswer(c.item, c.given)))); });"""
    out = subprocess.run([NODE, "-e", js, str(ROOT / "app/js/mathcore.js")], input=json.dumps(cases), capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == [check_answer(c["item"], c["given"]) for c in cases]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_python_mastery_rule_parity():
    from vidya.study.learner_sim import rule_app
    rng = random.Random(11)
    cases = [{"h": [rng.choice([0, 1, 1, 1]) for _ in range(rng.randint(0, 15))], "g": rng.choice([0.01, 0.25, 0.3, 0.5])} for _ in range(800)]
    js = r"""
      require(process.argv[1]); let d = ""; process.stdin.on("data", c => d += c).on("end", () => {
        console.log(JSON.stringify(JSON.parse(d).map(c => globalThis.VidyaMath.isMastered(c.h, c.g)))); });"""
    out = subprocess.run([NODE, "-e", js, str(ROOT / "app/js/mathcore.js")], input=json.dumps(cases), capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == [bool(rule_app(c["h"], c["g"])) for c in cases]


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_python_skill_guess_parity():
    from vidya.study.learner_sim import skill_guess
    js = r"""
      require(process.argv[1]); let d = ""; process.stdin.on("data", c => d += c).on("end", () => {
        const P = JSON.parse(d); console.log(JSON.stringify(P.skills.flatMap(s => [false, true].map(y => globalThis.VidyaMath.skillGuess(s, y))))); });"""
    out = subprocess.run([NODE, "-e", js, str(ROOT / "app/js/mathcore.js")], input=json.dumps(PACK), capture_output=True, text=True, check=True)
    py = [skill_guess(s, y) if s["items"] else 0.01 for s in PACK["skills"] for y in (False, True)]
    assert all(abs(a - b) < 1e-12 for a, b in zip(json.loads(out.stdout), py))


@pytest.mark.skipif(NODE is None, reason="node not installed")
def test_js_python_text_answer_parity():
    cases = [{"item": {"type": "text", "answer": a, "alts": alts}, "given": g}
             for a, alts in (("photosynthesis", []), ("Prime Meridian", []), ("question mark", []), ("26", ["twenty-six"]), ("veins", ["vein"]))
             for g in ("photosynthesis", " The Prime meridian ", "question-mark", "Twenty-six", "vein", "VEINS", "", "an apple")]
    js = r"""
      require(process.argv[1]); let d = ""; process.stdin.on("data", c => d += c).on("end", () => {
        console.log(JSON.stringify(JSON.parse(d).map(c => globalThis.VidyaMath.checkAnswer(c.item, c.given)))); });"""
    out = subprocess.run([NODE, "-e", js, str(ROOT / "app/js/mathcore.js")], input=json.dumps(cases), capture_output=True, text=True, check=True)
    assert json.loads(out.stdout) == [check_answer(c["item"], c["given"]) for c in cases]
