# Vidya Open: tests of the Study 5 run program (FLORES-200), on invented numbers only.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Licence: AGPL-3.0-only (code)
"""No FLORES-200 sentence and no model is used here: the tests check the counting, the tests of plan 6f and the
switches of the program on made-up values."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts" / "confirmatory"))
import study5_flores as S  # noqa: E402


def test_holm_is_the_step_down_rule():
    adj = S.holm({"a": 0.01, "b": 0.04, "c": 0.03})
    assert adj["a"] == pytest.approx(0.03)
    assert adj["c"] == pytest.approx(0.06)
    assert adj["b"] == pytest.approx(0.06)          # never smaller than the one before it
    assert S.holm({"x": 0.9, "y": 0.8}) == {"y": 1.0, "x": 1.0}


def _scores(n_lang, acc, rej):
    return {f"l{i:02d}_Latn": {"accepted": [acc + i * 0.1] * 30, "rejected": [rej + i * 0.1] * 20} for i in range(n_lang)}


def test_h5a_supported_when_accepted_sentences_score_higher_in_every_language():
    per = _scores(16, 55.0, 40.0)
    out = S.analyse(per, sorted(per))
    assert out["H5a"]["supported"] is True and out["H5a"]["p"] < 0.05
    assert len(out["H5a"]["languages_in_the_test"]) == 16 and not out["H5a"]["languages_left_out"]
    assert all(v["higher_for_accepted"] for v in out["within_language_mann_whitney_holm"].values())


def test_h5a_not_supported_when_rejected_sentences_score_higher():
    per = _scores(16, 40.0, 55.0)
    out = S.analyse(per, sorted(per))
    assert out["H5a"]["supported"] is False and out["H5a"]["p"] > 0.9
    assert not any(v["higher_for_accepted"] for v in out["within_language_mann_whitney_holm"].values())


def test_a_language_with_one_group_only_is_left_out_and_named():
    per = _scores(16, 55.0, 40.0)
    per["l03_Latn"]["rejected"] = []
    per["l07_Latn"]["accepted"] = []
    out = S.analyse(per, sorted(per))
    assert [x["code"] for x in out["H5a"]["languages_left_out"]] == ["l03_Latn", "l07_Latn"]
    assert out["H5a"]["languages_left_out"][0]["reason"] == "no rejected sentence"
    assert out["H5a"]["languages_left_out"][1]["reason"] == "no accepted sentence"
    assert len(out["H5a"]["languages_in_the_test"]) == 14
    assert "l03_Latn" not in out["within_language_mann_whitney_holm"]


def test_language_lists_and_sample_are_fixed_by_the_seed(tmp_path, monkeypatch):
    class FakeT:
        LANGS = {"aaa_Latn": ("aaa", "A", "ltr"), "bbb_Latn": ("bbb", "B", "ltr"), "ccc_Latn": ("ccc", "C", "ltr"),
                 "sat_Beng": ("sat", "S", "ltr")}
    d = tmp_path / "data" / "devtest"
    d.mkdir(parents=True)
    for code in ("eng_Latn", "aaa_Latn", "bbb_Latn", "ccc_Latn", "sat_Olck", "zzz_Latn"):
        (d / f"{code}.devtest").write_text("".join(f"line {i} of {code}\n" for i in range(12)), encoding="utf-8")
    monkeypatch.setattr(S, "LESSON_CODES", ("aaa_Latn",))
    monkeypatch.setattr(S, "DEVTEST_LINES", 12)
    monkeypatch.setattr(S, "SAMPLE_SIZE", 5)
    monkeypatch.setattr(S, "SAMPLE_SEED", 31)
    monkeypatch.setattr(S, "frozen_check", lambda frozen: {})
    monkeypatch.setattr(S, "load_frozen", lambda frozen: FakeT)
    L = S.language_lists(FakeT, tmp_path / "data")
    assert L["lesson_languages"] == ["aaa_Latn"] and L["other_languages"] == ["bbb_Latn", "ccc_Latn", "sat_Olck"]
    assert L["model_names_that_differ"] == {"sat_Olck": "sat_Beng"}
    assert [x["code"] for x in L["left_out"]] == ["zzz_Latn"]
    out = tmp_path / "out"
    assert S.sample(tmp_path, tmp_path / "data", out) == 0
    first = json.loads((out / "sample.json").read_text(encoding="utf-8"))
    assert len(first["line_numbers"]) == 5 and first["line_numbers"] == sorted(first["line_numbers"])
    assert first["sha256_of_the_list"] == S.sha(json.dumps(first["line_numbers"]).encode())
    assert S.sample(tmp_path, tmp_path / "data", out) == 0                     # a second call draws nothing new
    assert json.loads((out / "sample.json").read_text(encoding="utf-8")) == first
    assert S.devtest(tmp_path / "data", "aaa_Latn")[11] == "line 11 of aaa_Latn"
    (d / "bbb_Latn.devtest").write_text("one line only\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        S.devtest(tmp_path / "data", "bbb_Latn")


def test_number_and_sign_rules_are_the_frozen_ones_on_the_whole_sentence():
    import vidya.translate as T
    assert S.t1t2(T, "In 2019 the price rose from 4.5 to 6 = a rise of 1.5.", "En 2019 le prix est passé de 4.5 à 6 = une hausse de 1.5.") == (True, True)
    assert S.t1t2(T, "It costs 1,200 and 25% more.", "Il coûte 1200 et 25% de plus.") == (True, True)       # a comma inside a number is ignored
    assert S.t1t2(T, "It costs 1,200.", "Il coûte 1300.") == (False, True)
    assert S.t1t2(T, "5 + 3 = 8", "5 et 3 font 8") == (True, False)


def test_s1_has_no_review_store():
    import vidya.translate as T
    S1 = S.make_s1(T)
    assert issubclass(S1, T.PackTranslator)
    pt = S1.__new__(S1)                                   # no engine and no model are needed for this check
    pt.verdict = {}
    assert pt.review() == {} and pt.apply_reviews(["any sentence"]) is None
    assert pt.verdict == {}


def test_nothing_is_downloaded_when_robots_txt_refuses(tmp_path, capsys):
    out = tmp_path / "out"
    out.mkdir()
    (out / "robots.json").write_text(json.dumps({"may_be_read": False}), encoding="utf-8")
    assert S.download(out, tmp_path / "data") == 3
    assert not (tmp_path / "data").exists() and not (out / "download.json").exists()
    assert S.download(tmp_path / "no_record", tmp_path / "data") == 3


def _archive(path, names):
    import io
    import tarfile
    with tarfile.open(path, "w:gz") as tf:
        for n, text in names.items():
            info = tarfile.TarInfo(n)
            info.size = len(text)
            tf.addfile(info, io.BytesIO(text))


def test_hand_downloaded_files_are_recorded_and_only_devtest_is_unpacked(tmp_path):
    arc, spm = tmp_path / "a.tar.gz", tmp_path / "spm"
    spm.write_bytes(b"invented tokenizer")
    _archive(arc, {"flores200_dataset/devtest/eng_Latn.devtest": b"one\ntwo\n", "flores200_dataset/dev/eng_Latn.dev": b"no\n",
                   "flores200_dataset/../../devtest/evil.devtest": b"x\n"})
    out, data = tmp_path / "out", tmp_path / "data"
    assert S.register(out, data, arc, spm) == 0
    d = json.loads((out / "download.json").read_text(encoding="utf-8"))
    assert d["devtest"]["eng_Latn.devtest"]["lines"] == 2 and d["archive_sha256"] == S.sha_file(arc)
    assert json.loads((out / "tokenizer.json").read_text(encoding="utf-8"))["sha256"] == S.sha(b"invented tokenizer")
    spm.write_bytes(b"another file")
    assert S.register(out, data, None, spm) == 0                               # a recorded file is never replaced
    assert (data / S.SPM_NAME).read_bytes() == b"invented tokenizer"
    assert {p.relative_to(tmp_path).parts[0] for p in tmp_path.rglob("*") if p.is_file()} == {"a.tar.gz", "spm", "out", "data"}
    assert not list(data.rglob("*.dev")) and (data / "devtest" / "evil.devtest").exists()     # stays inside the data folder


def test_a_wrong_archive_is_not_recorded(tmp_path):
    arc = tmp_path / "a.tar.gz"
    _archive(arc, {"something/else.txt": b"x"})
    with pytest.raises(SystemExit):
        S.register(tmp_path / "out", tmp_path / "data", arc, None)
    assert not (tmp_path / "out" / "download.json").exists()
