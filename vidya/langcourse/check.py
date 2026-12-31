# Vidya Open: automatic checks of one language's course texts (words, sentences, conversations, readings)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The texts of a course language (data/langcourse/core/<iso>.txt) are written by AI. This program checks them (decision D90):

  form        every text is there; right script; same kind of end mark; reading help in Latin letters for other scripts;
              no two words of one topic with the same text (a quiz would have two right answers)
  dictionary  is the word in the human-written dictionaries we use for this meaning? (data/langcourse/evidence/<iso>.json)
              The translation tables of Wiktionary and its entries in the language count as one source
  spelling    is every word of every sentence in the word lists of the language?
  meaning     the open model NLLB-200 translates every sentence of three or more English words back to English; the back-translation must say the
              same (two-way entailment >= 0.70, or character overlap >= 0.60) and have the same numbers, as for the lessons (T3).
              For the explanations of the lessons (four or more words) both limits are 0.50: many of them are about words and letters
              ("Put {0} before the word"), and the model translates such sentences less well. So these flags find only clear differences

A text that fails "form" is an error. The other three checks raise flags: a reviewer must read each flagged text and either correct it
or keep it with a reason. No automatic check can prove that a text is good; blind audits and native speakers come after.
With --no-model the meaning check does not run: earlier results stay for texts that have not changed, and "meaning_not_checked" counts the others.
The program ends with an error (exit code 1) when a text has an error of form.

    python3 -m vidya.langcourse.check hin [--no-model]
    python3 -m vidya.langcourse.check --explain hin [--no-model]      the explanations of the lessons (data/langcourse/bank/<iso>.txt)"""
from __future__ import annotations

import json
import re
import sys
import unicodedata

from ..provenance import ROOT, write_json
from . import core

CORE = core.CORE
RUN = ROOT / "runs" / "langcourse" / "check"
EVIDENCE = ROOT / "data" / "langcourse" / "evidence"
WORDLISTS = ROOT / "data" / "_cache" / "langcourse"      # words_<iso>.json, built by scripts/langcourse/evidence.py, not in the repository
NLLB = {"hin": "hin_Deva", "spa": "spa_Latn", "arb": "arb_Arab", "fra": "fra_Latn", "cmn": "zho_Hans", "ben": "ben_Beng", "por": "por_Latn",
        "rus": "rus_Cyrl", "urd": "urd_Arab", "ind": "ind_Latn", "swh": "swh_Latn", "pbt": "pbt_Arab", "prs": "prs_Arab", "guj": "guj_Gujr",
        "hau": "hau_Latn", "amh": "amh_Ethi", "swe": "swe_Latn", "afr": "afr_Latn", "dan": "dan_Latn", "zsm": "zsm_Latn", "cat": "cat_Latn"}
SCRIPT = {"Deva": "DEVANAGARI", "Arab": "ARABIC", "Hans": "CJK", "Beng": "BENGALI", "Cyrl": "CYRILLIC", "Gujr": "GUJARATI", "Ethi": "ETHIOPIC", "Latn": "LATIN"}
END = {"?": "?؟？", ".": ".।۔。።", "!": "!！።"}


def one_at_a_time(slots: int = 2):
    """The models need about 2.5 GB. When several languages are checked at the same time, only two of them hold the models; the others wait in a queue."""
    import fcntl
    import os
    import time
    queue = WORDLISTS / "queue"
    queue.mkdir(parents=True, exist_ok=True)
    mine = queue / f"{time.time_ns()}-{os.getpid()}"
    mine.touch()

    def alive(p):
        try:
            os.kill(int(p.name.split("-")[1]), 0)
            return True
        except ProcessLookupError:
            p.unlink(missing_ok=True)
        except PermissionError:
            return True
        return False
    try:
        while True:
            if next(p for p in sorted(queue.iterdir()) if alive(p)) == mine:
                for n in range(slots):
                    f = open(WORDLISTS / f"models_{n}.lock", "w")
                    try:
                        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        return f                            # free again when the program ends or the file is closed
                    except OSError:
                        f.close()
            time.sleep(1)
    finally:
        mine.unlink(missing_ok=True)


def compare(iso: str, pairs: list, enough: float = 2) -> tuple:
    """pairs of (English, text) -> the back-translations and the entailment in both directions. What is in the caches needs no model and no waiting.
    enough: with this character overlap a text has passed already, and its entailment is not computed (None)."""
    import os
    os.environ.setdefault("OMP_NUM_THREADS", "2")           # two checks at a time share four processors
    from ..nli import judge
    from ..provenance import sha256_bytes
    from ..translate import Engine, chrf
    E, J = Engine(NLLB[iso]), judge()
    seen = lambda a, b: sha256_bytes((a + "\n" + b).encode()) in J.cache
    bt = lambda: [E.cache["bt"].get(t) for _, t in pairs]
    ask = lambda B: [i for i, (en, _) in enumerate(pairs) if chrf(en, B[i]) < enough]      # these need the judge
    lock, B = None, bt()
    if None in B or not all(seen(pairs[i][0], B[i]) and seen(B[i], pairs[i][0]) for i in ask(B)):
        lock = one_at_a_time()
        order = sorted(range(len(pairs)), key=lambda i: len(pairs[i][1]))
        E.back([pairs[i][1] for i in order])
        B = bt()
        two = [(pairs[i][0], B[i]) for i in sorted(ask(B), key=order.index)]
        J.probs(two + [(b, a) for a, b in two])
        if J.new and J.cache_path.exists():                 # another check may have saved its results in the meantime
            J.cache = {**json.loads(J.cache_path.read_text()), **J.cache}
        J.save()
    I = ask(B)
    ab, ba = (dict(zip(I, J.probs([(pairs[i][0], B[i]) if one else (B[i], pairs[i][0]) for i in I]))) for one in (True, False))
    out = B, [ab.get(i) for i in range(len(B))], [ba.get(i) for i in range(len(B))]
    if lock:
        lock.close()
    return out


def script_of(iso: str) -> str:
    return NLLB[iso].split("_")[1]


def norm(w: str, iso: str = "") -> str:
    """For comparing a word with a dictionary: case, vowel marks, stress marks and joiners do not count."""
    w = unicodedata.normalize("NFD", (w or "").strip().lower())
    if iso in NLLB and script_of(iso) == "Arab":
        w = "".join(c for c in w if not ("\u064b" <= c <= "\u0652" or c in "\u0670\u0640"))
        w = w.translate(str.maketrans("يىكۀة", "ییکهه"))
    if iso == "rus":
        w = w.replace("\u0301", "").replace("ё", "е").replace("е\u0308", "е")
    w = unicodedata.normalize("NFC", w).replace("\u200c", "").replace("\u200d", "")
    return re.sub(r"[\s\-–'’ʼ.,!?¿¡،؟।۔。？！]+", " ", w).strip()


def lemma_forms(w: str, iso: str) -> set[str]:
    out = {norm(w, iso)}
    if iso == "hau":                                        # WOLD writes Hausa tones and long vowels (búr̃óodìi); the everyday spelling does not (burodi)
        x = "".join(c for c in unicodedata.normalize("NFD", norm(w)) if not unicodedata.combining(c))
        out.add(re.sub(r"([aeiou])\1", r"\1", x))
    for x in list(out):
        if iso == "swh" and x.startswith("ku"):
            out |= {x[2:], x[3:] if x.startswith("kuw") else x[2:], "-" + x[2:]}
        if iso in ("swe", "dan") and x.startswith(("att ", "at ")):
            out.add(x.split(" ", 1)[1])
        if iso == "afr" and x.startswith("om te "):
            out.add(x[6:])
        if iso == "ben" and x.endswith("া"):
            out.add(x[:-1] + "ানো")
    return out | {re.sub(r"^(la|le|les|l|el|los|las|o|a|os|as|en|ett|et|die|ال) ", "", x) for x in out}


def _versions(x: dict):
    """Every written form of one text: (field, text, reading help)."""
    yield "text", x["t"], x.get("r")
    for k, a in (x.get("alt") or {}).items():
        yield k, a.get("t") or "", a.get("r")


def form_errors(iso: str, d: dict) -> list[tuple[str, str]]:
    err, T = [], d["texts"]
    want = {x["id"]: x for x in core.core_texts()}
    sc = script_of(iso)
    err += [(k, f"missing (English: {want[k]['en']}; {want[k]['note']})") for k in want if k not in T] + [(k, "unknown id") for k in T if k not in want]
    for k in want.keys() & T.keys():
        x, en, kind = T[k], want[k]["en"], k[0]
        sentence = kind == "s" or kind == "t" and k.count(":") == 2
        for name, t, r in [*_versions(x), *(("also", a, "-") for a in x.get("also") or []), *((n, x[n], x.get("pl.r") if n == "pl" else "-") for n in ("pl", "full", "mw") if x.get(n))]:
            if not t:
                err.append((k, f"{name}: empty"))
                continue
            if "  " in t or unicodedata.normalize("NFC", t) != t:
                err.append((k, f"{name}: double space or not NFC"))
            if "/" in t or "(" in t and "(" not in en:
                err.append((k, f"{name}: one form only, no slash and no brackets: {t}"))
            bad = [c for c in t if c.isalpha() and SCRIPT[sc] not in unicodedata.name(c, "") and c not in "ʼʻʹʺ"]
            if bad:
                err.append((k, f"{name}: letters of another script: {''.join(bad[:8])}"))
            if sc == "Latn" and name == "text" and kind in "wutd" and norm(t) == norm(en) and k not in d["same_spelling"]:
                err.append((k, f"written as in English (add @same_spelling {k} | reason, if that is right)"))
            if name in core.ALT or name == "text":
                e, last = re.sub(r"[\"”’»\s]+$", "", en)[-1:], re.sub(r"[\"”“’»«」』\s]+$", "", t)[-1:]
                if sentence and e in END and last not in END[e] + (END["."] if e == "!" else ""):
                    err.append((k, f"{name}: ends with {last!r}, the English with {e!r}"))
                if t.count('"') != en.count('"') and en.count('"') and not re.search("[«»“”„「」‘’]", t):
                    err.append((k, f"{name}: quotation marks"))
            if sc != "Latn" and kind != "x" and name != "also" and r != "-":
                if not r:
                    err.append((k, f"{name}: no reading help"))
                elif any(c.isalpha() and "LATIN" not in unicodedata.name(c, "") and "MODIFIER" not in unicodedata.name(c, "") for c in r):
                    err.append((k, f"{name}: reading help is not in Latin letters: {r}"))
        for a, v in (x.get("alt") or {}).items():
            if v.get("t") == x["t"]:
                err.append((k, f"{a}: the same as the text"))
    by = {}
    for w in core.words()[1]:
        t = T.get("w:" + w["id"], {}).get("t")
        if t:
            by.setdefault((w["unit"], norm(t, iso)), []).append("w:" + w["id"])
    for (u, t), v in by.items():
        for i, a in enumerate(v):
            for b in v[i + 1:]:
                if frozenset((a, b)) not in d["same_word"]:
                    err.append((a, f"same word as {b}: {t} (add @same_word {a} = {b} | reason, if the language has no other everyday word)"))
    return err


def dictionary_status(iso: str, d: dict) -> dict:
    ev = json.loads((EVIDENCE / f"{iso}.json").read_text(encoding="utf-8")) if (EVIDENCE / f"{iso}.json").exists() else {}
    out = {}
    for i in ["w:" + w["id"] for w in core.words()[1]] + [f"d:{n}" for n in core.NUMBERS]:
        x = d["texts"].get(i)
        if not x:
            continue
        mine, kinds = lemma_forms(x["t"], iso), set()
        for e in ev.get(i[2:] if i[0] == "w" else i, []):
            if lemma_forms(e[0], iso) & mine:
                kinds |= {"W" if k == "T" else k for k in e[1]}
        out[i] = "two" if len(kinds) > 1 else "one" if kinds else "none"
    return out


def unknown_words(iso: str, d: dict) -> dict:
    f = WORDLISTS / f"words_{iso}.json"
    if not f.exists() or iso == "cmn":
        return {}
    known = {norm(w, iso) for w in json.loads(f.read_text(encoding="utf-8"))}
    known |= {p for w in list(known) for p in w.split()}
    known |= {p for k, x in d["texts"].items() if k.startswith("n:") for p in norm(x["t"], iso).split()} | {norm(w, iso) for w in d["known"]}
    out = {}
    for k, x in d["texts"].items():
        t = " ".join([v for _, v, _ in _versions(x)] + list(x.get("also") or []) + [x.get("pl") or "", x.get("full") or ""])
        t = re.sub(r"[\"“”«»:;()…—]", " ", t)
        miss = [w for w in norm(t, iso).split() if w not in known and not w.isnumeric()]
        if miss:
            out[k] = sorted(set(miss))
    return out


def stored(name: str, now: dict) -> dict:
    """The meaning results of an earlier run, for the texts that are still the same: now = {id: (English, text)}."""
    f = RUN / name
    old = json.loads(f.read_text(encoding="utf-8")).get("meaning", {}) if f.exists() else {}
    return {k: v for k, v in old.items() if k in now and (v["en"], v["t"]) == tuple(now[k])}


def sentences(d: dict) -> list:
    """The texts whose meaning is checked: (id, English, text)."""
    want = {x["id"]: x["en"] for x in core.core_texts()}
    return [(k if name == "text" else f"{k}/{name}", want[k], t) for k, x in d["texts"].items()
            if k[0] in "st" and len(want.get(k, "").split()) >= 3 for name, t, _ in _versions(x)]


def meaning(iso: str, d: dict) -> dict:
    """Back-translation and meaning check of every sentence (texts of three or more English words)."""
    from ..translate import BI_ENTAIL_MIN, CHRF_MIN, chrf, numbers
    pairs = sentences(d)
    bt, ab, ba = compare(iso, [(en, t) for _, en, t in pairs])
    out = {}
    for (k, en, t), b, x, y in zip(pairs, bt, ab, ba):
        bi, c = min(x["entailment"], y["entailment"]), chrf(en, b)
        out[k] = {"en": en, "t": t, "back": b, "entail": round(bi, 3), "chrf": round(c, 3), "ok": bi >= BI_ENTAIL_MIN or c >= CHRF_MIN, "numbers": numbers(en) == numbers(t)}
    return out


def explanation_errors(iso: str, t: str, en: str) -> list[str]:
    """What is wrong with the form of one explanation: places like {0}, script, spaces, end mark."""
    err, sc, places = [], script_of(iso), lambda x: set(re.findall(r"\{\d\}", x))
    if places(t) != places(en):
        err.append("the places {0} {1} are not the same as in the English")
    bad = [c for c in re.sub(r"\{\d\}" + "".join(rf"|(?<![a-zA-Z]){c}(?![a-zA-Z])" for c in sorted(named(en))), "", t) if c.isalpha() and SCRIPT[sc] not in unicodedata.name(c, "") and c not in "ʼʻʹʺ"]
    if bad:
        err.append("letters of another script: " + "".join(bad[:10]))
    if unicodedata.normalize("NFC", t) != t or "  " in t:
        err.append("double space or not NFC")
    if en[-1] in END and t[-1] not in END[en[-1]] and len(en.split()) > 3:
        err.append(f"ends with {t[-1]!r}, the English with {en[-1]!r}")
    return err


def named(en: str) -> set:
    """Letters that the English names ("a plural that ends in s")."""
    return set(re.findall(r"\b[b-hj-z]\b", en))


def explanations(iso: str, model: bool = True) -> dict:
    """Checks of the explanation texts of the lessons in one language (data/langcourse/bank/<iso>.txt)."""
    from .course import BANK, bank, key
    want = {}
    for p in sorted(core.LESSONS.glob("*.txt"), key=lambda p: (p.stem != "eng", p.stem)):  # the example words come from the first course that has the text
        for x in core.lesson_texts(p.stem) if p.stem not in ("phrases", iso) else []:      # nobody learns the language that they speak
            want.setdefault(key(x["t"]), x)
    d, err, flags = bank(iso), [], {}
    keep = {c[0]: c[1] for c in (core._cells(l[6:]) for _, l in core._lines(BANK / f"{iso}.txt") if l.startswith("@keep "))}
    known = {norm(w, iso) for w in json.loads((WORDLISTS / f"words_{iso}.json").read_text(encoding="utf-8"))} if (WORDLISTS / f"words_{iso}.json").exists() and iso != "cmn" else None
    if known is not None:
        known |= {p for w in list(known) for p in w.split()} | {norm(w, iso) for _, l in core._lines(BANK / f"{iso}.txt") if l.startswith("@known ") for w in l[7:].split()}
        t = core.translation(iso) if (CORE / f"{iso}.txt").exists() else {"texts": {}, "known": set()}
        known |= {norm(w, iso) for w in t["known"]} | {w for x in t["texts"].values() for w in norm(x["t"], iso).split()}
    first = {key(x["t"]) for x in core.lesson_texts("eng")}                                 # the English course comes first; the other courses follow later
    missing, later = [k for k in want if k not in d and k in first], [k for k in want if k not in d and k not in first]
    err += [(k, "not a text of the lessons any more") for k in d if k not in want]
    pairs = []
    for k in d.keys() & want.keys():
        t, en = d[k], want[k]["t"]
        err += [(k, e) for e in explanation_errors(iso, t, en)]
        if known is not None:
            miss = [w for w in norm(re.sub(r"\{\d\}|[\"“”«»:;()…—„]", " ", t), iso).split() if w not in known and w not in named(en) and not w.isnumeric()]
            if miss:
                flags.setdefault(k, []).append("not in the word lists: " + ", ".join(sorted(set(miss))))
        f = (want[k]["f"] or [[]])[0]
        fill = lambda s: re.sub(r"\{(\d)\}", lambda m: f[int(m[1])] if int(m[1]) < len(f) else m[0], s)
        if len(en.split()) >= 4:
            pairs.append((k, fill(en), fill(t)))
    mean = {} if model else stored(f"explain_{iso}.json", {k: (en, t) for k, en, t in pairs})
    if model and pairs:
        from ..translate import chrf
        bt, ab, ba = compare(iso, [(en, t) for _, en, t in pairs], enough=0.5)
        for (k, en, t), b, x, y in zip(pairs, bt, ab, ba):
            bi, c = min(x["entailment"], y["entailment"]) if x else None, chrf(en, b)
            mean[k] = {"en": en, "t": t, "back": b, "entail": None if bi is None else round(bi, 3), "chrf": round(c, 3), "ok": c >= 0.5 or bi >= 0.5}
    for k, v in mean.items():
        if not v["ok"]:
            flags.setdefault(k, []).append("back-translation: " + v["back"])
    s = {"language": iso, "texts": len(d), "missing": len(missing), "missing_of_other_courses": len(later), "form_errors": len(err), "spelling": known is not None or "no word list", "meaning_checked": len(mean), "meaning_not_checked": len(pairs) - len(mean), "meaning_ok": sum(v["ok"] for v in mean.values()),
         "flagged": len(flags), "open_flags": len(flags.keys() - keep.keys())}
    RUN.mkdir(parents=True, exist_ok=True)
    write_json(RUN / f"explain_{iso}.json", {"summary": s, "missing": missing, "missing_of_other_courses": later, "form_errors": err, "flags": {k: [want[k]["t"], d[k], *v] for k, v in flags.items()}, "kept": keep, "meaning": mean})
    print(json.dumps(s), flush=True)
    for e in err[:40]:
        print("   ", *e)
    return s


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    model, bad = "--no-model" not in argv, 0
    for iso in [a for a in argv if not a.startswith("--")]:
        if "--explain" in argv:
            bad += explanations(iso, model)["form_errors"]
            continue
        d = core.translation(iso)
        err = form_errors(iso, d)
        dic, unk = dictionary_status(iso, d), unknown_words(iso, d)
        mean = meaning(iso, d) if model else stored(f"{iso}.json", {k: (en, t) for k, en, t in sentences(d)})
        keep = d["keep"]
        flags = {}
        for k, v in dic.items():
            if v == "none":
                flags.setdefault(k, []).append("not in the dictionaries")
        for k, v in unk.items():
            flags.setdefault(k, []).append("not in the word lists: " + ", ".join(v))
        for k, v in mean.items():
            if not v["ok"]:
                flags.setdefault(k.split("/")[0], []).append(f"back-translation: {v['back']}")
            if not v["numbers"]:
                flags.setdefault(k.split("/")[0], []).append(f"other numbers than in the English: {v['en']}")
        s = {"language": iso, "texts": len(d["texts"]), "form_errors": len(err), "words_two_kinds_of_dictionary": sum(v == "two" for v in dic.values()),
             "words_one_kind": sum(v == "one" for v in dic.values()), "words_in_no_dictionary": sum(v == "none" for v in dic.values()),
             "spelling": (WORDLISTS / f"words_{iso}.json").exists() and iso != "cmn" or "no word list",
             "sentences_checked": len(mean), "sentences_not_checked": len(sentences(d)) - len(mean), "meaning_ok": sum(v["ok"] for v in mean.values()), "flagged": len(flags),
             "flagged_and_kept_with_reason": len(flags.keys() & keep.keys()), "open_flags": len(flags.keys() - keep.keys())}
        RUN.mkdir(parents=True, exist_ok=True)
        write_json(RUN / f"{iso}.json", {"summary": s, "form_errors": err, "dictionary": dic, "flags": flags, "kept": keep, "meaning": mean})
        print(json.dumps(s), flush=True)
        for e in err[:40]:
            print("   ", *e)
        bad += len(err)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
