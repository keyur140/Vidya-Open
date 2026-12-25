# Vidya Open: tests for the topic packs, the lessons written for open-curriculum topics (decision D69, plan section 6d-5)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import functools
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "added_content"))
RESULTS = ROOT / "runs" / "verify3_gaps" / "fact_verification.json"


@functools.lru_cache(maxsize=1)
def _packs() -> tuple:
    return tuple(json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "packs").glob("topics-*.json")))


pytestmark = pytest.mark.skipif(not any((ROOT / "packs").glob("topics-*.json")), reason="no topic packs in this copy")


def test_topic_lessons_are_never_shown_without_the_fact_check():
    """A lesson is "verified" only when every one of its facts was verified by 3 publisher families with the text it has
    now; everything else is "held", which the app hides from learners."""
    from vidya.subjects import topics
    res = topics.load_verification(RESULTS)                 # the full file, or the gzip copy that the repository holds
    n = shown = 0
    for p in _packs():
        assert p["requires_verification"] is True and p["added_after_freeze"]["rule"].startswith("registered plan section 6d-5")
        assert p["language"] == "eng" and p["topics"]["lessons"] == len(p["skills"])
        for s in p["skills"]:
            n += 1
            v = s["verification"]
            assert v["status"] in ("held", "verified")
            if v["status"] == "verified":
                shown += 1
                assert v["n_facts"] == v["n_verified"] == len(s["facts"]) and v["n_min_publishers"] >= 3
                for k, f in enumerate(s["facts"]):
                    r = res[f"{s['added']['ref']}#f{k + 1}"]
                    assert r["status"] == "verified" and r["n_publishers"] >= 3 and not r["contradictions"]
                    assert r["fact"] == f, "the result is for another wording of this fact"
        assert p["topics"]["lessons_verified"] == sum(s["verification"]["status"] == "verified" for s in p["skills"])
        assert p["topics"]["lessons_shown"] == sum(topics.shown(s) for s in p["skills"]) >= p["topics"]["lessons_verified"]
        for s in p["skills"]:                               # the only other way to a learner: a named expert's approval of this exact text
            if s.get("review"):
                assert s["review"]["facts"] == "approved" and s["review"]["reviewer"] and s["review"]["date"]
                assert not any(f["status"] == "conflict" for f in s["verification"].get("facts") or [])
    assert n > 0 and shown <= n


def test_topic_lesson_ids_are_new_and_used_once():
    ids = [s["id"] for p in _packs() for s in p["skills"]]
    other = {s["id"] for f in sorted((ROOT / "packs").glob("*-en.json")) for s in json.loads(f.read_text(encoding="utf-8"))["skills"]}
    assert len(ids) == len(set(ids)) and not (set(ids) & other)
    assert len({p["id"] for p in _packs()}) == len(_packs())
    for p in _packs():                                      # one field and one level in a pack, and the id says which
        assert p["id"] == f"topics-{p['isced_fields'][0]}-{p['isced_levels'][0]}"
        assert all(s["field"] == p["isced_fields"][0] and s["level"] == p["isced_levels"][0] for s in p["skills"])


def test_every_topic_lesson_is_in_the_log_with_its_fingerprint():
    from vidya.apply_verification import lesson_fingerprint
    log = json.loads((ROOT / "data" / "topics" / "additions.json").read_text(encoding="utf-8"))
    assert log["columns"] == ["pack", "lesson", "ref", "lesson_sha256"] and log["rule"] == "plan section 6d-5 (D45)"
    mine = [[p["id"], s["id"], s["added"]["ref"], lesson_fingerprint(s)] for p in _packs() for s in p["skills"]]
    assert sorted(mine) == sorted(log["additions"]) and log["lessons"] == len(mine)
    assert log["lessons_verified"] == sum(p["topics"]["lessons_verified"] for p in _packs())
    assert log["lessons_shown"] == sum(p["topics"]["lessons_shown"] for p in _packs())
    assert len({r[2] for r in mine}) == len(mine)          # one lesson per reference


def test_topic_packs_have_the_content_fingerprint_they_state():
    from vidya.provenance import canonical_json, sha256_bytes
    for p in _packs()[::20]:
        assert p["content_sha256"] == sha256_bytes(canonical_json({"skills": p["skills"], "facts": p["facts"]})), p["id"]


def test_topic_packs_are_not_loaded_when_the_app_starts():
    """The app lists them from the index and fetches one when it is opened. What a learner can find or count before that
    (the finder's titles, the lesson index) holds only lessons a learner may open."""
    from vidya.subjects import topics
    app = ROOT / "app"
    ids = {p["id"] for p in _packs()}
    assert not (set(json.loads((app / "data" / "packs.json").read_text(encoding="utf-8"))) & ids)
    index = {x["id"]: x for x in json.loads((app / "data" / "packs_index.json").read_text(encoding="utf-8"))}
    ver = json.loads((app / "version.json").read_text(encoding="utf-8"))
    ok = set()
    for p in _packs():
        x = index[p["id"]]
        assert x["lazy"] is True and x["topics"] is True and x["language"] == "eng"
        assert x["lessons"] == len(p["skills"]) and x["lessons_verified"] == p["topics"]["lessons_verified"] and x["level"] == p["isced_levels"][0]
        assert x["lessons_shown"] == p["topics"]["lessons_shown"]
        assert f"packs/{p['id']}.json" in ver["extra"] and f"packs/{p['id']}.json" not in ver["files"]
        ok |= {(p["id"], s["id"]) for s in p["skills"] if topics.shown(s)}
    titles = json.loads((app / "data" / "topic_titles.json").read_text(encoding="utf-8"))
    assert {(t[0], t[1]) for t in titles} == ok and len(titles) == len(ok)
    assert not any(t[0] in ids for t in json.loads((app / "data" / "course_titles.json").read_text(encoding="utf-8")))
    li = json.loads((app / "data" / "lesson_index.json").read_text(encoding="utf-8"))
    listed = {x["id"] for x in li["packs"]} & ids
    assert listed == {pid for pid, _ in ok}


def test_the_app_copy_of_a_topic_pack_passes_its_own_fingerprint():
    from vidya.provenance import canonical_json, sha256_bytes
    for p in _packs()[::40]:
        a = json.loads((ROOT / "app" / "packs" / f"{p['id']}.json").read_text(encoding="utf-8"))
        assert a["content_sha256"] == sha256_bytes(canonical_json({"skills": a["skills"], "facts": a["facts"]})), p["id"]
        assert [s["id"] for s in a["skills"]] == [s["id"] for s in p["skills"]]
        assert [s["verification"]["status"] for s in a["skills"]] == [s["verification"]["status"] for s in p["skills"]]


def test_a_sample_of_topic_packs_rebuilds_to_the_same_bytes(tmp_path):
    """The stored drafts, corrections and moves give the same packs again (the three smallest and one of middle size)."""
    import build_topics
    by_size = sorted((ROOT / "packs").glob("topics-*.json"), key=lambda f: (f.stat().st_size, f.name))
    only = {f.stem for f in by_size[:3] + [by_size[len(by_size) // 2]]}
    out = build_topics.build(out_dir=tmp_path, only=only)
    assert set(out) == only
    for pid in only:
        assert hashlib.sha256((tmp_path / f"{pid}.json").read_bytes()).hexdigest() == hashlib.sha256((ROOT / "packs" / f"{pid}.json").read_bytes()).hexdigest(), pid


def test_a_topic_lesson_is_verified_only_when_every_current_fact_is_verified():
    from vidya.subjects import topics
    rows = [{"ref": f"w:r:{i}", "lesson": {"facts": [f"fact {i} a with [[term{i}]]", f"fact {i} b"]}} for i in range(4)]
    skills = [{"id": str(i), "verification": {"status": "held"}} for i in range(4)]

    def row(i, k, status, raw=None, n=3):
        return {"fact_id": f"w:r:{i}#f{k + 1}", "raw": raw or rows[i]["lesson"]["facts"][k], "fact": "x", "status": status, "planted_false": False,
                "n_publishers": n if status == "verified" else 0, "checked_utc": "2026-12-25T00:00:00Z", "publishers_supporting": [], "supports": []}
    res = {r["fact_id"]: r for r in [row(0, 0, "verified"), row(0, 1, "verified"), row(1, 0, "verified"), row(1, 1, "held"),
                                     row(2, 0, "verified"), row(2, 1, "verified", raw="an older wording of this fact"),
                                     row(3, 0, "verified"), row(3, 1, "conflict")]}
    count = {}
    topics.attach_verification(rows, skills, res, count)
    assert [s["verification"]["status"] for s in skills] == ["verified", "held", "held", "held"]
    assert [s["verification"]["n_verified"] for s in skills] == [2, 1, 1, 1]
    assert count == {"checked_as_it_is_now": 7, "checked_with_another_text": 1}
    assert any(f["status"] == "conflict" for f in skills[3]["verification"]["facts"])   # the app refuses an approval of such a lesson


def test_the_fact_check_results_are_read_from_the_gzip_copy_when_the_full_file_is_not_there(tmp_path):
    """The full result file is over GitHub's limit for one file, so the repository holds a gzip copy of it."""
    import gzip
    from vidya.subjects import topics
    rows = [{"fact_id": "w:r:1#f1", "raw": "a fact", "status": "held", "planted_false": False},
            {"fact_id": "w:r:1#f1-FALSE", "raw": "a wrong fact", "status": "held", "planted_false": True}]
    f = tmp_path / "fact_verification.json"
    assert topics.load_verification(f) == {}
    (tmp_path / "fact_verification.json.gz").write_bytes(gzip.compress(json.dumps(rows).encode("utf-8"), mtime=0))
    assert list(topics.load_verification(f)) == ["w:r:1#f1"]
    f.write_text(json.dumps(rows[:1] + [{**rows[0], "fact_id": "w:r:2#f1"}]), encoding="utf-8")
    assert list(topics.load_verification(f)) == ["w:r:1#f1", "w:r:2#f1"]          # the full file wins when both are there


def test_a_shipped_approval_of_a_named_expert_shows_a_topic_lesson_and_only_that_text(tmp_path, monkeypatch):
    """The second way of the rule (plan 6d-5): an approval in reviews/approvals.json, for the exact text that was read."""
    import build_topics
    from vidya.apply_verification import lesson_fingerprint
    from vidya.subjects import topics
    small = sorted((ROOT / "packs").glob("topics-*.json"), key=lambda f: (f.stat().st_size, f.name))
    pack = next(p for p in (json.loads(f.read_text(encoding="utf-8")) for f in small) if sum(not topics.shown(s) for s in p["skills"]) >= 2)
    a, b = [s for s in pack["skills"] if not topics.shown(s)][:2]
    assert not any(f["status"] == "conflict" for f in a["verification"].get("facts") or [])
    approvals = [{"pack": pack["id"], "lesson": a["id"], "kind": "facts", "reviewer": "Test Teacher", "role": "teacher", "date": "2026-12-25", "lesson_sha256": lesson_fingerprint(a)},
                 {"pack": pack["id"], "lesson": b["id"], "kind": "facts", "reviewer": "Test Teacher", "role": "teacher", "date": "2026-12-25", "lesson_sha256": "0" * 64}]
    monkeypatch.setattr(topics, "load_approvals", lambda: approvals)
    out = build_topics.build(out_dir=tmp_path, only={pack["id"]})
    built = {s["id"]: s for s in json.loads((tmp_path / f"{pack['id']}.json").read_text(encoding="utf-8"))["skills"]}
    assert built[a["id"]]["review"]["reviewer"] == "Test Teacher" and topics.shown(built[a["id"]])
    assert "review" not in built[b["id"]] and not topics.shown(built[b["id"]])          # another text: the approval does not count
    assert built[a["id"]]["verification"]["status"] == "held"                           # the fact check's own result is not changed
    assert out[pack["id"]]["lessons_shown"] == pack["topics"]["lessons_shown"] + 1
