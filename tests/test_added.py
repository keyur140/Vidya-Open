# Vidya Open: tests for content added after the registration freeze (plan section 6d-5) and for curriculum views (6e)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "added_content"))


def _added():
    return [(json.loads(f.read_text(encoding="utf-8"))) for f in sorted((ROOT / "data" / "added" / "lessons").glob("*.json"))]


def test_frozen_english_packs_are_untouched():
    """Added content changes no English pack of 0.1.0. Release 0.2.0 (D76) may change only the version field and the fact
    check of each lesson, and only to the result of a registered run: the run of 18 December 2026 for the starter lessons,
    Study 4b (runs/oak/crosscheck.jsonl) for the England lessons."""
    sys.path.insert(0, str(ROOT / "scripts" / "release"))
    sys.path.insert(0, str(ROOT / "scripts"))
    from frozen_parts_record import parts
    import attach_registered_check as arc
    from vidya import oak_courses
    from vidya.oak_crosscheck import lesson_results
    rec = json.loads((ROOT / "data" / "added" / "frozen_packs_0.1.0.json").read_text(encoding="utf-8"))["files"]
    rec_parts = json.loads((ROOT / "data" / "added" / "frozen_packs_0.1.0_parts.json").read_text(encoding="utf-8"))["files"]
    assert len(rec) >= 70 and set(rec) == set(rec_parts)
    rows, cross, base = None, None, None
    for name, sha in rec.items():
        b = (ROOT / "packs" / name).read_bytes()
        if hashlib.sha256(b).hexdigest() == sha:
            continue
        pack = json.loads(b)
        now = parts(pack)
        assert now["content"] == rec_parts[name]["content"], f"{name}: more than the version and the fact check changed"
        if now["checks"] == rec_parts[name]["checks"]:
            continue
        if name.startswith("oak-"):
            if cross is None:
                cross = lesson_results()
                base = {}
                for line in (ROOT / "data" / "oak" / "lessons.jsonl").read_text(encoding="utf-8").split("\n"):
                    if line.strip():
                        s, _ = oak_courses._skill(json.loads(line))
                        base.setdefault(s["id"], s)
            for s in pack["skills"]:
                want = json.loads(json.dumps(base[s["id"]]))
                oak_courses.label(want, cross.get(s["id"], {}))
                assert s["verification"] == want["verification"], (name, s["id"])
        else:
            rows = rows or arc.load_rows()
            for s in pack["skills"]:
                assert s["verification"] == arc.verification(pack["id"], s, rows), (name, s["id"])


def test_added_lessons_pass_the_shape_checks_and_ids_are_new():
    import gen_lessons as g
    old = set(json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["existing_ids"])
    ids = []
    for doc in _added():
        for l in doc["lessons"]:
            assert g.check_lesson(l) == [], (doc["field"], l["id"])
            ids.append(l["id"])
    assert ids and len(ids) == len(set(ids)) and not (set(ids) & old)


def test_added_packs_rebuild_to_the_same_lessons(tmp_path, monkeypatch):
    from vidya.subjects import added
    monkeypatch.setattr(added, "write_json", lambda p, obj, pretty=True: Path(tmp_path / Path(p).name).write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True), encoding="utf-8"))
    out = added.build(out_dir=tmp_path)
    assert out and all(all(v["gates"].values()) for v in out.values())
    strip = lambda p: [{k: v for k, v in s.items() if k not in ("verification", "review")} for s in p["skills"]]
    for sid in out:
        built = json.loads((tmp_path / f"{sid}-en.json").read_text(encoding="utf-8"))
        shipped = json.loads((ROOT / "packs" / f"{sid}-en.json").read_text(encoding="utf-8"))
        assert strip(built) == strip(shipped), sid


def test_added_lessons_are_never_shown_without_the_fact_check():
    n = 0
    for f in sorted((ROOT / "packs").glob("plus*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        assert p["requires_verification"] is True and p["added_after_freeze"]["rule"].startswith("registered plan section 6d-5")
        for s in p["skills"]:
            n += 1
            assert s["verification"]["status"] in ("held", "verified", "conflict")
            if s["verification"]["status"] == "verified":
                assert s["verification"]["n_min_publishers"] >= 3
    assert n > 0


def test_every_field_has_a_lesson_at_every_level():
    have = set()
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        if not p["id"].startswith("oak"):
            have |= {(s["field"], int(s["level"])) for s in p["skills"]}
    fields = [t["detailed"] for t in json.loads((ROOT / "data" / "taxonomy" / "isced_f_2013.json").read_text(encoding="utf-8"))]
    missing = [(f, lv) for f in fields for lv in range(9) if (f, lv) not in have]
    assert not missing, missing[:10]


def test_curriculum_views_keep_the_preset_rule_and_copy_no_codes_without_a_licence():
    from vidya import curriculum_merge, curriculum_views
    assert curriculum_views.TOPIC_MIN == curriculum_merge.TOPIC_MIN == 0.30 and curriculum_views.TOP_K == 3
    for f in sorted((ROOT / "data" / "curricula").glob("*.json")):
        c = json.loads(f.read_text(encoding="utf-8"))
        sd = c["source_document"]
        # a fingerprint of the source: one document hash, or a hash per document/program, or an open API address (D69)
        assert c["licence"] and c["status"].startswith("exploratory") and (sd.get("sha256") or sd.get("api") or sd.get("sitemap")
               or all(isinstance(x, dict) and x.get("sha256") for x in sd.get("documents") or sd.get("programs") or sd.get("books") or sd.get("pages") or [{}])), f.name
        if c.get("text_in_cache"):                            # wording whose licence is not confirmed stays in the local cache (D69)
            assert c["text_in_cache"].startswith("data/_cache/") and all("topic" not in t and t["label"] for t in c["topics"]), f.name
        else:
            assert all(t["topic"] for t in c["topics"]), f.name
        assert all(0 <= t["isced_level"] <= 8 and len(t["field"]) == 4 for t in c["topics"]), f.name
        if c["country"] == "SG":                              # all rights reserved: topic order only, no official codes
            assert all("code" not in t for t in c["topics"])
        if c["country"] == "US":
            assert c["required_notice"].startswith("© Copyright 2010. National Governors Association")
            assert len({t["code"] for t in c["topics"]}) == len(c["topics"])


def test_a_taught_term_is_taught_by_one_lesson_only():
    """Term rule of the own review (18 Dec 2026): like the 0.1.0 lessons, a taught term (gap answer, any accepted
    spelling) belongs to one lesson. Allowed repeats are recorded with a reason in data/added/term_exceptions.json."""
    import term_plan
    out = term_plan.main()
    assert out["plan"] == {}, sorted(out["plan"])[:10]


def test_no_two_added_lessons_share_a_title_or_a_whole_sentence():
    import term_check
    term_check.main([])
    data = json.loads((ROOT / "runs" / "added" / "term_check.json").read_text(encoding="utf-8"))
    assert data["D_same_title"] == [] and data["C_identical_sentence"] == [] and data["B_same_field_adjacent_level_same_term"] == []


def test_added_lesson_is_verified_only_when_every_current_fact_is_verified(tmp_path):
    """Same gate as the 0.1.0 packs: all facts verified by the frozen checker, and a stored result counts only for the
    exact fact text it was run on (a corrected fact falls back to "held")."""
    from vidya.subjects import added
    lessons = added.load()[:3]
    skills = [{"id": l["id"], "verification": {"status": "held"}} for l in lessons]

    def row(l, k, status, raw=None):
        return {"fact_id": f"{l['field']}:{l['level']}#f{k + 1}", "raw": raw or l["facts"][k], "fact": "x", "status": status, "planted_false": False,
                "n_publishers": 3 if status == "verified" else 0, "checked_utc": "2026-12-18T00:00:00Z", "publishers_supporting": [], "supports": []}
    res = [row(lessons[0], 0, "verified"), row(lessons[0], 1, "verified"),
           row(lessons[1], 0, "verified"), row(lessons[1], 1, "held"),
           row(lessons[2], 0, "verified"), row(lessons[2], 1, "verified", raw="an older wording of this fact")]
    f = tmp_path / "fact_verification.json"
    f.write_text(json.dumps(res), encoding="utf-8")
    added.attach_verification(lessons, skills, f)
    assert [s["verification"]["status"] for s in skills] == ["verified", "held", "held"]
    assert [s["verification"]["n_verified"] for s in skills] == [2, 1, 1]


def test_an_added_pack_that_only_waits_is_not_saved_at_install():
    """Decision D71. The app's index says for every added pack how many lessons it has and how many a learner may open.
    A pack in which none may be opened is of use only to a reviewer: it is not in the list of files saved at install
    (the app fetches it for a reviewer), and it stays in the list of English packs."""
    from vidya import build_app
    app = ROOT / "app"
    index = {x["id"]: x for x in json.loads((app / "data" / "packs_index.json").read_text(encoding="utf-8"))}
    ver = json.loads((app / "version.json").read_text(encoding="utf-8"))
    start = json.loads((app / "data" / "packs.json").read_text(encoding="utf-8"))
    n = 0
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        x, name = index[p["id"]], f"packs/{p['id']}.json"
        if not p.get("added_after_freeze"):
            assert "added" not in x and name in ver["files"]              # the starter and course packs are untouched by this rule
            continue
        n += 1
        shown = sum(1 for s in p["skills"] if build_app.learner_may_open(p, s))
        assert x["added"] is True and x["lessons"] == len(p["skills"]) and x["lessons_shown"] == shown
        assert p["id"] in start
        assert (name in ver["extra"] and name not in ver["files"]) if shown == 0 else (name in ver["files"] and name not in ver["extra"])
    assert n > 0


def test_the_install_list_follows_the_index(tmp_path):
    """The same rule on a small made-up app: the pack with a lesson a learner may open is saved at install, the pack that
    only waits is not, and without an index every English pack is saved at install as before."""
    from vidya import build_app
    app = tmp_path / "app"
    (app / "packs").mkdir(parents=True); (app / "data").mkdir()
    for i in ("one-en", "two-en", "three-en"):
        (app / "packs" / f"{i}.json").write_text(json.dumps({"id": i}), encoding="utf-8")
    (app / "index.html").write_text("<!doctype html>", encoding="utf-8")
    v0 = build_app.write_version(app_dir=app, notes=[])
    assert {f"packs/{i}.json" for i in ("one-en", "two-en", "three-en")} <= set(v0["files"]) and not v0["extra"]
    (app / "data" / "packs_index.json").write_text(json.dumps([
        {"id": "one-en"}, {"id": "two-en", "added": True, "lessons": 5, "lessons_shown": 0}, {"id": "three-en", "added": True, "lessons": 5, "lessons_shown": 1}]), encoding="utf-8")
    v = build_app.write_version(app_dir=app, notes=[])
    assert set(v["extra"]) == {"packs/two-en.json"}
    assert {"packs/one-en.json", "packs/three-en.json", "index.html", "data/packs_index.json"} <= set(v["files"])
    assert v["digest"] != v0["digest"]


def test_the_rule_for_what_a_learner_may_open_matches_the_app():
    """build_app.learner_may_open is the app's rule `verified` (app/js/app.js) without approvals made on one device."""
    from vidya import build_app
    pack, free = {"requires_verification": True}, {"requires_verification": False}
    lesson = lambda status, review=None: {"verification": {"status": status}, **({"review": review} if review else {})}
    assert build_app.learner_may_open(free, lesson("held"))
    assert build_app.learner_may_open(pack, lesson("verified")) and build_app.learner_may_open(pack, lesson("official-curriculum"))
    assert not build_app.learner_may_open(pack, lesson("held")) and not build_app.learner_may_open(pack, lesson("conflict"))
    assert build_app.learner_may_open(pack, lesson("held", {"facts": "approved", "reviewer": "A Teacher"}))
    assert not build_app.learner_may_open(pack, lesson("held", {"facts": "approved", "reviewer": ""}))
    js = (ROOT / "app" / "js" / "app.js").read_text(encoding="utf-8")
    assert 'const verified = (p, s) => !p.requires_verification || (s.verification && s.verification.status === "verified") || official(s) || expertOk(s);' in js
    assert 'const official = (s) => !!(s.verification && /^official-/.test(s.verification.status || ""));' in js
