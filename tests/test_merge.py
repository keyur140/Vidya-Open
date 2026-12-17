# Vidya Open: tests for one topic, many curricula (decision D48)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Planted cases with a scripted judge, so the RULES are tested without a model: same, adds, convention, contested,
factual conflict, judges that disagree (fail-safe), and the 'no learning left behind' count."""
from vidya import curriculum_merge as CM


class FakeJudge:
    """Scripted probabilities: table[(premise, hypothesis)] -> dict; default neutral."""
    def __init__(self, table):
        self.t = table

    def probs(self, pairs):
        return [self.t.get(p, {"entailment": 0.01, "neutral": 0.98, "contradiction": 0.01}) for p in pairs]


E = {"entailment": 0.99, "neutral": 0.005, "contradiction": 0.005}
C = {"entailment": 0.01, "neutral": 0.09, "contradiction": 0.90}


def L(key, cur, pts, level=1, field="0511"):
    return {"key": key, "pack": key.split("|")[0], "skill": key.split("|")[1], "title": "Water", "level": level, "field": field,
            "curriculum": cur, "curriculum_name": cur, "country": None, "points": pts, "text": "water boiling heat " + " ".join(pts)}


def both(a, b, v):
    return {(a, b): v, (b, a): v}


def test_relations_and_triage():
    same_a, same_b = "Water boils at 100 °C at sea level.", "At sea level water boils at 100 °C."
    j = FakeJudge({**both(same_a, same_b, E)})
    r = CM.relate([(same_a, same_b)], [j, j, j])[0]
    assert r["rel"] == "same"
    # numbers differ -> conflict even if judges say nothing
    r = CM.relate([("Water boils at 100 °C.", "Water boils at 90 °C.")], [FakeJudge({})] * 3)[0]
    assert r["rel"] == "conflict" and r["why"] == "numbers differ"
    # units that convert correctly are not a number conflict
    assert CM.numbers_agree("The track is 5 km long.", "The track is 3.107 miles long.") is True
    assert CM.numbers_agree("Water boils at 100 °C.", "Water boils at 212 °F.") is True
    # fail-safe: two judges entail, one does not -> never 'same'
    a, b = "Plants make food from light.", "Plants use light to make food."
    r = CM.relate([(a, b)], [FakeJudge(both(a, b, E)), FakeJudge(both(a, b, E)), FakeJudge({})])[0]
    assert r["rel"] != "same"
    # a single judge's contradiction is enough to hold
    r = CM.relate([(a, b)], [FakeJudge(both(a, b, E)), FakeJudge(both(a, b, E)), FakeJudge(both(a, b, C))])[0]
    assert r["rel"] == "conflict"
    # spelling variant is the same point
    r = CM.relate([("The colour of the sky is blue.", "The color of the sky is blue.")], [FakeJudge({})] * 3)[0]
    assert r["rel"] == "same" and r["why"] == "spelling variant"
    # triage
    A, B = L("x|1", "c1", ["p"], field="0222"), L("y|1", "c2", ["q"])
    assert CM.sort_conflict(A, B, "The border was drawn in 1947.", "The border was drawn in 1948.")["type"] == "contested"
    A2 = L("x|1", "c1", ["p"], level=1)
    B2 = L("y|1", "c2", ["q"], level=2)
    t = CM.sort_conflict(A2, B2, "Atoms cannot be split.", "Atoms are made of smaller particles.")
    assert t["type"] == "factual" and "simpler model" in t["note"]


def test_no_learning_left_behind_and_review_queue():
    a1, a2, a3 = "Water boils at 100 °C at sea level.", "Ice melts at 0 °C.", "Steam is water as a gas."
    b1, b2, b3 = "At sea level water boils at 100 °C.", "Ice melts at 4 °C.", "Water expands when it freezes."
    lessons = [L("own|w", "vidya", [a1, a2, a3]), L("oak|w", "england", [b1, b2, b3])]
    j = FakeJudge({**both(a1, b1, E)})
    r = CM.run(judges=[j, j, j], lessons=lessons, write=False)
    assert r["points_total"] == 6 and r["points_lost"] == 0
    st = r["_status"]
    assert st[("own|w", 0)] == "same" and st[("oak|w", 0)] == "same"
    assert st[("own|w", 1)] == "conflict" and st[("oak|w", 1)] == "conflict"      # 0 °C vs 4 °C is held, never merged
    assert st[("own|w", 2)] == "unique" and st[("oak|w", 2)] == "unique"          # nothing is dropped
    assert r["held_for_review"] == 1 and r["held_by_type"]["factual"] == 1
    assert r["held_by_strength"] == {"strong": 1, "weak": 0}                     # numbers that differ are always strong


def test_number_words_and_same_claim_rule():
    r = CM.relate([("There are eight planets in the solar system.", "There are nine planets in the solar system.")], [FakeJudge({})] * 3)[0]
    assert r["rel"] == "conflict" and r["why"] == "numbers differ"          # numbers written as words are compared too
    a, b = "Pluto is a planet.", "Pluto is a dwarf planet, not a planet."
    lessons = [L("own|p", "vidya", [a]), L("oak|p", "england", [b])]
    j = FakeJudge(both(a, b, C))
    assert CM.run(judges=[j, j, j], lessons=lessons, write=False)["held_by_strength"]["strong"] == 1
    a, b = "Electrons have a negative charge.", "Neutrons are found in the nucleus and have no charge."
    lessons = [L("own|e", "vidya", [a]), L("oak|e", "england", [b])]
    j = FakeJudge(both(a, b, C))
    r = CM.run(judges=[j, j, j], lessons=lessons, write=False)
    assert r["held_by_strength"] == {"strong": 0, "weak": 1} and r["points_lost"] == 0   # different things: held for reviewers, not shown


def test_lessons_of_one_curriculum_are_never_linked():
    lessons = [L("a|1", "vidya", ["Water boils at 100 °C."]), L("b|1", "vidya", ["Water boils at 100 °C."])]
    assert CM.match_topics(lessons) == []
