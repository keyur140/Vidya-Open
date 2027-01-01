# Vidya Open: unit tests (taxonomy, catalog, pack, checker, provenance, fetch parsers, atlas)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import hashlib
import json
from pathlib import Path

import pytest

from vidya import catalog, taxonomy
from vidya.fetch import sources as fs
from vidya.maths.answers import check_answer, extract_final_answer
from vidya.maths.checker import check_item
from vidya.maths.curriculum import SKILLS
from vidya.maths.generators import items_for
from vidya.provenance import merkle_root
from vidya.study import atlas

ROOT = Path(__file__).resolve().parents[1]
FIX = ROOT / "data" / "fixtures"
PACK = json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))


def test_taxonomy_known_answer_gates():
    s = taxonomy.build()
    assert all(s["gates"].values())
    assert s["fields_detailed"] == 80 and s["levels"] == 9 and s["languages"] >= 7800


def test_taxonomy_gate_fails_on_wrong_counts():
    with pytest.raises(taxonomy.GateFailure):
        taxonomy.known_answer_gates(taxonomy.isced_fields_flat()[:-1], taxonomy.ISCED_2011_LEVELS, taxonomy.languages_iso639_3())


def test_catalog_licence_gate():
    catalog.validate(catalog.load())
    bad = [{"id": "x", "name": "x", "url": "u", "licence": "CC BY-NC 4.0", "licence_class": "fully_open", "uses": ["app"]}]
    with pytest.raises(ValueError):
        catalog.validate(bad)
    bad2 = [{"id": "y", "name": "y", "url": "u", "licence": "CC BY-NC", "licence_class": "non_commercial", "uses": ["training"]}]
    with pytest.raises(ValueError):
        catalog.validate(bad2)


def test_curriculum_spans_age_zero_to_university():
    levels = {s["level"] for s in SKILLS}
    assert {0, 1, 2, 3, 6} <= levels
    assert any(s["ages"].startswith("0") for s in SKILLS)


def test_generators_deterministic():
    assert items_for("quadratics", 10, 5) == items_for("quadratics", 10, 5)
    assert items_for("quadratics", 10, 5) != items_for("quadratics", 10, 6)


def test_every_pack_item_independently_verified():
    items = [it for s in PACK["skills"] for it in s["items"]]
    assert len(items) > 2000
    bad = [it["id"] for it in items if not check_item(it)[0]]
    assert bad == []


def test_checker_catches_a_wrong_key():
    it = dict(PACK["skills"][10]["items"][0])
    it["answer"] = str(int(it["answer"]) + 1) if it["type"] == "int" else "999"
    assert not check_item(it)[0]


def test_pack_content_hash_matches():
    content = {"skills": PACK["skills"], "facts": PACK["facts"]}
    h = hashlib.sha256(json.dumps(content, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    assert h == PACK["content_sha256"]


@pytest.mark.parametrize("item,given,ok", [
    ({"type": "int", "answer": "12"}, "12", True), ({"type": "int", "answer": "12"}, " 12 ", True),
    ({"type": "int", "answer": "-3"}, "−3", True), ({"type": "frac", "answer": "3/4"}, "6/8", True),
    ({"type": "frac", "answer": "3/4"}, "0.75", True), ({"type": "frac", "answer": "1/3"}, "0.33", False),
    ({"type": "frac", "answer": "5/2"}, "2 1/2", True), ({"type": "dec", "answer": "28.3", "tol": 0.05}, "28.27", True),
    ({"type": "dec", "answer": "28.3", "tol": 0.05}, "28.4", False), ({"type": "choice", "answer": "Yes"}, "No", False),
    ({"type": "int", "answer": "5"}, "five", False), ({"type": "frac", "answer": "1/2"}, "1/0", False),
])
def test_answer_checking(item, given, ok):
    assert check_answer(item, given) is ok


def test_extract_final_answer():
    assert extract_final_answer("work\nANSWER: 3/4.") == "3/4"
    assert extract_final_answer("no answer here") is None


def test_merkle_root_known_values():
    e = hashlib.sha256(b"").hexdigest()
    assert merkle_root([]) == e
    a, b = hashlib.sha256(b"a").hexdigest(), hashlib.sha256(b"b").hexdigest()
    assert merkle_root([a, b]) == hashlib.sha256(bytes.fromhex(a) + bytes.fromhex(b)).hexdigest()
    assert merkle_root([a]) == a


def test_parse_sitematrix_fixture():
    recs, unmapped = fs.parse_sitematrix((FIX / "sitematrix_sample.json").read_bytes())
    langs = {(r["source"], r["language"]) for r in recs}
    assert ("wikipedia", "eng") in langs and ("wikibooks", "eng") in langs and ("wikipedia", "pus") in langs
    assert ("wikibooks", "pus") not in langs  # closed project excluded
    assert "xx-fake" in unmapped


def test_wiki_threshold():
    recs = [{"url": "a", "source": "wikipedia"}, {"url": "b", "source": "wikipedia"}, {"url": "c", "source": "wikipedia"}]
    kept = fs.apply_wiki_threshold(recs, {"a": 20000, "b": 50}, threshold=10000)
    assert [r["url"] for r in kept] == ["a"]


def test_parse_kiwix_fixture():
    recs = fs.parse_kiwix_opds((FIX / "kiwix_sample.xml").read_bytes())
    assert {r["language"] for r in recs} == {"eng", "spa", "fra", "deu"}
    khan = [r for r in recs if r["language"] == "spa"][0]
    assert khan["kind"] == "structured"
    assert atlas.licence_of(khan, {}) == "non_commercial"


def test_parse_gutenberg_fixture():
    recs = fs.parse_gutenberg_catalog((FIX / "gutenberg_sample.csv").read_bytes())
    keys = {(r["language"], r["field"], tuple(r["levels"])) for r in recs}
    assert ("eng", "0541", (3, 4, 5, 6)) in keys        # QA -> mathematics
    assert ("fra", "0222", (3, 4, 5, 6)) in keys        # D -> history
    assert ("eng", "0232", (1,)) in keys                # children's literature -> level 1
    assert not any(r["field"] is None for r in recs)    # AE (general) skipped; Sound skipped


def test_locc_mapping():
    assert fs.locc_to_isced("QA") == "0541" and fs.locc_to_isced("RT") == "0913" and fs.locc_to_isced("AE") is None


def test_atlas_synthetic_validation():
    assert atlas.validate_synthetic(n_null=100)["passed"]


def test_learner_sim_known_answer_worlds():
    from vidya.study import learner_sim
    assert learner_sim.validate()["passed"]
    assert abs(learner_sim.exact_pure_guesser(0.0)) < 1e-12
    assert abs(learner_sim.exact_pure_guesser(1.0) - 1.0) < 1e-12


def test_curriculum_map_covers_all_80_fields():
    from vidya import curriculum_map
    r = curriculum_map.build()
    assert r["fields"] == 80 and all(r["gates"].values()) and r["topics"] > 500


def test_subject_packs_build_with_all_gates(tmp_path):
    from vidya.subjects import build_packs
    out = build_packs.build(out_dir=tmp_path)          # never into packs/: that would erase the verification records
    assert len(out) >= 9 and all(all(v["gates"].values()) for v in out.values())


def test_text_answers():
    it = {"type": "text", "answer": "photosynthesis", "alts": ["photo-synthesis"]}
    assert check_answer(it, " Photosynthesis ") and check_answer(it, "the photosynthesis") and not check_answer(it, "respiration")
    assert check_answer({"type": "text", "answer": "veins", "alts": []}, "vein")


def test_verify3_support_rules():
    from vidya import verify3 as V
    f, k, a = V.parse_fact("The largest planet in the solar system is [[Jupiter]].")
    assert V.support(f, k, a, "Jupiter is the largest planet in the Solar System.")[0] == "support"
    assert V.support(f, k, a, "Mars is a small planet; the largest volcano in the solar system is on Mars.")[0] != "support"
    f2, k2, a2 = V.parse_fact("Water boils at [[100]] degrees Celsius at sea level.")
    assert V.support(f2, k2, a2, "At sea level, water boils at 100 degrees Celsius.")[0] == "support"
    assert V.support(f2, k2, a2, "At sea level, water boils at 90 degrees Celsius exactly.")[0] in ("contradict", "none")
    f3, k3, a3 = V.parse_fact("Plants release [[oxygen]] during photosynthesis.")
    assert V.support(f3, k3, a3, "Plants do not release oxygen during photosynthesis at night.")[0] == "none"


def test_verify3_v4_numbers_and_contradictions():
    """D12: soft number words are not required; a missing number is not a contradiction; a rival number is."""
    from vidya import verify3 as V
    f, k, a = V.parse_fact("One kilogram is [[1000]] grams.")
    assert V.required_numbers(f) == {"1000"}
    assert V.support(f, k, a, "In the metric system, a kilogram is equal to 1,000 grams.")[0] == "support"
    f, k, a = V.parse_fact("One kilogram is [[1007]] grams.")
    assert V.support(f, k, a, "In the metric system, a kilogram is equal to 1,000 grams.")[0] == "contradict"
    f, k, a = V.parse_fact("The Second World War began in [[1939]].")
    assert V.support(f, k, a, "The Second World War began in 1941 when the war started.")[0] == "contradict"
    assert V.support(f, k, a, "The Second World War began with 60 million people affected.")[0] == "none"
    assert V.support(f, k, a, "The Second World War began in 1939.")[0] == "support"
    assert V.required_numbers("1 metre is 100 centimetres.") == {"1", "100"}      # a literal digit stays required


def test_verify3_v5_regressions():
    """D13: every false fact that an earlier checker version accepted is now a permanent regression test."""
    from vidya import verify3 as V
    cases = [
        ("The largest planet in the solar system is [[Jupiter]].", "Jupiter is the largest planet in the Solar System.", "support"),
        ("The largest planet in the solar system is [[Mars]].", "Mars has the largest dust storms in the Solar System, reaching speeds of over 160 km/h (100 mph) .", "none"),
        ("The largest planet in the solar system is [[Mars]].", "Mars is a small planet; the largest volcano in the solar system is on Mars.", "none"),
        ("The planet closest to the Sun is [[Neptune]].", "We know eight planets, beginning with Mercury closest to the Sun and extending outward to Neptune.", "none"),
        ("The planet closest to the Sun is [[Mercury]].", "Mercury is the planet closest to the Sun.", "support"),
        ("The largest ocean is the [[Indian]] Ocean.", "The Indian Ocean is the third-largest ocean in the world.", "none"),
        ("The largest ocean is the [[Pacific]] Ocean.", "The Pacific Ocean is the largest ocean on Earth.", "support"),
        ("The largest continent is [[Europe]].", "Russia is the largest country in Europe and spans the continent.", "none"),
        ("Blood vessels that carry blood away from the heart are [[nerves]].", "Arteries are blood vessels that carry blood away from the heart, and nerves control the rate.", "none"),
        ("Blood vessels that carry blood away from the heart are [[arteries]].", "Arteries are blood vessels that carry blood away from the heart.", "support"),
        ("The Sun is a [[planet]].", "The planets orbit the Sun in ellipses.", "none"),
        ("The Sun is a [[star]].", "The Sun is a star at the centre of the Solar System.", "support"),
        ("The equator is at [[0]] degrees latitude.", "If Earth were tilted by 5 degrees, the Sun would be at the equator at latitude 5.", "none"),
    ]
    for raw, sentence, want in cases:
        f, k, a = V.parse_fact(raw)
        assert V.support(f, k, a, sentence)[0] == want, (raw, sentence)
    long_menu = "Mars " + "menu item link " * 30 + "is the largest planet in the solar system"
    f, k, a = V.parse_fact("The largest planet in the solar system is [[Mars]].")
    assert V.support(f, k, a, long_menu)[0] == "none"          # S0: not a real sentence


def test_all_80_fields_have_a_lesson():
    import json
    from vidya.provenance import ROOT
    from vidya.subjects.content import SUBJECTS
    fields = {f["code"] if "code" in f else f.get("detailed") for f in json.loads((ROOT / "data/taxonomy/isced_f_2013.json").read_text())}
    covered = {l["field"] for s in SUBJECTS.values() for l in s["lessons"]} | {"0541", "0542"}       # maths pack covers 0541/0542
    assert len(covered) >= 80 and not ({f for f in fields if f and len(f) == 4} - covered)


def test_expert_review_gate_needs_name_date_and_exact_text():
    from vidya import apply_verification as A
    pack = {"id": "x-en"}
    skill = {"id": "l1", "title": "T", "body": ["b"], "facts": ["f"], "items": []}
    fp = A.lesson_fingerprint(skill)
    good = {"pack": "x-en", "lesson": "l1", "kind": "facts", "reviewer": "A Teacher", "date": "2026-12-01", "lesson_sha256": fp}
    assert A._review_for(pack, skill, [good], set())["facts"] == "approved"
    assert A._review_for(pack, skill, [{**good, "reviewer": ""}], set()) is None                  # no name, no approval
    assert A._review_for(pack, skill, [{**good, "lesson_sha256": "0" * 64}], set()) is None        # text changed after review
    assert A._review_for(pack, skill, [good], {"l1"}) is None                                      # never overrides a contradiction
    tr_pack = {"id": "x-hin", "translation": {"source_pack": "x-en"}}
    assert A._review_for(tr_pack, skill, [good], set())["facts"] == "approved"                     # facts approval carries to translations


def test_strict_family_rule_groups_us_agencies():
    from vidya import verify3 as V
    assert V.FAMILY_OF["nasa"] == V.FAMILY_OF["medlineplus"] == "US Government"
    from vidya.sources3.corpora import FAMILY
    assert FAMILY["usgov_seed"] == "US Government" and FAMILY["simplewiki"] == V.FAMILY_OF["wikipedia"] == "Wikimedia"


def test_translation_checks():
    from vidya import translate as T
    assert T.ascii_digits("١٢٣ और ४५") == "123 और 45"
    assert T.numbers("3 + 4 = 7") == T.numbers(T.ascii_digits("٣ + ٤ = ٧"))
    assert T.chrf("the cat sat", "the cat sat") > 0.99 and T.chrf("the cat sat", "dogs run fast") < 0.3


def test_pack_hash_inputs_have_no_whole_number_decimals():
    """Python prints 1.0 and JavaScript prints 1, so a whole-number decimal inside a pack's hashed content would make the
    app reject a genuine pack as 'tampered'. Found in the first translated packs (share_ok = 1.0); now a permanent test."""
    import json
    from vidya.provenance import ROOT

    def bad(o):
        if isinstance(o, float):
            return o == int(o)
        if isinstance(o, dict):
            return any(bad(v) for v in o.values())
        if isinstance(o, list):
            return any(bad(v) for v in o)
        return False
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith(".build_report.json"):
            continue
        pk = json.loads(f.read_text(encoding="utf-8"))
        assert not bad({"skills": pk["skills"], "facts": pk["facts"]}), f.name


def test_lesson_standard_and_mistakes_never_quotable():
    """D21: every lesson has the standard shape; and the text of a 'common mistake' (which is wrong on purpose) must never be
    something the tutor is allowed to quote as fact."""
    import json
    from vidya.provenance import ROOT
    from vidya import standard
    from vidya.verifier import pack_sources
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        pk = json.loads(f.read_text(encoding="utf-8"))
        quotable = " ".join(pack_sources(pk).values())
        for s in pk["skills"]:
            assert not standard.check(s, needs_items=bool(s.get("items"))), (f.name, s["id"], standard.check(s))
            for m in s["mistakes"]:
                assert m["mistake"] not in quotable, (f.name, s["id"], m["mistake"])


# ---------------------------------------------------------------- "Learn a language" (decision D23)
def test_every_iso_language_has_a_course_module():
    import json
    from vidya.provenance import ROOT
    allm = json.loads((ROOT / "app" / "data" / "langcourse" / "modules.json").read_text(encoding="utf-8"))
    codes = {x["code"] for x in allm}
    assert len(allm) == len(codes) >= 7900
    assert {x["tier"] for x in allm} <= {1, 2, 3, 4}


def test_no_machine_made_words_outside_the_full_courses():
    """Tiers 2-4 use only human-written (Wiktionary) or standards (CLDR) data; tier-4 modules without words ship no file."""
    import json
    from vidya.langcourse import module_file
    from vidya.provenance import ROOT
    base = ROOT / "app" / "data" / "langcourse"
    allm = json.loads((base / "modules.json").read_text(encoding="utf-8"))
    for x in allm:
        f = base / module_file(x['code'])
        if x["tier"] == 4 and not x["words"]:
            assert not f.exists(), x["code"]
        if x["tier"] > 1 and f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            assert not d.get("sentences"), x["code"]
            for it in d.get("items") or []:
                assert it.get("check") != "machine translation" and it.get("source") != "NLLB-200", (x["code"], it)


def test_full_course_words_are_in_the_languages_script():
    import json
    import unicodedata
    from vidya.provenance import ROOT
    script = {"arb": "ARABIC", "urd": "ARABIC", "rus": "CYRILLIC", "hin": "DEVANAGARI", "ben": "BENGALI", "guj": "GUJARATI", "amh": "ETHIOPIC"}
    for iso, sc in script.items():
        d = json.loads((ROOT / "app" / "data" / "langcourse" / f"{iso}.json").read_text(encoding="utf-8"))
        for it in d["items"]:
            letters = [c for c in it["word"] if c.isalpha()]
            assert letters and sum(sc in unicodedata.name(c, "") for c in letters) / len(letters) > 0.8, (iso, it["word"])


def test_calendar_names_belong_to_the_language():
    """ISSUES row LC1: an old Babel version gave 285 languages the Pashto weekday names and 255 the Chinese month names.
    A weekday or month list may be shared only by close relatives (at most 3 languages in CLDR), never by the crowd."""
    import collections
    import json
    from vidya.provenance import ROOT
    days, months = collections.defaultdict(list), collections.defaultdict(list)
    for f in sorted((ROOT / "app" / "data" / "langcourse").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            continue                                        # the two index files
        if d.get("days"):
            assert len(d["days"]) == 7 and d["days"][0] != "Sun", f.name
            days[tuple(d["days"])].append(d["language"])
        if d.get("months"):
            assert len(d["months"]) == 12 and d["months"][0] != "M01", f.name
            months[tuple(d["months"])].append(d["language"])
    assert len(days) > 250 and len(months) > 230
    for table in (days, months):
        assert not [v for v in table.values() if len(v) > 4], [v for v in table.values() if len(v) > 4]
    first = {"spa": ("domingo", "enero"), "hin": ("रविवार", "जनवरी"), "swh": ("Jumapili", "Januari"), "rus": ("воскресенье", "январь"),
             "cmn": ("星期日", "一月"), "urd": ("اتوار", "جنوری"), "por": ("domingo", "janeiro")}
    for iso, (day, month) in first.items():
        d = json.loads((ROOT / "app" / "data" / "langcourse" / f"{iso}.json").read_text(encoding="utf-8"))
        assert (d["days"][0], d["months"][0]) == (day, month), iso


COURSES = "hin spa arb fra cmn ben por rus urd ind swh pbt prs guj hau amh swe afr dan zsm cat".split()          # with English the 22 full courses of D90


def test_language_course_files_are_complete_and_the_app_has_them():
    """D90: every course language has its texts and all explanations of the English course, and what the app carries is what the text files say.
    A changed, cut or exchanged text file is noticed here."""
    from vidya.langcourse import check, content_sha256, core, course, module_file, tier_of
    assert set(COURSES) == set(check.NLLB)
    en, app, banks = {course.key(x["t"]): x["t"] for x in core.lesson_texts("eng")}, ROOT / "app" / "data" / "langcourse", {}
    for iso in COURSES:
        T, banks[iso] = core.translation(iso)["texts"], course.bank(iso)
        assert set(T) == {x["id"] for x in core.core_texts()}, iso
        assert not set(en) - set(banks[iso]), (iso, "explanations of the English course are missing")
        assert not [(k, e) for k in en for e in check.explanation_errors(iso, banks[iso][k], en[k])], iso
        assert json.loads((app / f"bank_{iso}.json").read_text(encoding="utf-8")) == banks[iso], (iso, "run python3 -m vidya.langcourse.course")
    for a in COURSES:
        for b in COURSES:
            assert a == b or sum(banks[a][k] == banks[b][k] for k in en) < 120, (a, b, "one file in the place of another?")       # Malay and Indonesian share 70
    for iso in ["eng"] + COURSES:
        d = json.loads((app / module_file(iso)).read_text(encoding="utf-8"))
        assert d == course.make(iso), (iso, "run python3 -m vidya.langcourse.course")
        assert d["content_sha256"] == content_sha256(d) and bool(d["lessons"]) == (core.LESSONS / f"{iso}.txt").exists()
    assert json.loads((app / "eng.json").read_text(encoding="utf-8"))["lessons"]
    for m in json.loads((app / "modules.json").read_text(encoding="utf-8")):
        if m["tier"] in (2, 3):
            assert tier_of(json.loads((app / module_file(m["code"])).read_text(encoding="utf-8"))) == m["tier"], m["code"]


def test_language_course_cards_show_the_right_form_of_a_noun():
    """The Danish card for "sister" shows "en søster", not "søsteren" (the sister); milk has no "en"; Chinese, Indonesian and Malay show one thing with its measure word."""
    from vidya.langcourse import course
    D = {iso: {x["id"]: x for x in course.make(iso)["items"]} for iso in ("dan", "swe", "cmn", "ind", "zsm", "hin")}
    assert [D["dan"]["people:sister"][k] for k in ("full", "definite")] == ["en søster", "søsteren"]
    assert "full" not in D["dan"]["food:milk"] and D["dan"]["food:milk"]["definite"] == "mælken"
    for iso in ("dan", "swe"):
        assert all(x["full"] == f"{x['gender']} {x['word']}" for x in D[iso].values() if x.get("full")), iso
    assert [D["cmn"]["people:sister"][k] for k in ("one", "one_roman")] == ["一个姐姐", "yī gè jiějie"]
    assert D["ind"]["animals:cat"]["one"] == D["zsm"]["animals:cat"]["one"] == "seekor kucing"
    assert course.make("hin")["genders"]["f"] == {"t": "Feminine", "k": course.key("Feminine")}


def test_language_course_letters_and_old_progress():
    """Every letter of the alphabet has a card, and the old number of a sentence points to the sentence that a learner saw in the first version."""
    from vidya.langcourse import core, course
    en = {x["id"]: x["en"] for x in core.core_texts()}
    first = ["My name is Amina.", "I am a student.", "This is my mother.", "I have two brothers.", "I like apples.", "The cat is small.", "The sun is hot.",
             "Where is the school?", "I drink water every day.", "We read books at school.", "How are you?", "I am fine, thank you."]
    for iso in ["eng"] + COURSES:
        d = json.loads((ROOT / "app" / "data" / "langcourse" / f"{iso}.json").read_text(encoding="utf-8"))
        for x in d["letters"] if d["letter_cards"] else []:
            assert not x[0].isalpha() or any(course.covers(c["letter"], x) for c in d["letter_cards"]), (iso, x)
        old = {"cmn": first[:4] + first[5:9] + first[10:], "swh": first[:5] + first[6:], **{i: [] for i in ("swe", "afr", "dan", "zsm", "cat")}}.get(iso, first)
        assert len(d["old_sentences"]) == len(old)
        for i, t in zip(d["old_sentences"], old):
            assert en["s:" + i].split()[:2] == t.split()[:2] or en["s:" + i] == t, (iso, i, t)


def test_language_course_check_results_are_complete():
    """The stored results are those of complete checks: no sentence without its meaning check, no error, no flag without a decision."""
    from vidya.langcourse import core
    run = ROOT / "runs" / "langcourse" / "check"
    for iso in COURSES:
        a, b = (json.loads((run / f).read_text(encoding="utf-8"))["summary"] for f in (f"{iso}.json", f"explain_{iso}.json"))
        assert (a["form_errors"], a["open_flags"], a["sentences_not_checked"]) == (0, 0, 0) and a["sentences_checked"] > 400, (iso, a)
        assert (b["missing"], b["form_errors"], b["open_flags"], b["meaning_not_checked"]) == (0, 0, 0, 0) and b["meaning_checked"] > 400, (iso, b)
        if (core.LESSONS / f"{iso}.txt").exists():
            c = json.loads((run / f"lessons_{iso}.json").read_text(encoding="utf-8"))["summary"]
            assert (c["form_errors"], c["open_flags"], c["examples_not_checked"]) == (0, 0, 0), (iso, c)


def test_language_course_texts_were_all_read_by_an_auditor():
    """D90: no text is in a course that no blind auditor has read as it is now. A text that had a planted mistake in one audit was read again in another."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("lc_audit", ROOT / "scripts" / "langcourse" / "audit.py")
    audit = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(audit)
    for iso in ["eng"] + COURSES:
        assert audit.unread(iso) == {"core": [], "bank": [], "lessons": []}, iso
    for f in audit.RUN.glob("*.json"):                      # the stored result is what the stored answers give
        r = json.loads(f.read_text(encoding="utf-8"))
        key = json.loads((audit.RAW / f.stem / "key.json").read_text(encoding="utf-8"))
        assert r["texts"] == len(key["items"]) and r["planted"] == len(key["planted"]) > 0, f.stem


def test_language_course_sentence_in_the_readme_is_the_one_from_the_data():
    """The answer to "Can people learn a new language?" in README.md and in the results is written from the data; an old copy must not stay there."""
    from vidya import plain
    q = "Can people learn a new language?"
    line = f"**{q}** {dict(plain.summary())[q]}"
    for p in ("README.md", "reports/RESULTS.md"):
        assert line in (ROOT / p).read_text(encoding="utf-8").splitlines(), p


def test_language_course_master_and_lessons_can_be_read():
    """D90: every lesson file follows the format, every shared sentence, word and text it points to exists, and every question has one right answer."""
    from vidya.langcourse import core, lesson_check
    ids = [x["id"] for x in core.core_texts()]
    assert len(ids) == len(set(ids)) > 1000
    plan, checked = lesson_check.plan(), 0
    for p in sorted(core.LESSONS.glob("*.txt")):
        if p.stem == "phrases":
            continue
        d = core.lessons(p.stem)                            # asserts the format
        checked += 1
        for s in d["lessons"]:
            if p.stem != "eng" and s["id"] in plan:
                assert (s["title"]["t"], s["goal"]["t"]) == (plan[s["id"]]["title"], plan[s["id"]]["goal"]), (p.stem, s["id"])
            for q in s["practice"]:
                assert len(q["options"]) == len(set(q["options"])) >= 2 and q["answer"] in q["options"], (p.stem, s["id"], q)
    assert (core.LESSONS / "eng.txt").exists() and checked >= 1


def test_language_course_texts_pass_the_form_checks():
    """D90: every text of every course language is there, in the right script, with reading help where it is needed."""
    from vidya.langcourse import check, core
    for iso in check.NLLB:
        if (core.CORE / f"{iso}.txt").exists():
            assert not check.form_errors(iso, core.translation(iso)), iso


def test_language_course_explanations_keep_their_places():
    """The places {0}, {1} ... of an explanation are the same in every language, and no key is left over or invented."""
    import re
    from vidya.langcourse import core
    from vidya.langcourse.course import BANK, bank, key
    want = {key(x["t"]): x["t"] for p in core.LESSONS.glob("*.txt") if p.stem != "phrases" for x in core.lesson_texts(p.stem)}
    for p in BANK.glob("*.txt"):
        for k, t in bank(p.stem).items():
            assert k in want, (p.stem, k, t)
            assert set(re.findall(r"\{\d\}", t)) == set(re.findall(r"\{\d\}", want[k])), (p.stem, want[k], t)


def test_interface_word_lists_line_up():
    from vidya import ui_glossary as g
    for lang in g.COURSE:
        assert len(g.COURSE[lang]) == len(g.COURSE_TERMS), lang


# ---------------------------------------------------------------- checker v7 guards (decision D24)
def test_v7_polarity_guard():
    from vidya import verify3 as V
    assert V.negated("The product of two negative numbers is not positive.")
    assert V.negated("A square cannot have five sides.") and V.negated("It isn't true.")
    assert not V.negated("The product of two negative numbers is positive.")


def test_v7_circular_fact_guard():
    from vidya import verify3 as V
    f, k, _ = V.parse_fact("The average climate of a place over many years is its [[climate]].")
    assert V.circular(f, k)
    f, k, _ = V.parse_fact("The average weather of a place over many years is its [[climate]].")
    assert not V.circular(f, k)


def test_planted_false_facts_always_differ_from_the_true_fact():
    from vidya import verify3 as V
    from vidya import verify3_run as R
    rows = R.fact_rows()
    true_text = {r["fact_id"]: V.parse_fact(r["raw"])[0] for r in rows if not r["planted_false"]}
    for r in rows:
        if r["planted_false"] and r.get("planted_set") in ("holdout", "fresh"):
            assert V.parse_fact(r["raw"])[0] != true_text[r["fact_id"].split("-")[0]], r["fact_id"]


# ---------------------------------------------------------------- answer marking (fix F5)
def test_answers_typed_the_way_real_people_type_them():
    """Native digits, units, commas, fraction signs and one spelling slip are accepted; wrong answers stay wrong (runs in Node)."""
    import shutil
    import subprocess
    import pytest
    from vidya.provenance import ROOT
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed")
    r = subprocess.run([node, str(ROOT / "tests" / "js" / "answers_test.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]


def test_storage_never_throws_and_large_progress_saves():
    """Fix F6: a browser that refuses to store data must not freeze the app; 2 MB of progress must save (runs in Node)."""
    import shutil
    import subprocess
    import pytest
    from vidya.provenance import ROOT
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed")
    r = subprocess.run([node, str(ROOT / "tests" / "js" / "store_test.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:] + r.stderr[-2000:]


def test_lesson_finder_on_the_development_queries():
    """D27: on 80 messy queries written before the finder was built, the right lesson is in the top 3 at least 85% of the time."""
    import json
    import shutil
    import subprocess
    import pytest
    from vidya.provenance import ROOT
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed")
    r = subprocess.run([node, str(ROOT / "tests" / "js" / "search_eval.js"), "--json"], capture_output=True, text=True)
    a = json.loads(r.stdout)["right_lesson_in_top_3"]["all"]
    assert a["finder"] / a["n"] >= 0.85 and a["finder"] > a["old"]


def test_everyday_word_list_only_points_at_real_lesson_words():
    from vidya import search_words
    assert not search_words.build()["links_dropped_no_such_lesson_word"]


def test_numbers_in_every_languages_own_digits_never_change_a_value():
    """D31: for every language with number data, every maths answer shown the local way reads back as exactly the same number."""
    import json
    import shutil
    import subprocess
    import pytest
    from vidya.provenance import ROOT
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js not installed")
    r = subprocess.run([node, str(ROOT / "tests" / "js" / "numbers_test.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout[-2000:]
    out = json.loads(r.stdout.strip().splitlines()[-1])
    assert out["languages_with_number_data"] >= 300 and out["with_own_digits"] >= 40 and out["differences_from_browser_formatter"] <= 2


def test_latin_script_languages_are_never_offered_other_digits():
    import json
    from vidya.provenance import ROOT
    d = json.loads((ROOT / "app" / "data" / "locales.json").read_text(encoding="utf-8"))["languages"]
    for code in ("eng", "fra", "swh", "hau", "ind", "jav", "aaa"):
        assert "opt" not in (d.get(code) or {}), code
    assert d["mwr"] == {"opt": ["deva"]} and d["guj"]["nu"] == "gujr"


def test_no_file_has_a_name_windows_reserves():
    """con, prn, aux, nul, com0-9, lpt0-9 (with any extension) cannot be created on Windows, so the repository
    could not be checked out there (ISSUES row 30). Language modules with such codes are stored as <code>_.json."""
    import re
    from vidya.langcourse import module_file
    from vidya.provenance import ROOT
    bad = re.compile(r"^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\..*)?$", re.I)
    skip = {".git", "_cache", "__pycache__", ".pytest_cache", "node_modules"}
    found = []
    stack = [ROOT]
    while stack:
        d = stack.pop()
        for p in d.iterdir():
            if p.name in skip:
                continue
            if bad.match(p.name):
                found.append(str(p.relative_to(ROOT)))
            if p.is_dir() and not p.is_symlink():
                stack.append(p)
    assert not found, found
    assert module_file("con") == "con_.json" and module_file("AUX") == "AUX_.json" and module_file("eng") == "eng.json"
    base = ROOT / "app" / "data" / "langcourse"
    for code in ("aux", "con", "prn"):
        assert (base / module_file(code)).exists() and not (base / f"{code}.json").exists(), code
