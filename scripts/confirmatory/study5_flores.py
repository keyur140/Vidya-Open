# Vidya Open: Study 5 of the registered plan (section 6f): do the automatic translation checks pick out the better
# translations? Run once on FLORES-200 devtest with the frozen translation pipeline of the registered commit.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Study 5 (plan section 6f; design in DECISIONS.md D74, written and committed before anything was downloaded).

The frozen pipeline is not copied and not changed: this program imports `vidya.translate` from a folder that holds the
files of the registered commit (--frozen), and calls its own classes.

  robots   --out DIR                   robots.txt of the download sites, by the project's rule (decision D33); exit 3 = refused
  download --out DIR --data DIR        the FLORES-200 archive from the address in the FLORES README; SHA-256 recorded;
                                       only the devtest files are unpacked, into DIR (not into the repository)
  register [--archive FILE] [--tokenizer FILE] --out DIR --data DIR
                                       the same files when the author downloaded them by hand: no web request is made;
                                       the tokenizer is needed for scoring only and may be recorded later
  sample   --frozen DIR --data DIR --out DIR
                                       the two language lists and the one sample of 200 sentence numbers (seed 2026112406)
  translate --frozen DIR --data DIR --out DIR [--part a|b] [CODE ...]
                                       S0 and S1 for each language, one after another; a finished language is not run again
  score    --frozen DIR --data DIR --out DIR [--partial]
                                       chrF++ and spBLEU for every sentence, the tests of H5a and H5b, coverage; result.json

What S0 and S1 are (fixed in D74):
  S0  the first pass of the frozen `Engine.forward` for every part that the frozen `split_sentences` makes of a
      sentence, joined with one space, as the app joins them.
  S1  the frozen `PackTranslator.prepare` on the same parts, with no course set (subject ""), and with the review
      store switched off (`review()` returns nothing, `apply_reviews()` does nothing). A sentence is ACCEPTED when
      every part that needs translation has a passing verdict. Its text is the accepted text of each part; for a
      part that was not accepted it is the text the pipeline last held for it (the first pass).
The translated texts are not stored in the repository (only their SHA-256 and their scores): they stay in --data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import random
import subprocess
import sys
import tarfile
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE))
from study1_fetch import get, now, robots_verdict, write  # noqa: E402  (the robots.txt rule of decision D33, one copy)

REGISTERED_COMMIT = "7bdf0c53c00d3276236d79a870f73befb7158b68"
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
README_LINK = "https://tinyurl.com/flores200dataset"          # the address in github.com/facebookresearch/flores, flores200/README.md
DIRECT_LINK = "https://dl.fbaipublicfiles.com/nllb/flores200_dataset.tar.gz"   # where that address leads
SPM_LINK = "https://tinyurl.com/flores200sacrebleuspm"         # the tokenizer file that sacreBLEU fetches for spBLEU
SPM_NAME = "flores200sacrebleuspm"                             # the name under which sacreBLEU keeps it
SAMPLE_SEED = 2026112406                                       # plan 6f
SAMPLE_SIZE = 200
DEVTEST_LINES = 1012
LESSON_CODES = ("guj_Gujr", "amh_Ethi", "arb_Arab", "ben_Beng", "zho_Hans", "prs_Arab", "fra_Latn", "hau_Latn", "hin_Deva",
                "ind_Latn", "pbt_Arab", "por_Latn", "rus_Cyrl", "spa_Latn", "swh_Latn", "urd_Arab")   # the 16 lesson languages
FROZEN_FILES = ("vidya/translate.py", "vidya/nli.py", "vidya/engine/patterns.py", "vidya/provenance.py", "vidya/__init__.py",
                "data/engine/concepts.json", "data/taxonomy/languages_iso639_3.json")
FROZEN_FOLDERS = ("vidya/mt_terms", "vidya/mt_drafts", "vidya/lexicon", "runs/translate/labse", "vidya/engine")
MODEL_SHA256 = "8121bae4e639c16e3f61bd0eadf26e4f53a6e731f8b7bffbbc674a5757f772a2"   # model.bin, REPRODUCE.md section 2
ALPHA = 0.05
MODEL_CODE = {"sat_Olck": "sat_Beng"}                            # Santali: the model's own name for the language FLORES-200 calls sat_Olck
TOKENIZE = "flores200"                                          # spBLEU: sacreBLEU with the FLORES-200 SentencePiece model


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read(p: Path):
    return json.loads(p.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------------- robots.txt and download
def robots(out: Path) -> int:
    rows = [robots_verdict("https://tinyurl.com/robots.txt", README_LINK, UA),
            robots_verdict("https://tinyurl.com/robots.txt", SPM_LINK, UA),
            robots_verdict("https://dl.fbaipublicfiles.com/robots.txt", DIRECT_LINK, UA)]
    ok = all(r["allowed_for_our_agent"] and not r["ai_crawlers_refused_by_name"] for r in rows)
    write(out / "robots.json", {"rule": "decision D33: robots.txt allows our User-Agent for the address read, and refuses no "
                                        "well-known AI crawler by name; a file that cannot be read counts as a refusal",
                                "user_agent": UA, "checked": rows, "may_be_read": ok})
    print(json.dumps({"may_be_read": ok, "rows": [{k: r.get(k) for k in ("robots_url", "status", "allowed_for_our_agent",
                                                                           "ai_crawlers_refused_by_name")} for r in rows]}, indent=1))
    return 0 if ok else 3


def download(out: Path, data: Path) -> int:
    rb = out / "robots.json"
    if not rb.exists() or not read(rb).get("may_be_read"):
        print("robots.json is missing or says that the sites may not be read: nothing is downloaded")
        return 3
    if (out / "download.json").exists():
        print("download.json exists: the archive was downloaded before and is not downloaded again")
        return 0
    data.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(README_LINK, headers={"User-Agent": UA})
    started = now()
    with urllib.request.urlopen(req, timeout=300) as r:
        final, body = r.geturl(), r.read()
    record(out, data, body, {"way": "downloaded by this program", "asked": README_LINK, "answered_from": final,
                             "started_utc": started, "finished_utc": now(), "user_agent": UA})
    with urllib.request.urlopen(urllib.request.Request(SPM_LINK, headers={"User-Agent": UA}), timeout=300) as r:
        final, spm = r.geturl(), r.read()                          # the tokenizer of spBLEU, fetched under our own User-Agent
    return record_tokenizer(out, data, spm, {"way": "downloaded by this program", "asked": SPM_LINK, "answered_from": final,
                                             "finished_utc": now(), "user_agent": UA})


def register(out: Path, data: Path, archive: Path | None, tokenizer: Path | None) -> int:
    """The files as the author downloaded them by hand from the same two addresses. Nothing is fetched here."""
    how = {"way": "downloaded by the author by hand and handed over", "recorded_utc": now()}
    data.mkdir(parents=True, exist_ok=True)
    if archive:
        record(out, data, archive.read_bytes(), {**how, "address_given_to_the_author": README_LINK})
    if tokenizer:
        record_tokenizer(out, data, tokenizer.read_bytes(), {**how, "address_given_to_the_author": SPM_LINK})
    return 0


def record_tokenizer(out: Path, data: Path, spm: bytes, how: dict) -> int:
    if (out / "tokenizer.json").exists():
        print("tokenizer.json exists: the tokenizer was recorded before and is not replaced")
        return 0
    (data / SPM_NAME).write_bytes(spm)
    write(out / "tokenizer.json", {**how, "bytes": len(spm), "sha256": sha(spm),
                                   "use": "the FLORES-200 SentencePiece model that sacreBLEU names for tokenize='flores200'"})
    print(json.dumps({"tokenizer_sha256": sha(spm), "bytes": len(spm)}))
    return 0


def record(out: Path, data: Path, body: bytes, how: dict) -> int:
    """Unpack the devtest files only and store the fingerprints of everything."""
    if (out / "download.json").exists():
        print("download.json exists: the archive was recorded before and is not replaced")
        return 0
    arc = data / "flores200_dataset.tar.gz"
    arc.write_bytes(body)
    files = {}
    with tarfile.open(arc) as tf:
        for m in tf.getmembers():
            if not (m.isfile() and "/devtest/" in m.name and m.name.endswith(".devtest")):
                continue
            text = tf.extractfile(m).read()                         # read in memory: no path of the archive is ever used as a path here
            target = data / "devtest" / Path(m.name).name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(text)
            files[target.name] = {"sha256": sha(text), "lines": text.count(b"\n") + (0 if text.endswith(b"\n") else 1)}
    if "eng_Latn.devtest" not in files:
        raise SystemExit("the archive holds no devtest/eng_Latn.devtest: this is not the FLORES-200 archive, nothing is recorded")
    write(out / "download.json", {**how, "archive_bytes": len(body), "archive_sha256": sha(body),
                                  "licence": "CC BY-SA 4.0 (FLORES-200, Meta AI); used for evaluation only, never for training",
                                  "devtest_files": len(files), "devtest": dict(sorted(files.items())),
                                  "kept": "the archive and the devtest files stay outside the repository; only these fingerprints are stored"})
    print(json.dumps({"way": how["way"], "archive_sha256": sha(body), "bytes": len(body), "devtest_files": len(files)}))
    return 0


# ----------------------------------------------------------------------------- the frozen pipeline
def frozen_check(frozen: Path) -> dict:
    """Every pipeline file in --frozen must be byte-identical to the registered commit (compared through git)."""
    out = {}
    listed = subprocess.run(["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", REGISTERED_COMMIT, "--", *FROZEN_FILES, *FROZEN_FOLDERS],
                            capture_output=True, text=True, check=True).stdout.split("\n")
    for name in [x for x in listed if x]:
        blob = subprocess.run(["git", "-C", str(ROOT), "show", f"{REGISTERED_COMMIT}:{name}"], capture_output=True, check=True).stdout
        p = frozen / name
        if not p.exists() or p.read_bytes() != blob:
            raise SystemExit(f"{name} in {frozen} is not the file of the registered commit: nothing is run")
        out[name] = sha(blob)
    return out


def load_frozen(frozen: Path):
    sys.path.insert(0, str(frozen))
    import vidya.translate as T
    if Path(T.__file__).resolve() != (frozen / "vidya" / "translate.py").resolve():
        raise SystemExit("vidya.translate was not loaded from --frozen: nothing is run")
    return T


def devtest(data: Path, code: str) -> list[str]:
    lines = (data / "devtest" / f"{code}.devtest").read_text(encoding="utf-8").split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    if len(lines) != DEVTEST_LINES:
        raise SystemExit(f"{code}.devtest has {len(lines)} lines, not {DEVTEST_LINES}")
    return lines


def language_lists(T, data: Path) -> dict:
    have = sorted(p.name[:-len(".devtest")] for p in (data / "devtest").glob("*.devtest"))
    lesson = [c for c in LESSON_CODES]
    missing = [c for c in lesson if c not in have or c not in T.LANGS]
    known = lambda c: MODEL_CODE.get(c, c) in T.LANGS
    other = [c for c in have if known(c) and c not in lesson and c != "eng_Latn"]
    left_out = [{"code": c, "reason": "not in the language list of the frozen pipeline (vidya.translate.LANGS)"} for c in have
                if not known(c) and c != "eng_Latn"]
    return {"flores_devtest_languages": len(have), "lesson_languages": lesson, "lesson_languages_missing": missing,
            "other_languages": other, "model_names_that_differ": {c: MODEL_CODE[c] for c in other if c in MODEL_CODE}, "left_out": left_out}


def sample(frozen: Path, data: Path, out: Path) -> int:
    if (out / "sample.json").exists():
        print("sample.json exists: the sample was drawn before and is not drawn again")
        return 0
    frozen_check(frozen)
    T = load_frozen(frozen)
    L = language_lists(T, data)
    if L["lesson_languages_missing"]:
        raise SystemExit(f"lesson languages without a FLORES file or outside the frozen list: {L['lesson_languages_missing']}")
    ids = sorted(random.Random(SAMPLE_SEED).sample(range(DEVTEST_LINES), SAMPLE_SIZE))     # line numbers from 0
    write(out / "sample.json", {"seed": SAMPLE_SEED, "size": SAMPLE_SIZE, "of": DEVTEST_LINES, "drawn_utc": now(),
                                "method": f"sorted(random.Random(seed).sample(range({DEVTEST_LINES}), {SAMPLE_SIZE})); line numbers counted from 0",
                                "line_numbers": ids, "sha256_of_the_list": sha(json.dumps(ids).encode()), **L,
                                "english_file_sha256": sha_file(data / "devtest" / "eng_Latn.devtest")})
    print(json.dumps({"sample_sha256": sha(json.dumps(ids).encode()), "lesson_languages": len(L["lesson_languages"]),
                      "other_languages": len(L["other_languages"]), "left_out": len(L["left_out"])}))
    return 0


def make_s1(T):
    class S1(T.PackTranslator):
        """The frozen automatic pipeline without the review store (plan 6f: no review store, no audit-gated route)."""

        def review(self) -> dict:
            return {}

        def apply_reviews(self, sents) -> None:
            return None
    return S1


def t1t2(T, src: str, out: str) -> tuple[bool, bool]:
    """The frozen rules T1 (numbers) and T2 (signs, special symbols, minus signs and brackets) on a whole sentence."""
    t1 = T.numbers(src) == T.numbers(out)
    t2 = all(src.count(c) == out.count(c) for c in T.SIGNS) and T.symbols(src) == T.symbols(out) and T.structure(src) == T.structure(out or "")
    return bool(t1), bool(t2)


def run_language(T, S1, code: str, sents: list[tuple[int, str]], data: Path) -> dict:
    """One language: S0, S0 with beam 4, and S1 for the given (line number, English sentence) pairs."""
    t0 = time.time()
    mcode = MODEL_CODE.get(code, code)                              # the model's name of the language
    eng = T.Engine(mcode)
    pt = S1(eng, True)
    pt.subject = ""
    parts = {i: T.split_sentences(s) for i, s in sents}
    need = list(dict.fromkeys(p for ps in parts.values() for p in ps if T.needs_translation(p)))
    eng.forward(need)                                               # S0: the frozen first pass (beam 3 in the frozen code)
    b4 = eng.cache.setdefault("study5_beam4", {})                   # S0 as the plan's text words it (beam 4); own key, never read by the frozen code
    todo = [p for p in need if p not in b4]
    for k in range(0, len(todo), 240):
        chunk = todo[k:k + 240]
        for src, tgt in zip(chunk, eng._masked(chunk, lambda xs: eng._run(xs, "eng_Latn", mcode, beam=4))):
            b4[src] = tgt
        eng.save()
    pt.prepare([p for ps in parts.values() for p in ps])           # S1: the frozen automatic pipeline
    eng.save()
    rows, texts = [], {}
    for i, s in sents:
        ps = parts[i]
        vs = [pt.verdict.get(p) if T.needs_translation(p) else None for p in ps]
        accepted = all(v is not None and bool(v.get("ok")) for p, v in zip(ps, vs) if T.needs_translation(p)) and any(T.needs_translation(p) for p in ps)
        s0 = " ".join((eng.cache["fwd"].get(p) or "") if T.needs_translation(p) else p for p in ps)
        s0b = " ".join((b4.get(p) or "") if T.needs_translation(p) else p for p in ps)
        s1 = " ".join(((v or {}).get("text") or eng.cache["fwd"].get(p) or "") if T.needs_translation(p) else p for p, v in zip(ps, vs))
        methods = [("copied" if v is None and not T.needs_translation(p) else "no verdict" if v is None else
                    (v.get("retry") or "first-pass") if v.get("ok") else "rejected") for p, v in zip(ps, vs)]
        why = [{k: v.get(k) for k in ("t1", "t2", "pure", "bi", "chrf", "missing_terms", "transliterated") if k in v}
               for v in vs if v is not None and not v.get("ok")]
        rows.append({"line": i, "parts": len(ps), "accepted": bool(accepted), "methods": methods, "rejected_why": why,
                     "s0_sha256": sha(s0.encode()), "s0_beam4_sha256": sha(s0b.encode()), "s1_sha256": sha(s1.encode()),
                     "s0_t1_t2": list(t1t2(T, s, s0)), "s0_beam4_t1_t2": list(t1t2(T, s, s0b)), "s1_t1_t2": list(t1t2(T, s, s1))})
        texts[str(i)] = {"s0": s0, "s0_beam4": s0b, "s1": s1}
    tdir = data / "outputs"
    tdir.mkdir(parents=True, exist_ok=True)
    (tdir / f"{code}.json").write_text(json.dumps(texts, ensure_ascii=False), encoding="utf-8")
    return {"code": code, "iso": T.LANGS[mcode][0], "name": T.LANGS[mcode][1], "sentences": len(sents), "rows": rows,
            "accepted": sum(r["accepted"] for r in rows), "seconds": round(time.time() - t0, 1), "model_calls": eng.calls,
            "finished_utc": now(), "outputs_file_sha256": sha_file(tdir / f"{code}.json")}


def translate(frozen: Path, data: Path, out: Path, part: str | None, codes: list[str]) -> int:
    hashes = frozen_check(frozen)
    T = load_frozen(frozen)
    smp = read(out / "sample.json")
    model = T.MODEL_DIR / "model.bin"
    msha = sha_file(model)
    if msha != MODEL_SHA256:
        raise SystemExit(f"model.bin has SHA-256 {msha}, not the frozen {MODEL_SHA256}: nothing is run")
    en = devtest(data, "eng_Latn")
    if sha_file(data / "devtest" / "eng_Latn.devtest") != smp["english_file_sha256"]:
        raise SystemExit("the English file is not the one of the sample record: nothing is run")
    plan = [(c, "a") for c in smp["lesson_languages"]] + [(c, "b") for c in smp["other_languages"]]
    if part:
        plan = [x for x in plan if x[1] == part]
    if codes:
        plan = [x for x in plan if x[0] in codes]
    S1 = make_s1(T)
    env = {"python": platform.python_version(), "machine": platform.platform(), "threads_env": os.environ.get("OMP_NUM_THREADS"),
           "cpus_allowed": sorted(os.sched_getaffinity(0)) if hasattr(os, "sched_getaffinity") else None,
           "model_sha256": msha, "frozen_files": len(hashes), "frozen_files_sha256": sha(json.dumps(hashes, sort_keys=True).encode())}
    for lib in ("ctranslate2", "transformers", "torch", "nltk", "sentencepiece"):
        try:
            env[lib] = __import__(lib).__version__
        except Exception:
            env[lib] = None
    hub = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"
    env["helper_models"] = {p.parent.parent.name: p.read_text(encoding="utf-8").strip()          # the exact version of the NLI model and of LaBSE
                            for base in (hub, T.LABSE_DIR) for p in sorted(base.glob("models--*/refs/main"))}
    write(out / "environment_translate.json", env)
    (out / "languages").mkdir(parents=True, exist_ok=True)
    for code, p in plan:
        f = out / "languages" / f"{code}.json"
        if f.exists():
            continue                                               # a finished language is never run a second time
        sents = [(i, en[i]) for i in (range(DEVTEST_LINES) if p == "a" else smp["line_numbers"])]
        res = run_language(T, S1, code, sents, data)
        write(f, {"part": p, "started_from": "the registered commit " + REGISTERED_COMMIT, **res})
        print(f"{now()} {code} part {p}: accepted {res['accepted']} of {res['sentences']} in {res['seconds']} s", flush=True)
    return 0


# ----------------------------------------------------------------------------- scores and tests
def holm(ps: dict) -> dict:
    """Holm's step-down: adjusted p-values for a family (name -> p)."""
    order = sorted(ps, key=lambda k: ps[k])
    m, run, adj = len(order), 0.0, {}
    for rank, k in enumerate(order):
        run = max(run, min(1.0, (m - rank) * ps[k]))
        adj[k] = run
    return adj


def analyse(per_lang: dict, lesson_codes: list[str]) -> dict:
    """The tests of plan 6f from per-sentence chrF++ scores. per_lang: code -> {"accepted": [scores], "rejected": [scores]}."""
    from scipy import stats
    diffs, used, left = [], [], []
    for c in lesson_codes:
        a, r = per_lang[c]["accepted"], per_lang[c]["rejected"]
        if a and r:
            diffs.append(sum(a) / len(a) - sum(r) / len(r)); used.append(c)
        else:
            left.append({"code": c, "reason": "no accepted sentence" if not a else "no rejected sentence"})
    h5a = {"languages_in_the_test": used, "languages_left_out": left, "differences": {c: round(d, 4) for c, d in zip(used, diffs)}}
    if len(diffs) >= 1 and any(d != 0 for d in diffs):
        w = stats.wilcoxon(diffs, alternative="greater")
        h5a.update({"test": "one-sided Wilcoxon signed-rank on the per-language difference (accepted minus rejected), scipy.stats.wilcoxon",
                    "statistic": float(w.statistic), "p": float(w.pvalue), "alpha": ALPHA, "supported": bool(w.pvalue < ALPHA)})
    else:
        h5a.update({"test": "not possible: no language with both groups, or every difference is zero", "p": None, "supported": False})
    mw = {}
    for c in lesson_codes:
        a, r = per_lang[c]["accepted"], per_lang[c]["rejected"]
        if a and r:
            u = stats.mannwhitneyu(a, r, alternative="greater")
            mw[c] = {"u": float(u.statistic), "p": float(u.pvalue)}
    adj = holm({c: v["p"] for c, v in mw.items()})
    for c in mw:
        mw[c].update({"p_holm": adj[c], "higher_for_accepted": bool(adj[c] < ALPHA)})
    return {"H5a": h5a, "within_language_mann_whitney_holm": mw}


def score(frozen: Path, data: Path, out: Path, partial: bool) -> int:
    import sacrebleu
    from sacrebleu.metrics import BLEU, CHRF
    T = load_frozen(frozen)
    smp = read(out / "sample.json")
    spm_rec = read(out / "tokenizer.json")
    if sha_file(data / SPM_NAME) != spm_rec["sha256"]:
        raise SystemExit("the tokenizer file is not the one of the download record: nothing is scored")
    from sacrebleu.utils import SACREBLEU_DIR
    place = Path(SACREBLEU_DIR) / "models" / SPM_NAME              # where sacreBLEU looks; it then fetches nothing itself
    if not place.exists() or sha_file(place) != spm_rec["sha256"]:
        place.parent.mkdir(parents=True, exist_ok=True)
        place.write_bytes((data / SPM_NAME).read_bytes())
    chrf, bleu_s, bleu_c = CHRF(word_order=2), BLEU(tokenize=TOKENIZE, effective_order=True), BLEU(tokenize=TOKENIZE)
    langs, per_lang, per_lang_whole, missing = {}, {}, {}, []
    for code, part in [(c, "a") for c in smp["lesson_languages"]] + [(c, "b") for c in smp["other_languages"]]:
        f = out / "languages" / f"{code}.json"
        if not f.exists():
            missing.append(code)
            continue
        L = read(f)
        texts = read(data / "outputs" / f"{code}.json")
        if sha_file(data / "outputs" / f"{code}.json") != L["outputs_file_sha256"]:
            raise SystemExit(f"the stored texts of {code} are not the ones of the run record")
        ref = devtest(data, code)
        rows = []
        for r in L["rows"]:
            t, rf = texts[str(r["line"])], ref[r["line"]]
            rows.append({"line": r["line"], "accepted": r["accepted"],
                         **{f"{k}_chrfpp": round(chrf.sentence_score(t[k], [rf]).score, 4) for k in ("s0", "s0_beam4", "s1")},
                         **{f"{k}_spbleu": round(bleu_s.sentence_score(t[k], [rf]).score, 4) for k in ("s0", "s0_beam4", "s1")}})
        acc, rej = [x for x in rows if x["accepted"]], [x for x in rows if not x["accepted"]]
        refs = [ref[r["line"]] for r in L["rows"]]
        corpus = {k: {"chrfpp": round(chrf.corpus_score([texts[str(r["line"])][k] for r in L["rows"]], [refs]).score, 4),
                      "spbleu": round(bleu_c.corpus_score([texts[str(r["line"])][k] for r in L["rows"]], [refs]).score, 4)} for k in ("s0", "s0_beam4", "s1")}
        mean = lambda xs, k: round(sum(x[k] for x in xs) / len(xs), 4) if xs else None
        langs[code] = {"part": part, "iso": L["iso"], "name": L["name"], "sentences": len(rows), "accepted": len(acc),
                       "coverage": round(len(acc) / len(rows), 4),
                       "mean_chrfpp_accepted": mean(acc, "s1_chrfpp"), "mean_chrfpp_rejected": mean(rej, "s1_chrfpp"),
                       "mean_spbleu_accepted": mean(acc, "s1_spbleu"), "mean_spbleu_rejected": mean(rej, "s1_spbleu"),
                       "on_accepted_s1_vs_s0": {"s1_chrfpp": mean(acc, "s1_chrfpp"), "s0_chrfpp": mean(acc, "s0_chrfpp"), "s0_beam4_chrfpp": mean(acc, "s0_beam4_chrfpp"),
                                                "s1_spbleu": mean(acc, "s1_spbleu"), "s0_spbleu": mean(acc, "s0_spbleu"), "s0_beam4_spbleu": mean(acc, "s0_beam4_spbleu"),
                                                "accepted_by_a_retry": sum(1 for r in L["rows"] if r["accepted"] and any(m not in ("first-pass", "copied") for m in r["methods"]))},
                       "corpus": corpus,
                       "numbers_and_signs": {"s1_accepted_exceptions": sum(1 for r in L["rows"] if r["accepted"] and not all(r["s1_t1_t2"])),
                                             "s1_all_kept": sum(1 for r in L["rows"] if all(r["s1_t1_t2"])),
                                             "s0_all_kept": sum(1 for r in L["rows"] if all(r["s0_t1_t2"])),
                                             "s0_beam4_all_kept": sum(1 for r in L["rows"] if all(r["s0_beam4_t1_t2"]))},
                       "sentences_in_more_than_one_part": sum(1 for r in L["rows"] if r["parts"] > 1),
                       "methods_of_parts": {m: sum(r["methods"].count(m) for r in L["rows"]) for m in sorted({m for r in L["rows"] for m in r["methods"]})},
                       "rows": rows}
        per_lang[code] = {"accepted": [x["s1_chrfpp"] for x in acc], "rejected": [x["s1_chrfpp"] for x in rej]}
        whole = {r["line"] for r in L["rows"] if r["parts"] == 1}
        per_lang_whole[code] = {"accepted": [x["s1_chrfpp"] for x in acc if x["line"] in whole], "rejected": [x["s1_chrfpp"] for x in rej if x["line"] in whole]}
    if missing and not partial:
        raise SystemExit(f"{len(missing)} languages have no run record yet (first: {missing[:5]}); nothing is scored. "
                         f"The confirmatory part alone is scored with --partial once all 16 lesson languages are there.")
    lesson = [c for c in smp["lesson_languages"]]
    if any(c not in langs for c in lesson):
        raise SystemExit("not all 16 lesson languages have a run record: the tests are not run")
    tests = analyse(per_lang, lesson)
    tests["sensitivity_sentences_left_whole_by_the_splitter"] = {"note": "the same tests on the sentences that the frozen splitter left in one part; no decision rests on it",
                                                                 **analyse(per_lang_whole, lesson)}
    exc = sum(langs[c]["numbers_and_signs"]["s1_accepted_exceptions"] for c in lesson)
    tests["H5b"] = {"accepted_outputs": sum(langs[c]["accepted"] for c in lesson), "exceptions": exc, "holds": exc == 0,
                    "rule": "every S1-accepted output keeps every number and sign of its source (frozen rules T1 and T2 on the whole sentence)"}
    others = [c for c in smp["other_languages"] if c in langs]
    tests["descriptive_other_languages"] = {"languages_scored": len(others), "languages_not_yet_run": [c for c in smp["other_languages"] if c not in langs],
                                            "with_a_higher_mean_for_accepted": sum(1 for c in others if langs[c]["mean_chrfpp_accepted"] is not None and langs[c]["mean_chrfpp_rejected"] is not None
                                                                                   and langs[c]["mean_chrfpp_accepted"] > langs[c]["mean_chrfpp_rejected"]),
                                            "with_both_groups": sum(1 for c in others if langs[c]["mean_chrfpp_accepted"] is not None and langs[c]["mean_chrfpp_rejected"] is not None),
                                            "accepted_exceptions_numbers_and_signs": sum(langs[c]["numbers_and_signs"]["s1_accepted_exceptions"] for c in others)}
    import scipy
    res = {"study": "Study 5 (plan section 6f), FLORES-200 devtest", "written_utc": now(), "partial": bool(missing),
           "registered_commit": REGISTERED_COMMIT, "sample_sha256": smp["sha256_of_the_list"],
           "signatures": {"chrF++": str(chrf.get_signature()), "spBLEU_sentence": str(bleu_s.get_signature()), "spBLEU_corpus": str(bleu_c.get_signature()),
                          "sacrebleu": sacrebleu.__version__, "scipy": scipy.__version__, "tokenizer_sha256": spm_rec["sha256"]},
           "tests": tests, "languages": {c: {k: v for k, v in d.items() if k != "rows"} for c, d in langs.items()}}
    write(out / "result.json", res)
    write(out / "sentence_scores.json", {c: d["rows"] for c, d in langs.items()})
    if not missing:
        manifest(frozen, data, out)
    print(json.dumps({"H5a": {k: tests["H5a"].get(k) for k in ("p", "supported", "languages_in_the_test")}, "H5b": tests["H5b"],
                      "languages_scored": len(langs), "not_yet_run": len(missing)}, indent=1))
    return 0


def manifest(frozen: Path, data: Path, out: Path) -> None:
    """Fingerprints of inputs, outputs and scores (plan 6f, run rule)."""
    rec = [p for p in sorted(out.rglob("*.json")) if p.name != "manifest.json"]
    write(out / "manifest.json", {"run": "confirmatory_study5_flores", "written_utc": now(), "registered_commit": REGISTERED_COMMIT,
                                  "program_sha256": sha_file(Path(__file__).resolve()), "model_sha256": MODEL_SHA256,
                                  "frozen_pipeline_files": frozen_check(frozen),
                                  "input_files": {k: v["sha256"] for k, v in read(out / "download.json")["devtest"].items()},
                                  "translated_texts_kept_outside_the_repository": {p.name: sha_file(p) for p in sorted((data / "outputs").glob("*.json"))},
                                  "records": {p.relative_to(out).as_posix(): sha_file(p) for p in rec},
                                  "signatures": read(out / "result.json")["signatures"]})


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=("robots", "download", "register", "sample", "translate", "score"))
    ap.add_argument("codes", nargs="*")
    ap.add_argument("--frozen", type=Path)
    ap.add_argument("--data", type=Path)
    ap.add_argument("--out", type=Path, default=ROOT / "runs" / "confirmatory" / "study5")
    ap.add_argument("--archive", type=Path)
    ap.add_argument("--tokenizer", type=Path)
    ap.add_argument("--part", choices=("a", "b"))
    ap.add_argument("--partial", action="store_true")
    a = ap.parse_args(argv)
    if a.what == "robots":
        return robots(a.out)
    if a.what == "download":
        return download(a.out, a.data)
    if a.what == "register":
        return register(a.out, a.data, a.archive, a.tokenizer)
    if a.what == "sample":
        return sample(a.frozen, a.data, a.out)
    if a.what == "translate":
        return translate(a.frozen, a.data, a.out, a.part, a.codes)
    return score(a.frozen, a.data, a.out, a.partial)


if __name__ == "__main__":
    raise SystemExit(main())
