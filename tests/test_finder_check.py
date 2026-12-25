# Lesson finder, confirmatory set (decision D72 addendum 1): the draw and the fixed keeping rules, on an invented build
# and invented searches. No real search, no real draw: another seed is used here.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "confirmatory"))
import finder_check as F   # noqa: E402


def _world(tmp_path, monkeypatch):
    """An invented build of 60 lessons, and the program's folders turned to a temporary place."""
    build = tmp_path / "build"
    (build / "app" / "packs").mkdir(parents=True)
    for p in range(3):
        skills = [{"id": f"s{p}_{i:02d}", "title": f"Lesson {p} {i}", "ages": "9-11", "summary": "made up", "objectives": ["made up"]} for i in range(20)]
        (build / "app" / "packs" / f"pack{p}-en.json").write_text(json.dumps({"title": f"Subject {p}", "skills": skills}))
    data = tmp_path / "data"
    data.mkdir()
    (data / "dev_queries.json").write_text(json.dumps({"queries": [["an old search", "s0_00", "everyday"]]}))
    monkeypatch.setattr(F, "DATA", data)
    monkeypatch.setattr(F, "SEED", 11)
    return build, data, tmp_path / "writer"


def _rows(tasks, change=None):
    rows = []
    for t in tasks:
        q = "q" + "".join("abcdefghij"[int(c)] for c in str(t["task"]))          # letters only, different for every task
        rows.append({"task": t["task"], "kind": t["kind"], "lesson": t["lesson"], "query": q if t["kind"] == "prefix" else q + " words"})
    for i, v in (change or {}).items():
        rows[i].update(v)
    return rows


def test_the_draw_is_fixed_by_the_seed_and_draws_no_lesson_twice_within_a_kind(tmp_path, monkeypatch):
    build, data, writer = _world(tmp_path, monkeypatch)
    F.draw(build, writer)
    first = (data / "confirmatory_draw.json").read_text()
    F.draw(build, writer)
    assert (data / "confirmatory_draw.json").read_text() == first
    d = json.loads(first)
    assert [t["task"] for t in d["tasks"]] == list(range(1, 105))
    for kind, (kept, drawn) in F.KINDS.items():
        ls = [t["lesson"] for t in d["tasks"] if t["kind"] == kind]
        assert len(ls) == drawn > kept and len(set(ls)) == drawn
    assert {x["id"] for x in json.loads((writer / "lessons.json").read_text())} == {f"s{p}_{i:02d}" for p in range(3) for i in range(20)}
    assert sum(k for k, _ in F.KINDS.values()) == 80          # the numbers of the development set


def test_the_keeping_rules(tmp_path, monkeypatch):
    build, data, writer = _world(tmp_path, monkeypatch)
    F.draw(build, writer)
    tasks = json.loads((data / "confirmatory_draw.json").read_text())["tasks"]
    ev = [i for i, t in enumerate(tasks) if t["kind"] == "everyday"]
    pf = [i for i, t in enumerate(tasks) if t["kind"] == "prefix"]
    rows = _rows(tasks, {ev[0]: {"query": "An Old Search "},            # a development search (case and spaces do not hide it)
                         ev[1]: {"query": None, "reason": "nothing fits"},
                         ev[2]: {"query": "x" * 61},
                         ev[3]: {"lesson": "another lesson"},
                         ev[5]: {"query": "  SAME words "}, ev[6]: {"query": "same words"},
                         pf[0]: {"query": "two words"}, pf[1]: {"query": "ab"}})
    (writer / "out.json").write_text(json.dumps(rows))
    F.assemble(writer / "out.json")
    q = json.loads((data / "confirmatory_queries.json").read_text())
    why = {x["task"]: x["why"] for x in q["left_out"]}
    assert why[tasks[ev[0]]["task"]] == "the same as a development search"
    assert why[tasks[ev[1]]["task"]].startswith("the writer found no sensible search")
    assert why[tasks[ev[2]]["task"]] == "empty or longer than 60 characters"
    assert why[tasks[ev[3]]["task"]] == "the writer's row does not fit the task"
    assert why[tasks[ev[6]]["task"]] == "the same as an earlier search of this set"
    assert why[tasks[pf[0]]["task"]] == why[tasks[pf[1]]["task"]] == "a partial word must be one word of 3 to 6 letters"
    assert ["same words", tasks[ev[5]]["lesson"], "everyday"] in q["queries"]          # kept in lower case, without the spaces
    assert q["kept_per_kind"] == {k: v[0] for k, v in F.KINDS.items()} and len(q["queries"]) == 80
    spare = [x for x in q["left_out"] if x["why"].startswith("spare")]
    assert len(spare) == 24 - 7                               # 24 spare tasks, 7 of them used up by the rows left out above
    kept_tasks = [next(t["task"] for t in tasks if t["lesson"] == l and t["kind"] == k) for _, l, k in q["queries"]]
    assert kept_tasks == sorted(kept_tasks)                   # draw order
    assert (data / "confirmatory_writer_output.json").read_bytes() == (writer / "out.json").read_bytes()


def test_a_kind_that_ends_short_gets_further_lessons_once(tmp_path, monkeypatch):
    build, data, writer = _world(tmp_path, monkeypatch)
    F.draw(build, writer)
    tasks = json.loads((data / "confirmatory_draw.json").read_text())["tasks"]
    qs = [i for i, t in enumerate(tasks) if t["kind"] == "question"]
    rows = _rows(tasks, {i: {"query": None, "reason": "made-up gap"} for i in qs[:6]})    # 14 drawn, 6 without a search: 8 of 10
    (writer / "out.json").write_text(json.dumps(rows))
    with pytest.raises(SystemExit):
        F.assemble(writer / "out.json")
    with pytest.raises(SystemExit):
        F.score(build)                                        # a short set is never scored
    F.extra(build, writer)
    e = json.loads((data / "confirmatory_draw_extra.json").read_text())
    first = {t["lesson"] for t in tasks if t["kind"] == "question"}
    assert e["seed"] == F.SEED + 1 and e["missing_per_kind"] == {"question": 2}
    assert [t["task"] for t in e["tasks"]] == [105, 106, 107, 108] and all(t["kind"] == "question" and t["lesson"] not in first for t in e["tasks"])
    (writer / "out2.json").write_text(json.dumps(_rows(e["tasks"])))
    F.assemble(writer / "out.json", writer / "out2.json")
    q = json.loads((data / "confirmatory_queries.json").read_text())
    assert q["kept_per_kind"]["question"] == 10 and len(q["queries"]) == 80 and "second_writer_output_sha256" in q
    with pytest.raises(SystemExit):
        F.extra(build, writer)                                # no third round
