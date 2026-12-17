# Vidya Open: machine translation of lesson packs with an open model, with automatic quality checks
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Translate the English packs into other languages, by code, at zero cost, and measure the quality of every sentence.

Model: NLLB-200 distilled 600M (Meta AI; licence CC BY-NC 4.0), converted to CTranslate2 int8 and run on the CPU.
The model only TRANSLATES text that already passed the English checks; it never writes new lesson content.

Checks on every sentence (all automatic, all recorded):
  T1 numbers kept      the same numbers appear in the translation (digits are normalised to 0-9);
  T2 maths signs kept  the same + × ÷ = ^ % signs appear;
  T3 round trip        the translation is translated back to English by the same model, and the meaning must match:
                       the NLI model must find entailment in both directions (>= 0.70), or the character overlap
                       (chrF) with the original must be >= 0.60;
  T4 answers           a typed answer must literally appear in its translated fact, and the correct choice must be among
                       the choices; otherwise that exercise is dropped (never guessed).
A sentence that fails T1-T3 is NOT shown in translation: the English original is kept for that sentence.
A lesson is offered to learners only if every sentence passes (A4, 2026-11-21); otherwise the clean English lesson is shown, labelled. It is always labelled
"machine translation, not yet checked by a native speaker", with one tap back to English.

Known limits (stated to users and in the reports): round-trip checks catch dropped or changed meaning but not every
error; grammar after numbers may be imperfect in exercise templates; the English reading-and-writing pack is not
translated because it teaches English itself; the app's buttons and menus are still in English.
"""
from __future__ import annotations

from html import unescape as _xunesc
from xml.sax.saxutils import escape as _xesc

import collections
import copy
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

from . import AUTHOR, __version__
from .provenance import ROOT, canonical_json, sha256_bytes, sha256_file, write_json

MT_DIR = ROOT / "data" / "_cache" / "mt"
MODEL_DIR = MT_DIR / "nllb600-int8"
MODEL_NAME = "facebook/nllb-200-distilled-600M (CTranslate2 int8)"
MODEL_LICENCE = "CC BY-NC 4.0"
OUT_RUN = ROOT / "runs" / "translate"
LESSON_MIN_SHARE = 1.0            # A4 (2026-11-21): a lesson is offered only if EVERY sentence passes; otherwise the clean English lesson is shown, labelled
NBEST = 6                         # D60: candidates tried per still-failing sentence (retry 3)
DRAFTS_DIR = ROOT / "vidya" / "mt_drafts"   # D60 retry 4: AI-drafted translations of still-failing sentences, checked by the same T1-T3 + purity checks
RETRY_BEAM = 5                    # A3: a failed sentence is tried again with a wider search, then clause by clause
CLAUSE_SPLIT = re.compile(r"(?<=[,;:])\s+|\s+(?=(?:because|which|but|so that|while|when|although|unless|whereas)\b)")
LATIN_WORD = re.compile(r"[A-Za-z]{3,}")
BI_ENTAIL_MIN = 0.70
CHRF_MIN = 0.60
SKIP_PACKS = {"literacy-en"}       # teaches English itself: translating "the vowels are a, e, i, o, u" would be wrong

# NLLB code -> (ISO 639-3 code used by the app, English name, writing direction)
LANGS = {
    "hin_Deva": ("hin", "Hindi", "ltr"), "pbt_Arab": ("pbt", "Southern Pashto", "rtl"), "prs_Arab": ("prs", "Dari", "rtl"),
    "guj_Gujr": ("guj", "Gujarati", "ltr"), "spa_Latn": ("spa", "Spanish", "ltr"), "arb_Arab": ("arb", "Standard Arabic", "rtl"),
    "fra_Latn": ("fra", "French", "ltr"), "swh_Latn": ("swh", "Swahili", "ltr"), "urd_Arab": ("urd", "Urdu", "rtl"),
    "ben_Beng": ("ben", "Bengali", "ltr"), "zho_Hans": ("cmn", "Mandarin Chinese (Simplified)", "ltr"), "por_Latn": ("por", "Portuguese", "ltr"),
    "rus_Cyrl": ("rus", "Russian", "ltr"), "ind_Latn": ("ind", "Indonesian", "ltr"), "hau_Latn": ("hau", "Hausa", "ltr"),
    "amh_Ethi": ("amh", "Amharic", "ltr"), "tam_Taml": ("tam", "Tamil", "ltr"), "tel_Telu": ("tel", "Telugu", "ltr"),
    "mar_Deva": ("mar", "Marathi", "ltr"), "pan_Guru": ("pan", "Punjabi", "ltr"), "tur_Latn": ("tur", "Turkish", "ltr"),
    "vie_Latn": ("vie", "Vietnamese", "ltr"), "deu_Latn": ("deu", "German", "ltr"), "yor_Latn": ("yor", "Yoruba", "ltr"),
    "som_Latn": ("som", "Somali", "ltr"), "ukr_Cyrl": ("ukr", "Ukrainian", "ltr"), "pes_Arab": ("pes", "Persian", "rtl"),
    "npi_Deva": ("npi", "Nepali", "ltr"), "tgl_Latn": ("tgl", "Tagalog", "ltr"), "jpn_Jpan": ("jpn", "Japanese", "ltr"),
    "kor_Hang": ("kor", "Korean", "ltr"), "ita_Latn": ("ita", "Italian", "ltr"), "tha_Thai": ("tha", "Thai", "ltr"),
    "mya_Mymr": ("mya", "Burmese", "ltr"), "khm_Khmr": ("khm", "Khmer", "ltr"), "sin_Sinh": ("sin", "Sinhala", "ltr"),
    "kan_Knda": ("kan", "Kannada", "ltr"), "mal_Mlym": ("mal", "Malayalam", "ltr"), "ory_Orya": ("ory", "Odia", "ltr"),
    "zul_Latn": ("zul", "Zulu", "ltr"), "ibo_Latn": ("ibo", "Igbo", "ltr"), "kin_Latn": ("kin", "Kinyarwanda", "ltr"),
    "tgk_Cyrl": ("tgk", "Tajik", "ltr"), "uzn_Latn": ("uzn", "Northern Uzbek", "ltr"), "kaz_Cyrl": ("kaz", "Kazakh", "ltr"),
    "pol_Latn": ("pol", "Polish", "ltr"), "nld_Latn": ("nld", "Dutch", "ltr"), "heb_Hebr": ("heb", "Hebrew", "rtl"),
}


def _all_model_languages() -> dict:
    """Every language the model can write (about 200), added after the hand-checked list above (decision D19).
    Code -> (ISO 639-3, English name from the language registry, direction from the script)."""
    try:
        vocab = json.loads((MODEL_DIR / "tokenizer.json").read_text(encoding="utf-8"))
        codes = sorted({t["content"] for t in vocab.get("added_tokens", []) if re.fullmatch(r"[a-z]{3}_[A-Z][a-z]{3}", t["content"])})
        reg = {x["code"]: x["name"] for x in json.loads((ROOT / "data" / "taxonomy" / "languages_iso639_3.json").read_text(encoding="utf-8"))}
    except Exception:
        return {}
    seen = {v[0] for v in LANGS.values()}
    out = {}
    for c in codes:
        iso, script = c.split("_")
        if c in LANGS or c == "eng_Latn" or iso not in reg:
            continue
        tag = iso if iso not in seen else f"{iso}-{script}"          # a language written in two scripts gets two packs
        seen.add(tag)
        out[c] = (tag, reg[iso] + ("" if tag == iso else f" ({script})"), "rtl" if script in {"Arab", "Hebr", "Thaa", "Nkoo", "Syrc"} else "ltr")
    return out


LANGS.update(_all_model_languages())

SIGNS = "+×÷=^%"
WORD = re.compile(r"[A-Za-z]{2,}")
NUM = re.compile(r"\d+(?:\.\d+)?")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9“\"'(])")


def ascii_digits(s: str) -> str:
    # D60: only the decimal digits of other scripts (૩ -> 3). Superscripts and subscripts (², ₃) are kept: they carry meaning (log₃, x²).
    return "".join(str(unicodedata.decimal(c)) if c.isdecimal() and not c.isascii() else c for c in s)


# 29 Nov 2026: the open model often writes a visarga (Gujarati \u0a83, Bengali \u0983, Devanagari \u0903 ...) where the English has a colon
# ("Example: 38" -> "ઉદાહરણઃ 38"). A visarga at the end of a word, before a space or the end, is turned back into ":" - but only as many
# times as the English has colons that the translation lacks, so real word-final visargas (પુનઃ, ক্রমশঃ) are kept.
VISARGA = "\u0903\u0983\u0a03\u0a83\u0b03\u0b83\u0c03\u0c83\u0d03\u0d83\u0d83\u1b04"
_VIS_END = re.compile("([" + VISARGA + "])(?=\\s|$|[\"\u201d\u2019)])")


def colon_marks(en: str, tr: str) -> str:
    need = en.count(":") - tr.count(":")
    if need <= 0 or not tr:
        return tr
    out, k = [], 0
    for part in _VIS_END.split(tr):
        if len(part) == 1 and part in VISARGA and k < need:
            out.append(":"); k += 1
        else:
            out.append(part)
    return "".join(out)


SYMBOLS = set("|Σ√∞≤≥≠±π∫∑∏′″→←⇒") | {chr(c) for c in range(0x2070, 0x20A0)} | set("¹²³")
ALLOW_LATIN = {"log", "sin", "cos", "tan", "lim", "exp", "max", "min", "mod", "gcd", "lcm", "kWh", "mol", "kPa", "kcal", "MHz", "GHz", "rpm",
               "DNA", "RNA", "ATP", "GDP", "USB", "Wi-Fi", "opp", "adj", "hyp", "sine", "cosine", "tangent", "det", "trace"}   # D60: function names, units and abbreviations that stay in Latin letters in every language


KEEP_NAMES = ("Vidya Open", "Brunel University London", "Oak National Academy", "Merkle", "Wikidata", "OLED", "PIN", "ECDSA",
              "AES-GCM", "SHA-256", "Esc", "Enter", "Escape", "YYYY-MM-DD", "GNU AGPL", "CC BY-SA", "CC BY-NC", "ISO", "NLLB-200",
              "MADLAD-400", "FLORES-200", "LaBSE", "WordNet", "CC0", "GCSE", "Tab", "m/s²", "KS", "UNESCO", "ISCED-F", "Open Government Licence", "GNU AGPL-3.0", "AGPL-3.0", "ETHICAL_CHARTER.md", "JavaScript", "MSc", "UK", "KP26 Research Lab", "WebGPU")   # D61: exact case-sensitive names, never ordinary words
CODE_WORDS = {"for", "while", "if", "else", "elif", "print", "input", "def", "return", "import", "True", "False", "None"}   # D61


def symbols(s: str) -> list[str]:
    """Special signs that must survive translation exactly: super/subscripts, |, Σ, √, ≤ ... and the gap line _____."""
    return sorted([c for c in s if c in SYMBOLS] + ["_____"] * s.count("_____"))


SIGNED_NUM = re.compile(r"[-\u2212]\s?(?=\d)")    # D62: a minus sign written right before a number (-7309, − 3)
SCRIPT_OF = {"Ethi": ("ETHIOPIC",), "Arab": ("ARABIC",), "Deva": ("DEVANAGARI",), "Beng": ("BENGALI",), "Cyrl": ("CYRILLIC",),
             "Hans": ("CJK", "FULLWIDTH"), "Hant": ("CJK", "FULLWIDTH"), "Gujr": ("GUJARATI",), "Taml": ("TAMIL",), "Telu": ("TELUGU",),
             "Guru": ("GURMUKHI",), "Latn": ("LATIN",)}


def structure(s: str) -> tuple:
    """D62: minus signs before numbers and square brackets must survive translation in the same number
    (an audit found -7309 for 7309 and lost matrix brackets that passed T1/T2)."""
    s = s.replace("\uff3b", "[").replace("\uff3d", "]")
    return (len(SIGNED_NUM.findall(s)), s.count("["), s.count("]"))


def foreign_letters(en: str, tr: str, nllb: str) -> list[str]:
    """D62: letters of a third script in a translation (e.g. Arabic مثلث inside Amharic). Latin letters are judged by the
    purity rule, Greek letters are maths; a letter that is also in the English is a copied symbol."""
    own = SCRIPT_OF.get(nllb.rpartition("_")[2])
    if not own:
        return []
    bad = []
    for ch in tr:
        if not ch.isalpha() or ch.isascii() or ch in en:
            continue
        name = unicodedata.name(ch, "")
        if "GREEK" in name or "MODIFIER LETTER" in name or any(o in name for o in own) or "LATIN" in name:
            continue
        bad.append(ch)
    return bad


def needs_translation(s: str) -> bool:
    return bool(s) and bool(WORD.search(s))


def numbers(s: str) -> list[str]:
    return sorted(NUM.findall(ascii_digits(s).replace(",", "")))


def chrf(a: str, b: str, n_max: int = 6, beta: float = 2.0) -> float:
    """Character n-gram F-score (chrF), a standard machine-translation metric; here between original and round-trip English."""
    a, b = re.sub(r"\s+", " ", a.lower().strip()), re.sub(r"\s+", " ", b.lower().strip())
    if not a or not b:
        return 0.0
    scores = []
    for n in range(1, n_max + 1):
        ga = [a[i:i + n] for i in range(len(a) - n + 1)]
        gb = [b[i:i + n] for i in range(len(b) - n + 1)]
        if not ga or not gb:
            continue
        from collections import Counter
        ca, cb = Counter(ga), Counter(gb)
        match = sum((ca & cb).values())
        p, r = match / len(gb), match / len(ga)
        scores.append(0.0 if p + r == 0 else (1 + beta ** 2) * p * r / (beta ** 2 * p + r))
    return sum(scores) / len(scores) if scores else 0.0


class Engine:
    """NLLB through CTranslate2. Every translation is cached, so a re-run is fast and gives the same text."""

    def __init__(self, nllb: str):
        self.nllb = nllb
        self.iso = LANGS[nllb][0]
        self.path = MT_DIR / f"cache-{self.iso}.json"
        self.cache = json.loads(self.path.read_text(encoding="utf-8")) if self.path.exists() else {"fwd": {}, "bt": {}}
        if not self.cache.get("d60_masked"):                           # D60: re-translate anything whose symbols the old helper flattened
            for k in ("fwd", "fwd5", "fwdn", "bt", "btn"):
                for src_ in [x for x in self.cache.get(k, {}) if any(c in SYMBOLS for c in x)]:
                    del self.cache[k][src_]
            self.cache["d60_masked"] = True
        self.tr = self.tok = None
        self.calls = 0

    def _load(self):
        import ctranslate2
        import transformers
        self.tr = ctranslate2.Translator(str(MODEL_DIR), device="cpu", inter_threads=1, intra_threads=0, compute_type="int8")
        self.tok = transformers.AutoTokenizer.from_pretrained(str(MODEL_DIR))

    def _run(self, texts: list[str], src: str, tgt: str, beam: int) -> list[str]:
        if self.tr is None:
            self._load()
        self.tok.src_lang = src
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = [""] * len(texts)
        for s in range(0, len(order), 24):
            idx = order[s:s + 24]
            toks = [self.tok.convert_ids_to_tokens(self.tok.encode(texts[i], truncation=True, max_length=200)) for i in idx]
            res = self.tr.translate_batch(toks, target_prefix=[[tgt]] * len(idx), beam_size=beam, max_batch_size=24,
                                          max_decoding_length=256, repetition_penalty=1.1)
            for i, r in zip(idx, res):
                out[i] = colon_marks(texts[i], ascii_digits(self.tok.decode(self.tok.convert_tokens_to_ids(r.hypotheses[0][1:]), skip_special_tokens=True).strip()))
            self.calls += len(idx)
        return out

    # D60 placeholder protection: the model turns ², ₃, √ ... into plain digits. Each formula token is swapped for a placeholder
    # number before translation and put back after; a missing or doubled placeholder makes the translation fail (left as is).
    MASK = re.compile(r"[^\s]*[|Σ√∞≤≥≠±π∫∑∏′″→←⇒\u2070-\u209f¹²³][^\s]*")

    @staticmethod
    @staticmethod
    def _ph_base(text: str, n: int) -> int:
        """D61: choose placeholder numbers that never collide with a number already in the text (e.g. a literal 8801)."""
        nums = set(re.findall(r"\d+", text))
        base = 8801
        while any(str(base + k) in nums or any(str(base + k) in x for x in nums) for k in range(max(n, 1))):
            base += 1000
        return base

    @staticmethod
    def mask(text: str):
        n = len(Engine.MASK.findall(text))
        if not n:
            return text, []
        base = Engine._ph_base(text, n)
        spans = []

        def rep(m):
            tok = m.group(0)
            core = tok.rstrip(".,;:?!")
            tail = tok[len(core):]
            spans.append(core)
            return f"{base + len(spans) - 1}{tail}"
        return Engine.MASK.sub(rep, text), [base] + spans

    @staticmethod
    def unmask(out: str, spans: list) -> str:
        if not spans:
            return out
        base, spans = spans[0], spans[1:]
        for k, sp in enumerate(spans):
            ph = re.compile(r"(?<!\d)" + str(base + k) + r"(?!\d)")       # whole number only, never inside 18801 or 88010
            if len(ph.findall(out)) != 1:
                return out                                              # left with the placeholder: fails the number and symbol checks
            out = ph.sub(lambda m: sp, out)
        return out

    def _masked(self, texts: list[str], fn) -> list[str]:
        ms = [self.mask(x) for x in texts]
        outs = fn([m[0] for m in ms])
        return [self.unmask(o, m[1]) if m[1] else o for o, m in zip(outs, ms)]

    def forward(self, texts: list[str]) -> None:
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache["fwd"]]
        for s in range(0, len(todo), 240):
            part = todo[s:s + 240]
            for src, tgt in zip(part, self._masked(part, lambda xs: self._run(xs, "eng_Latn", self.nllb, beam=3))):
                self.cache["fwd"][src] = tgt
            self.save()

    def forward_wide(self, texts: list[str]) -> None:
        """A3 retry: wider beam, cached under its own key so the first-pass text never changes."""
        c = self.cache.setdefault("fwd5", {})
        todo = [t for t in dict.fromkeys(texts) if t not in c]
        for s in range(0, len(todo), 240):
            part = todo[s:s + 240]
            for src, tgt in zip(part, self._masked(part, lambda xs: self._run(xs, "eng_Latn", self.nllb, beam=RETRY_BEAM))):
                c[src] = tgt
            self.save()

    def forward_nbest(self, texts: list[str], n: int = NBEST) -> None:
        """D60 retry 3: n different candidate translations per failed sentence (beam 8), cached under "fwdn".
        Each candidate meets exactly the same checks; the first one that passes is used. Passing first-pass text never changes."""
        c = self.cache.setdefault("fwdn", {})
        todo = [t for t in dict.fromkeys(texts) if t not in c]
        if not todo:
            return
        if self.tr is None:
            self._load()
        self.tok.src_lang = "eng_Latn"
        for s in range(0, len(todo), 16):
            part = todo[s:s + 16]
            ms = [self.mask(x) for x in part]
            toks = [self.tok.convert_ids_to_tokens(self.tok.encode(m[0], truncation=True, max_length=200)) for m in ms]
            res = self.tr.translate_batch(toks, target_prefix=[[self.nllb]] * len(part), beam_size=max(8, n), num_hypotheses=n, max_batch_size=16,
                                          max_decoding_length=256, repetition_penalty=1.1)
            for x, m, r in zip(part, ms, res):
                c[x] = list(dict.fromkeys(self.unmask(ascii_digits(self.tok.decode(self.tok.convert_tokens_to_ids(h[1:]), skip_special_tokens=True).strip()), m[1]) for h in r.hypotheses))
            self.calls += len(part)
            if s % 160 == 0:
                self.save()
        self.save()

    def back_nbest(self, texts: list[str], n: int = 4) -> None:
        """Up to n different English back-translations per text (beam n), cached under "btn". Used to check AI drafts of
        short interface words, where one back-translation is often a different but valid word ("भिन्न" -> "different")."""
        c = self.cache.setdefault("btn", {})
        todo = [t for t in dict.fromkeys(texts) if t not in c]
        if not todo:
            return
        if self.tr is None:
            self._load()
        self.tok.src_lang = self.nllb
        for s in range(0, len(todo), 24):
            part = todo[s:s + 24]
            toks = [self.tok.convert_ids_to_tokens(self.tok.encode(x, truncation=True, max_length=200)) for x in part]
            res = self.tr.translate_batch(toks, target_prefix=[["eng_Latn"]] * len(part), beam_size=n, num_hypotheses=n, max_batch_size=24,
                                          max_decoding_length=128, repetition_penalty=1.1)
            for x, r in zip(part, res):
                c[x] = [ascii_digits(self.tok.decode(self.tok.convert_tokens_to_ids(h[1:]), skip_special_tokens=True).strip()) for h in r.hypotheses]
            self.calls += len(part)
        self.save()

    def back(self, texts: list[str]) -> None:
        todo = [t for t in dict.fromkeys(texts) if t not in self.cache["bt"]]
        for s in range(0, len(todo), 240):
            part = todo[s:s + 240]
            for src, tgt in zip(part, self._masked(part, lambda xs: self._run(xs, self.nllb, "eng_Latn", beam=1))):
                self.cache["bt"][src] = tgt
            self.save()

    def save(self):
        MT_DIR.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.cache, ensure_ascii=False), encoding="utf-8")


def split_sentences(text: str) -> list[str]:
    return [s for s in SENT_SPLIT.split(text.strip()) if s]


LABSE_DIR = ROOT / "data" / "_cache" / "labse"
_LABSE = None


def labse_scores(pairs):
    global _LABSE
    if not pairs:
        return []
    if _LABSE is None:
        from sentence_transformers import SentenceTransformer
        _LABSE = SentenceTransformer("sentence-transformers/LaBSE", cache_folder=str(LABSE_DIR))
    a = _LABSE.encode([p[0] for p in pairs], normalize_embeddings=True, batch_size=64)
    b = _LABSE.encode([p[1] for p in pairs], normalize_embeddings=True, batch_size=64)
    return list((a * b).sum(1))


_COURSE_TERMS = None


_LESSON_SENTS = None


def lesson_sentence_lists():
    """Sentences of 4+ words per lesson (body, facts, mistakes, objectives): the hard wrong pairs for sentence calibration."""
    global _LESSON_SENTS
    if _LESSON_SENTS is None:
        _LESSON_SENTS = []
        for f in sorted((ROOT / "packs").glob("*-en.json")):
            for s in json.loads(f.read_text(encoding="utf-8"))["skills"]:
                xs = [y for x in (s.get("body") or []) + (s.get("facts") or []) + (s.get("objectives") or []) for y in split_sentences(x)]
                _LESSON_SENTS.append(sorted({y for y in xs if len(y.split()) >= 4}))
    return _LESSON_SENTS


def course_term_lists():
    global _COURSE_TERMS
    if _COURSE_TERMS is None:
        _COURSE_TERMS = []
        for f in sorted((ROOT / "packs").glob("*-en.json")):
            pk = json.loads(f.read_text(encoding="utf-8"))
            _COURSE_TERMS.append(sorted({g["term"] for s in pk["skills"] for g in s.get("glossary") or []}))
    return _COURSE_TERMS


WORDNET_DIR = ROOT / "data" / "_cache" / "nltk_data"   # Princeton WordNet 3.0 (WordNet licence, permissive); fetched once by the build
_ART = re.compile(r"^(a|an|the|to)\s+", re.I)


def same_meaning(en: str, back: str) -> bool:
    """D60: True if a back-translation of a 1-3 word draft names the same thing as the English: the two share a WordNet synset
    (after removing a/an/the/to and plural endings). Used only for AI drafts of short terms; never for whole sentences."""
    try:
        import nltk
        if str(WORDNET_DIR) not in nltk.data.path:
            nltk.data.path.insert(0, str(WORDNET_DIR))
        from nltk.corpus import wordnet as wn
        norm_ = lambda x: _ART.sub("", x.strip(" .!?\"'“”‘’").lower()).replace(" ", "_")
        a, b = norm_(en), norm_(back)
        if not a or not b:
            return False
        A = set(wn.synsets(a)) or set(wn.synsets(wn.morphy(a) or a))
        B = set(wn.synsets(b)) or set(wn.synsets(wn.morphy(b) or b))
        return bool(A & B)
    except LookupError:
        return False


TERMS_DIR = ROOT / "vidya" / "mt_terms"
REVIEW_DIR = ROOT / "vidya" / "mt_review"   # D61: reviewer decisions per sentence (confirmed / rewritten), keyed by the English
GATE_REVIEW = True                           # D61 release gate: only code-built or reviewed sentences reach learners
_SK = [("tion", "sn"), ("sion", "sn"), ("ph", "f"), ("sh", "s"), ("ch", "c"), ("kh", "k"), ("gh", "g"), ("th", "t"), ("dh", "d"), ("bh", "b"), ("ck", "k"), ("qu", "kv"), ("x", "ks")]


def skeleton(x: str) -> str:
    """Consonant outline of a word, used to spot an English word merely spelled in another script (mango ~ મંગો: m-n-g)."""
    x = x.lower()
    for a, b in _SK:
        x = x.replace(a, b)
    x = re.sub("[^a-z]", "", x).replace("c", "k").replace("q", "k").replace("w", "v").replace("z", "j")
    x = re.sub("[aeiouyh]", "", x)
    return re.sub(r"(.)\1+", r"\1", x)


def load_terms(iso: str) -> dict:
    f = TERMS_DIR / f"{iso}.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"terms": {}, "loanwords": []}


def terms_forms(terms: dict, term: str) -> list[str]:
    return [f for k, fs in terms.items() if k.partition("@")[0].lower() == term for f in fs]


_PLURAL: dict[str, bool] = {}


def _plural_ok(term: str) -> bool:
    """D61 fix: -s/-es counts as the same dictionary term only for nouns; for a word used mainly as a verb ("mean"), "means"
    is a different word (the old "means" -> મધ્યક bug). Same rule as vidya/engine/recurring_terms.py."""
    if term not in _PLURAL:
        try:
            import nltk
            if str(WORDNET_DIR) not in nltk.data.path:
                nltk.data.path.insert(0, str(WORDNET_DIR))
            from nltk.corpus import wordnet as wn
            h = term.split()[-1]
            _PLURAL[term] = len(wn.synsets(h, wn.NOUN)) >= len(wn.synsets(h, wn.VERB))
        except LookupError:
            _PLURAL[term] = True
    return _PLURAL[term]


def missing_terms(en: str, tr: str, terms: dict, subject: str) -> list[str]:
    """D60 key-word dictionary: every dictionary term in the English must appear in the translation in an accepted form."""
    out = []
    for key, forms in terms.items():
        term, _, subj = key.partition("@")
        if subj and subj != subject:
            continue
        if re.search(r"(?<![A-Za-z])" + re.escape(term) + (r"(?:s|es)?" if _plural_ok(term) else "") + r"(?![A-Za-z])", en, re.I) and not any(f in tr for f in forms):
            out.append(key)
    return out


def transliterations(en: str, tr: str, loanwords: list[str], native: tuple = ()) -> list[str]:
    """D60: words of the translation that only spell an English word of the sentence in another script (not an approved loanword).
    Capitalised words inside the sentence are names and are left to the dictionary (e.g. Venus = શુક્ર)."""
    from unidecode import unidecode
    def is_name(w):                                                         # capitalised and not an ordinary English word (WordNet): Gutenberg, Leonardo
        if not w[0].isupper():
            return False
        if en.find(w) > 0:
            return True
        try:
            import nltk
            if str(WORDNET_DIR) not in nltk.data.path:
                nltk.data.path.insert(0, str(WORDNET_DIR))
            from nltk.corpus import wordnet as wn
            return not wn.synsets(w.lower())
        except LookupError:
            return False
    words = [w for w in re.findall(r"[A-Za-z][A-Za-z'-]{3,}", en) if not is_name(w)]
    sks = {skeleton(w): w for w in words if len(skeleton(w)) >= 3}
    hits = []
    for w in [x for x in re.findall(r"[^\s.,;:!?()\[\]“”‘’«»„\"'/|=+×÷<>-]+", tr) if not x.isascii()]:
        if any(w.startswith(l) for l in loanwords) or any(w.startswith(x) for x in native):
            continue
        s = skeleton(unidecode(w))
        if len(s) >= 3 and s in sks:
            hits.append(f"{w}~{sks[s]}")
    return hits


FRAMES = [("FILL", re.compile(r"^Fill the gap:\s+(.+)$")), ("WWM", re.compile(r"^Which word means:\s+“(.+)”$")),
          ("WDM", re.compile(r"^What does “(.+)” mean\?$")), ("TIM", re.compile(r"^That is the meaning of “(.+)”\.$"))]


_SUFFIX = ("", "નો", "ની", "નું", "ને", "થી", "માં", "નાં", "ના", "એ", "ો", "ે")
_BOUND = r"[\s.,;:!?()\[\]{}\"'“”‘’«»—–\-/]"


def replace_word(text: str, old: str, new: str) -> str:
    """D60 fix: replace `old` only as a whole word (left boundary, then end/boundary
    or a known case suffix), never inside a longer word (the અંશેટર bug)."""
    suf = "|".join(sorted((re.escape(x) for x in _SUFFIX if x), key=len, reverse=True))
    pat = re.compile(r"(?:(?<=^)|(?<=" + _BOUND + r"))" + re.escape(old) + r"(?=(?:" + suf + r")?(?:" + _BOUND + r"|$))")
    return pat.sub(lambda m: new, text, count=1)


def _wordlen(text: str, a: int, b: int) -> int:
    """Length of the word around text[a:b]: letters and digits of spaced scripts join a word; CJK, spaces and signs do not."""
    j = lambda ch: (ch.isalnum() or unicodedata.category(ch) in ("Mn", "Mc")) and not (0x3000 <= ord(ch) <= 0x9FFF or 0xF900 <= ord(ch) <= 0xFAFF)
    while a > 0 and j(text[a - 1]):
        a -= 1
    while b < len(text) and j(text[b]):
        b += 1
    return b - a


def gap_hit(ans_t: str, fact_t: str, ans_en: str = "", fact_en: str = "", prompt_en: str = ""):
    """D63: where the blank goes in a translated gap sentence. Among all places where the answer occurs, prefer the ones where it
    is a whole word (or the shortest word that holds it, e.g. a stem with a case ending); if the English fact has the same number
    of such places, take the same one as the English blank (A plan ... is a lesson _____). An answer of 1-2 characters must be a
    whole word (never the c inside "source"). Returns a match object or None."""
    ms = list(re.finditer(re.escape(ans_t), fact_t, flags=re.I)) if ans_t else []
    if not ms:
        return None
    if len(ans_t) <= 2:                                     # a short answer may touch other signs, never a letter of its own script or a digit next to a digit
        def kind(ch):
            if ch.isdigit():
                return "digit"
            n = unicodedata.name(ch, "?").split()[0]
            return n if ch.isalpha() and n not in ("CJK", "HIRAGANA", "KATAKANA", "THAI", "LAO", "KHMER", "MYANMAR") else None   # scripts written without spaces
        def clash(m):
            b = fact_t[m.start() - 1] if m.start() else " "
            a = fact_t[m.end()] if m.end() < len(fact_t) else " "
            return (kind(b) is not None and kind(b) == kind(m.group(0)[0])) or (kind(a) is not None and kind(a) == kind(m.group(0)[-1]))
        ms = [m for m in ms if not clash(m)]
        if not ms:
            return None
    extra = [_wordlen(fact_t, m.start(), m.end()) - len(m.group(0)) for m in ms]
    best = [m for m, e in zip(ms, extra) if e == min(extra)]
    if len(best) > 1 and ans_en and fact_en and "_____" in prompt_en:
        en = [m for m in re.finditer(re.escape(ans_en), fact_en, flags=re.I) if _wordlen(fact_en, m.start(), m.end()) == len(m.group(0))]
        before = prompt_en.split("_____")[0]
        k = len([m for m in re.finditer(re.escape(ans_en), before, flags=re.I) if _wordlen(before, m.start(), m.end()) == len(m.group(0))])
        if len(en) == len(best) and k < len(best):
            return best[k]
    return best[0]


def gated_release_ok(iso: str, s: str | None = None, text: str | None = None) -> bool:
    """D61: the audit-gated route is released only when runs/translate/audit/<iso>-release-gate.json says its audit passed
    (fresh seed, 30 sentences, 0 serious errors, grader recorded)."""
    f = OUT_RUN / "audit" / f"{iso}-release-gate.json"
    try:
        g = json.loads(f.read_text(encoding="utf-8"))
        rt = g.get("routes", {}).get("reviewed-rewrite-gated", {})
        if not rt.get("pass"):
            return False
        if s is None:
            return True
        pools = [rt.get("released_pool", {}).get("sentences", {})] + [a.get("released_pool", {}).get("sentences", {}) for a in rt.get("later_audits", []) if a.get("pass")]
        return any(p.get(s) == text for p in pools)             # only sentences (with this exact text) that an audit covered
    except (OSError, ValueError):
        return False


class PackTranslator:
    def __init__(self, engine: Engine, use_nli: bool = True):
        self.e = engine
        self.use_nli = use_nli
        self.verdict: dict[str, dict] = {}       # English sentence -> {"ok", "t1", "t2", "bi", "chrf"}

    # ---- sentence-level translation with checks
    def _check(self, pairs: list[tuple[str, str]]) -> list[dict]:
        """Checks T1-T3 plus script purity for (English, translation) pairs."""
        self.e.back([f for _, f in pairs])
        bts = [self.e.cache["bt"][f] for _, f in pairs]
        bi = [None] * len(pairs)
        if self.use_nli:
            from .nli import judge
            J = judge()
            need = [i for i, (s, _) in enumerate(pairs) if len(s.split()) >= 3]
            ab = J.probs([(pairs[i][0], bts[i]) for i in need])
            ba = J.probs([(bts[i], pairs[i][0]) for i in need])
            for i, x, y in zip(need, ab, ba):
                bi[i] = min(x["entailment"], y["entailment"])
            J.save()
        out = []
        for (s, f), b, be in zip(pairs, bts, bi):
            t1 = numbers(s) == numbers(f)
            t2 = all(s.count(c) == f.count(c) for c in SIGNS) and symbols(s) == symbols(f) and structure(s) == structure(f or "")
            c = chrf(s, b)
            t3 = (be is not None and be >= BI_ENTAIL_MIN) or c >= CHRF_MIN
            pure = self.pure(s, f)
            terms = self.__dict__.setdefault("_terms", load_terms(self.e.iso))
            miss = missing_terms(s, f or "", terms.get("terms", {}), getattr(self, "subject", "")) if f else []
            tl = transliterations(s, f or "", terms.get("loanwords", []), tuple(terms.get("native_words", []))) if f and not self.e.nllb.endswith("_Latn") else []
            out.append({"ok": bool(t1 and t2 and t3 and pure and f and not miss and not tl), "t1": t1, "t2": t2, "bi": be, "chrf": round(c, 3), "pure": pure, "text": f,
                        **({"missing_terms": miss} if miss else {}), **({"transliterated": tl} if tl else {})})
        return out

    def pure(self, en: str, tr: str) -> bool:
        """Script purity (A4): in a non-Latin language, a Latin-letter word may appear only if it is in the English as a term."""
        if getattr(self, "subject", "") == "computing" and en.strip() == tr.strip() and en.strip() in CODE_WORDS:
            return True                                                     # D61: a programming keyword shown as a term stays as code
        if foreign_letters(en, tr, self.e.nllb):                            # D62: no letters of a third script
            return False
        if self.e.nllb.endswith("_Latn"):
            same = self.__dict__.setdefault("_terms", load_terms(self.e.iso)).get("same_spelling", [])
            return tr.strip() != en.strip() or not needs_translation(en) or en.strip() in same   # Latin script: an unchanged copy is not a translation, except a reviewed same-spelling word (D62: mt_terms same_spelling, e.g. fr "Jupiter")
        # D60: an English word copied into a non-Latin translation is not a translation. Allowed in Latin letters: function names and
        # units (ALLOW_LATIN), code (move_forward()), names (capitalised inside the English sentence), and an English term in brackets
        # right after its translation ("સમાંતર શ્રેણીઓ (arithmetic sequences)"), the author's terms rule.
        for nm in KEEP_NAMES:                                               # D61: product, place and standard names copied exactly
            if nm in en and nm in tr:
                en, tr = en.replace(nm, " "), tr.replace(nm, " ")
        src = {w.lower() for w in LATIN_WORD.findall(en)}
        names = {m.group(1).lower() for m in re.finditer(r"(?<=[a-z,;] )([A-Z][a-z]+)", en)}
        code = {w.lower() for w in re.findall(r"[A-Za-z_]+(?=\()|[A-Za-z]+_[A-Za-z_]+|(?<=_)[A-Za-z]+", en)}
        code |= {part for c_ in list(code) for part in c_.split("_") if part}                    # move_forward() -> move, forward
        code |= {w.lower() for w in re.findall(r"\b[A-Z]{2,}\b", en)} | {w.lower() for w in re.findall(r"\b[A-Z][a-z]?[a-z]{1,2}\b(?=\s*=)", en)}   # AND, OR, SOH; Sxy = 3
        for m in re.finditer(r"\([^()]*\)", en):                            # a formula copied exactly from the English, e.g. (B|not A)
            if re.search(r"\b[A-Z]\b", m.group(0)) and m.group(0) in tr:
                tr = tr.replace(m.group(0), " ")
        brackets = {w.lower() for m in re.finditer(r"[^\x00-\x7F][^()]*\(([^()]*)\)", tr) for w in LATIN_WORD.findall(m.group(1))}
        for w in LATIN_WORD.findall(tr):
            lw = w.lower()
            if lw not in src:
                return False
            if not (lw in {a.lower() for a in ALLOW_LATIN} or lw in names or lw in code or lw in brackets):
                return False
        return True

    def prepare(self, sentences: list[str]) -> None:
        from vidya.engine.patterns import apply as engine_apply      # D61: code-built sentences first (validated patterns only)
        subj = getattr(self, "subject", "")
        for x in sentences:
            self.__dict__.setdefault("seen_in", {}).setdefault(x, set()).add(subj)
        built = engine_apply(self, [x for x in dict.fromkeys(sentences) if not self._known(x)])
        self.verdict.update(built)
        sentences = [x for x in sentences if x not in built]
        framed = {}
        for s in dict.fromkeys(sentences):
            for key, rx in FRAMES:
                m = rx.match(s)
                if m:
                    framed[s] = (key, m.group(1))
                    break
        sentences = [x for x in sentences if x not in framed] + [slot for _, slot in framed.values()] + (["Fill the gap:"] if "Fill the gap:" in sentences else [])
        self._prepare(sentences)
        self.apply_reviews([x for x in sentences] + [slot for _, slot in framed.values()])   # D61: before frames, so a frame sees its reviewed slot
        self._frames(framed)

    def frame(self, key: str):
        """D60: the checked translation of a fixed question frame, e.g. "That is the meaning of “{0}”." -> "એ “{0}” નો અર્થ છે.".
        Written once per language (vidya/mt_drafts/<iso>.json "frames") and accepted only if its worked example passes the draft checks."""
        fc = self.__dict__.setdefault("_frame_ok", {})
        if key not in fc:
            f = DRAFTS_DIR / f"{self.e.iso}.json"
            d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
            tpl, ex = (d.get("frames") or {}).get(key), (d.get("frame_examples") or {}).get(key)
            ok = bool(tpl and ex and "{0}" in tpl and re.fullmatch(re.escape(tpl).replace(re.escape("{0}"), ".+"), ex[1]) and self._check_draft([(ex[0], ex[1])])[0]["ok"])
            fc[key] = tpl if ok else None
        return fc[key]

    def _frames(self, framed: dict) -> None:
        for s, (key, slot) in framed.items():
            tpl, v = self.frame(key), self.verdict.get(slot) if needs_translation(slot) else {"ok": True, "text": slot}
            if tpl and v and v["ok"]:
                self.verdict[s] = {"ok": True, "t1": True, "t2": True, "bi": None, "chrf": None, "pure": True, "text": tpl.replace("{0}", v["text"]), "retry": "frame", "slot": slot}
            else:
                self.verdict[s] = {"ok": False, "t1": True, "t2": True, "bi": None, "chrf": None, "pure": True, "text": None, "frame": key, "slot_ok": bool(v and v["ok"]), "frame_ok": bool(tpl)}
        tpl = self.frame("FILL")
        if tpl and "Fill the gap:" in self.verdict:
            self.verdict["Fill the gap:"] = {"ok": True, "t1": True, "t2": True, "bi": None, "chrf": None, "pure": True, "text": tpl.split("{0}")[0].strip(), "retry": "frame"}
        elif "Fill the gap:" in self.verdict:
            self.verdict["Fill the gap:"] = {**self.verdict["Fill the gap:"], "ok": False}

    def _prepare(self, sentences: list[str]) -> None:
        sents = [s for s in dict.fromkeys(sentences) if needs_translation(s) and not self._known(s)]
        if not sents:
            return
        self.e.forward(sents)
        for s, v in zip(sents, self._check([(s, self.e.cache["fwd"][s]) for s in sents])):
            self.verdict[s] = v
        # ---- A3 retry 1: wider beam for failed sentences
        bad = [s for s in sents if not self.verdict[s]["ok"]]
        if bad:
            self.e.forward_wide(bad)
            for s, v in zip(bad, self._check([(s, self.e.cache["fwd5"][s]) for s in bad])):
                if v["ok"]:
                    self.verdict[s] = {**v, "retry": "wide-beam"}
        # ---- A3 retry 2: clause by clause (every clause must pass on its own)
        bad = [s for s in sents if not self.verdict[s]["ok"] and len(s.split()) >= 8]
        parts = {s: [c for c in CLAUSE_SPLIT.split(s) if c.strip()] for s in bad}
        parts = {s: c for s, c in parts.items() if len(c) >= 2}
        clauses = list(dict.fromkeys(c for cs in parts.values() for c in cs))
        if clauses:
            self.e.forward(clauses)
            cv = dict(zip(clauses, self._check([(c, self.e.cache["fwd"][c]) for c in clauses])))
            for s, cs in parts.items():
                if all(cv[c]["ok"] for c in cs):
                    joined = " ".join(cv[c]["text"] for c in cs)
                    if numbers(s) == numbers(joined):
                        self.verdict[s] = {"ok": True, "t1": True, "t2": True, "bi": None, "chrf": None, "pure": True, "text": joined, "retry": "clauses"}
        # ---- D60 retry 3: other candidate translations (n-best), same checks
        bad = [s for s in sents if not self.verdict[s]["ok"]]
        if bad:
            self.e.forward_nbest(bad)
            seen_txt = {s: {self.e.cache["fwd"].get(s), self.e.cache.get("fwd5", {}).get(s)} for s in bad}
            pairs = [(s, c) for s in bad for c in self.e.cache["fwdn"].get(s, []) if c and c not in seen_txt[s]]
            for (s, c), v in zip(pairs, self._check(pairs) if pairs else []):
                if v["ok"] and not self.verdict[s]["ok"]:
                    self.verdict[s] = {**v, "retry": "n-best"}
        # ---- D60 retry 3b: term repair. A translation that fails only on the key-word dictionary or on a copied English word gets the
        # wrong rendering of that term (the model's own translation of the term, or the copied word) replaced by the dictionary form;
        # the repaired sentence must then pass every check again.
        self._term_repair([s for s in sents if not self.verdict[s]["ok"] and (self.verdict[s].get("missing_terms") or self.verdict[s].get("transliterated"))])
        # ---- D60 retry 4: AI drafts (vidya/mt_drafts/<iso>.json), same checks; labelled in the app and the reports
        bad = [s for s in sents if not self.verdict[s]["ok"]]
        drafts = self.drafts()
        pairs = [(s, drafts[s]) for s in bad if drafts.get(s)]
        for (s, c), v in zip(pairs, self._check_draft(pairs) if pairs else []):
            if v["ok"]:
                self.verdict[s] = {**v, "retry": "ai-draft", **({"check": "term shown with its English original in brackets"} if re.search(r"[^\x00-\x7F]\s*\([A-Za-z][^()]*\)\s*$", c) else {}),
                                   **({"scope": getattr(self, "subject", "")} if len(s.split()) <= 3 else {})}   # D61: a word's checked meaning holds only in its own course
            else:
                self.verdict[s] = {**self.verdict[s], "draft_failed": {k: v[k] for k in ("t1", "t2", "bi", "chrf", "pure")}}

    def _check_draft(self, pairs: list[tuple[str, str]]) -> list[dict]:
        """Same checks as _check. For a short draft (1-3 words, where no meaning model is used) the round trip may match any of
        4 back-translations, the rule already used for AI-drafted interface words (D49): one word often comes back as a valid synonym."""
        out = self._check(pairs)
        clean = lambda i: out[i]["t1"] and out[i]["t2"] and out[i]["pure"] and not out[i].get("missing_terms") and not out[i].get("transliterated")
        short = [i for i, (s, _) in enumerate(pairs) if len(s.split()) <= 3 and not out[i]["ok"] and clean(i)]
        if short:
            self.e.back_nbest([pairs[i][1] for i in short])
            for i in short:
                s, f = pairs[i]
                c = max([chrf(s, b) for b in self.e.cache["btn"].get(f, [])] + [out[i]["chrf"] or 0])
                backs = self.e.cache["btn"].get(f, []) + [self.e.cache["bt"].get(f, "")]
                if c >= CHRF_MIN or any(b.strip(" .!?").lower() == s.strip(" .!?").lower() for b in backs):
                    out[i] = {**out[i], "ok": True, "chrf": round(c, 3), "check": "n-best back-translation (short draft)"}
                elif any(same_meaning(s, b) for b in backs):
                    out[i] = {**out[i], "ok": True, "chrf": round(c, 3), "check": "WordNet: a back-translation shares a meaning with the English word"}
            still = [i for i in short if not out[i]["ok"]]
            if still:
                th = self.labse_threshold()
                if th is not None:
                    sc = labse_scores([(pairs[i][0], pairs[i][1]) for i in still])
                    for i, v in zip(still, sc):
                        if v >= th:
                            out[i] = {**out[i], "ok": True, "labse": round(float(v), 3), "check": f"LaBSE {v:.3f} >= calibrated threshold {th:.3f}"}
            still = [i for i in short if not out[i]["ok"]]
            for i in still:                                               # D61: in-context round trip
                ev = self._in_context(*pairs[i])
                if ev:
                    out[i] = {**out[i], "ok": True, "check": f"in-context round trip: {ev}"}
        longs = [i for i, (s, _) in enumerate(pairs) if len(s.split()) >= 4 and not out[i]["ok"] and clean(i)]
        if longs:
            th = self.labse_threshold("sentence")
            if th is not None:
                for i, v in zip(longs, labse_scores([pairs[i] for i in longs])):
                    if v >= th:
                        out[i] = {**out[i], "ok": True, "labse": round(float(v), 3), "check": f"LaBSE sentence {v:.3f} >= calibrated threshold {th:.3f}"}
        return out

    def _known(self, s: str) -> bool:
        """D61: a verdict counts as known unless it is a word checked only for another course (scope), which is checked again here."""
        v = self.verdict.get(s)
        return bool(v) and v.get("scope") in (None, getattr(self, "subject", ""))

    def _in_context(self, en: str, tr: str):
        """D61: a short word that NLLB cannot round-trip on its own (rare words come back as unrelated sentences) is confirmed
        when a course sentence that already passed its own checks (not by a draft rule) contains the English word, its translation
        contains this exact word, and the back-translation of that translated sentence contains the English word again
        (or a WordNet synonym). Returns the evidence sentence, or None."""
        e = en.strip(" .!?").lower()
        if len(tr) < 2 or not re.search(r"[A-Za-z]", e):
            return None
        rx = re.compile(r"(?<![A-Za-z])" + re.escape(e) + r"(?:s|es)?(?![A-Za-z])", re.I)
        syn = None
        for s, v in self.verdict.items():
            if not v.get("ok") or s.strip(" .!?").lower() == e or len(s.split()) < 4 or v.get("retry") in ("ai-draft", "code-built", "frame"):
                continue
            if getattr(self, "subject", "") not in self.__dict__.get("seen_in", {}).get(s, ()):   # evidence only from the same course (same sense)
                continue
            t = v.get("text") or ""
            if not rx.search(s) or tr not in t:
                continue
            back = self.e.cache["bt"].get(t, "")
            if rx.search(back):
                return s
            if syn is None:
                import nltk
                if str(WORDNET_DIR) not in nltk.data.path:
                    nltk.data.path.insert(0, str(WORDNET_DIR))
                from nltk.corpus import wordnet as wn
                syn = {l.name().replace("_", " ").lower() for ss in wn.synsets(e.replace(" ", "_")) for l in ss.lemmas()} - {e}
            if any(re.search(r"(?<![A-Za-z])" + re.escape(x) + r"(?![A-Za-z])", back, re.I) for x in syn if len(x) > 2):
                return s
        return None

    def labse_threshold(self, kind: str = "term"):
        """D60: per-language LaBSE threshold, calibrated before use. Correct pairs = short terms whose first-pass machine translation
        passed every check; wrong pairs = (a) another term's translation from the same course (hard) and (b) a random term's
        translation, leaving out any pair whose English words share a WordNet meaning or contain each other. Threshold = the larger
        99.5th percentile of the two wrong-pair sets. Saved with all counts in runs/translate/labse/<iso>.json."""
        cache = self.__dict__.setdefault("_labse_th", {})
        if kind in cache:
            return cache[kind]
        saved = OUT_RUN / "labse" / f"{self.e.iso}{'' if kind == 'term' else '-sentences'}.json"
        if saved.exists() and "--recalibrate" not in sys.argv:              # calibrate once per language; rerun with --recalibrate
            cache[kind] = json.loads(saved.read_text(encoding="utf-8"))["threshold"]
            return cache[kind]
        import random
        rnd = random.Random(20261124)
        lf = OUT_RUN / "ledger" / f"{self.e.iso}.json"                 # the whole language (all courses), not just the course being built
        src = json.loads(lf.read_text(encoding="utf-8"))["ledger"] if lf.exists() else {s: {"ok": v["ok"], "method": v.get("retry", "first-pass"), "text": v.get("text")} for s, v in self.verdict.items()}
        short_ = lambda s: 2 < len(s) and len(s.split()) <= 3
        pos = sorted((s, v["text"]) for s, v in src.items() if v["ok"] and v.get("method") == "first-pass" and (short_(s) if kind == "term" else len(s.split()) >= 4))
        if len(pos) < 200:
            return None                                                     # not enough correct pairs yet: no LaBSE decision
        txt = dict(pos)
        neg_h, neg_r = [], []
        for course_terms in (course_term_lists() if kind == "term" else lesson_sentence_lists()):
            ok_terms = [x for x in course_terms if x in txt]
            for en in ok_terms:
                others = [o for o in ok_terms if o != en and o.lower() not in en.lower() and en.lower() not in o.lower() and not same_meaning(en, o)]
                if others:
                    neg_h.append((en, txt[rnd.choice(others)]))
        for en, tr in pos:
            o, otr = rnd.choice(pos)
            if o != en and not same_meaning(en, o) and o.lower() not in en.lower() and en.lower() not in o.lower():
                neg_r.append((en, otr))
        import numpy as np
        P, H, R = (np.array(labse_scores(x)) for x in (pos, neg_h, neg_r))
        th = float(max(np.percentile(H, 99.5), np.percentile(R, 99.5)))
        cache[kind] = th
        write_json(OUT_RUN / "labse" / f"{self.e.iso}{'' if kind == 'term' else '-sentences'}.json", {"kind": kind, "model": "sentence-transformers/LaBSE (Apache-2.0)", "threshold": round(th, 4),
                   "correct_pairs": len(P), "hard_wrong_pairs": len(H), "random_wrong_pairs": len(R),
                   "correct_accepted": round(float((P >= th).mean()), 4), "hard_wrong_accepted": round(float((H >= th).mean()), 4),
                   "random_wrong_accepted": round(float((R >= th).mean()), 4), "rule": ("AI drafts of 1-3 word terms" if kind == "term" else "AI drafts of sentences of 4+ words; hard wrong pairs = another sentence of the same lesson")
                   + " that already passed the numbers, signs and script checks; threshold = larger 99.5th percentile of the hard and random wrong-pair scores"})
        return th

    def _term_repair(self, bad: list[str]) -> None:
        if not bad:
            return
        terms = self.__dict__.setdefault("_terms", load_terms(self.e.iso)).get("terms", {})
        subj = getattr(self, "subject", "")
        live = {}
        for key, forms in terms.items():
            term, _, sj = key.partition("@")
            if not sj or sj == subj:
                live[term.lower()] = forms[0]
        need = sorted({t_ for s in bad for t_ in live if re.search(r"(?<![A-Za-z])" + re.escape(t_) + r"(?:s|es)?(?![A-Za-z])", s, re.I)})
        plur = [x + "s" for x in need]
        self.e.forward(need + plur)
        self.e.forward_nbest(need)
        wrong = {t_: sorted({w for w in [self.e.cache["fwd"].get(t_), self.e.cache["fwd"].get(t_ + "s")] + self.e.cache.get("fwdn", {}).get(t_, [])
                             if w and len(w) >= 2 and w not in terms_forms(terms, t_)}, key=len, reverse=True) for t_ in need}
        pairs = []
        for s in bad:
            v = self.verdict[s]
            cands = [x for x in [v.get("text"), self.e.cache["fwd"].get(s), self.e.cache.get("fwd5", {}).get(s)] + self.e.cache.get("fwdn", {}).get(s, []) if x]
            for c in dict.fromkeys(cands):
                r = c
                for t_ in need:
                    if not re.search(r"(?<![A-Za-z])" + re.escape(t_) + r"(?:s|es)?(?![A-Za-z])", s, re.I) or any(f in r for f in terms_forms(terms, t_)):
                        continue
                    for w in wrong.get(t_, []):
                        r2 = replace_word(r, w, live[t_])
                        if r2 != r:
                            r = r2
                            break
                for hit in v.get("transliterated") or []:
                    w, en_w = hit.split("~", 1)
                    base = en_w.lower().rstrip("s")
                    if base in live:
                        r = replace_word(r, w, live[base])
                if r != c:
                    pairs.append((s, r))
        for (s, r), v in zip(pairs, self._check(pairs) if pairs else []):
            if v["ok"] and not self.verdict[s]["ok"]:
                self.verdict[s] = {**v, "retry": "term-repair"}
        # D61: term-masked round trip. NLLB cannot translate rare school terms back (છેદ -> "cut"), so a repaired sentence is
        # checked with each dictionary term hidden behind the same placeholder on both sides: the rest of the sentence must still
        # pass every check, and the term itself is vouched for by the dictionary (labelled, and audited separately).
        masked, back = [], {}
        for s, r in pairs:
            if self.verdict[s]["ok"]:
                continue
            ms, mr, k = s, r, 0
            base = Engine._ph_base(s + " " + r, 12)
            for t_ in sorted(need, key=len, reverse=True):
                rx = re.compile(r"(?<![A-Za-z])" + re.escape(t_) + r"(?:s|es)?(?![A-Za-z])", re.I)
                form = next((f for f in sorted(terms_forms(terms, t_), key=len, reverse=True) if f in mr), None)
                if form and rx.search(ms) and len(rx.findall(ms)) == mr.count(form):
                    ph = str(base + k); k += 1
                    ms, mr = rx.sub(ph, ms), mr.replace(form, ph)
            rest = [w for w in re.findall(r"[A-Za-z]+", ms)]                 # English words still visible to the round trip
            if k and k <= 2 and len(rest) >= 5 and len(rest) >= 2 * k + 3 and not re.search(r"[A-Za-z]{3,}", re.sub(r"\d+", "", mr)):
                masked.append((ms, mr)); back[(ms, mr)] = (s, r)     # D61 audit fix: at most 2 hidden terms, enough sentence left to test
        for (ms, mr), v in zip(masked, self._check(masked) if masked else []):
            s, r = back[(ms, mr)]
            if v["ok"] and not self.verdict[s]["ok"]:
                self.verdict[s] = {**v, "text": r, "retry": "term-repair", "check": "term-masked round trip (dictionary terms hidden on both sides)"}

    def drafts(self) -> dict:
        """AI drafts for still-failing pieces, plus each key-word dictionary entry as the draft for its own word (subject-aware);
        both go through the same draft checks."""
        key = getattr(self, "subject", "")
        cache = self.__dict__.setdefault("_drafts_by_subject", {})
        if key not in cache:
            f = DRAFTS_DIR / f"{self.e.iso}.json"
            d = dict(json.loads(f.read_text(encoding="utf-8")).get("sentences", {})) if f.exists() else {}
            for k, forms in self.__dict__.setdefault("_terms", load_terms(self.e.iso)).get("terms", {}).items():
                term, _, sj = k.partition("@")
                if sj and sj != key:
                    continue
                for variant in (term, term.capitalize(), term + "s", term.capitalize() + "s"):
                    d.setdefault(variant, forms[0])
            lf = ROOT / "vidya" / "lexicon" / f"{self.e.iso}.json"           # D61: Wikidata words that passed the checks AND agree with NLLB
            if lf.exists():
                cons = {c["id"]: c for c in json.loads((ROOT / "data" / "engine" / "concepts.json").read_text(encoding="utf-8"))["concepts"]}
                for cid, ws in json.loads(lf.read_text(encoding="utf-8"))["words"].items():
                    c = cons.get(cid)
                    if c and c["subject"] in (key, "general") and ws:
                        for variant in (c["en"], c["en"].lower(), c["en"].capitalize()):
                            d.setdefault(variant, ws[0]["word"])
            cache[key] = d
        return cache[key]

    def T(self, text, log: list | None = None, term: bool = False):
        """Translate sentence by sentence. A failing sentence stays in English and is logged as a failure,
        except a short standalone term (title, glossary word, picture label), which may stay English (author's terminology rule)."""
        if not isinstance(text, str) or not needs_translation(text):
            return text
        out = []
        for s in split_sentences(text):
            if not needs_translation(s):
                out.append(s)
                continue
            v = self.verdict.get(s)
            ok = self.ready1(s)
            is_term = term and len(s.split()) <= 4
            if log is not None and not (is_term and not ok):
                log.append(ok)
            out.append(v["text"] if ok else s)
        return " ".join(out)

    def ok(self, text: str) -> bool:
        """Shown to learners only if every sentence passed its checks AND (D61 gate) is release-ready."""
        return all(self.ready1(s) for s in split_sentences(text) if needs_translation(s))

    # ---- D61 release gate: a sentence reaches learners only if it was built by code, or a reviewer confirmed this exact text,
    # or a reviewer's rewrite passed every automatic check again. A frame is ready when its slot is ready.
    def review(self) -> dict:
        if "_review" not in self.__dict__:
            f = REVIEW_DIR / f"{self.e.iso}.json"
            self._review = json.loads(f.read_text(encoding="utf-8")).get("items", {}) if f.exists() else {}
        return self._review

    def _rv(self, s: str) -> dict | None:
        """D61 (word senses): a reviewer decision may be kept for one course only, stored as '<English>@<course>' (e.g. 'feed@farming'
        = animal food, while plain 'feed' in engineering = material entering a process); it wins over the plain entry in that course."""
        R = self.review()
        return R.get(f"{s}@{getattr(self, 'subject', '')}") or R.get(s)

    def ready1(self, s: str) -> bool:
        v = self.verdict.get(s)
        if not v or not v.get("ok"):
            return False
        if not GATE_REVIEW:
            return True
        r = v.get("retry")
        if r in ("code-built", "reviewed-rewrite"):
            return True
        if r == "reviewed-rewrite-gated":                                  # D61 (author's choice): released only after its audit passed
            return gated_release_ok(self.e.iso, s, v.get("text"))
        if r == "frame":
            slot = v.get("slot")
            return slot is None or not needs_translation(slot) or self.ready1(slot)
        rv = self._rv(s)
        return bool(rv and rv.get("status") == "confirmed" and rv.get("tr") == v.get("text"))

    def apply_reviews(self, sents: list[str]) -> None:
        """Reviewer rewrites become candidates that must pass every automatic check (same as drafts); a failed rewrite leaves
        the sentence not ready (shown as being checked), never the unreviewed machine text."""
        subj = getattr(self, "subject", "")
        R = {s: r for s in dict.fromkeys(sents) for r in [self._rv(s)] if r}
        sc = lambda s: {"scope": subj} if f"{s}@{subj}" in self.review() else {}     # a course-only decision is checked again in other courses
        pairs = [(s, R[s]["tr"]) for s in R if R[s].get("status") == "rewritten" and R[s].get("tr")
                 and not (self.verdict.get(s, {}).get("retry") == "reviewed-rewrite" and self.verdict[s].get("text") == R[s]["tr"])]
        for (s, tr), v in zip(pairs, self._check_draft(pairs) if pairs else []):
            if v["ok"]:
                self.verdict[s] = {**v, "text": tr, "retry": "reviewed-rewrite", "review_reason": R[s].get("reason"), **sc(s)}
            elif v["t1"] and v["t2"] and v["pure"] and not v.get("missing_terms") and not v.get("transliterated"):
                # D61 (author's decision, 2026-11-24): a reviewed rewrite that passes every deterministic check (numbers, signs,
                # script, dictionary terms, transliteration) but not the NLLB round trip / LaBSE meaning check is kept on a
                # separate audit-gated route; the round-trip result is logged; it reaches learners only after that route's audit passes
                self.verdict[s] = {**v, "ok": True, "text": tr, "retry": "reviewed-rewrite-gated", "review_reason": R[s].get("reason"),
                                   "check": f"deterministic checks pass; round trip logged (chrF {v.get('chrf')}, bi {v.get('bi')}); audit-gated", **sc(s)}
            else:
                self.verdict[s] = {**(self.verdict.get(s) or {}), "ok": False, "review_rewrite_failed": {k: v.get(k) for k in ("t1", "t2", "bi", "chrf", "pure", "missing_terms", "transliterated")},
                                   "text": None}


SVG_TEXT = re.compile(r"(<(?:text|tspan|title)\b[^>]*>)([^<>]+)(?=<)")
SVG_LABEL = re.compile(r'(aria-label=")([^"]+)(")')          # D61: the picture's description read by screen readers


def lesson_strings(s: dict) -> list[str]:
    out = [s.get("title"), s.get("easy"), s.get("deep"), s.get("story"), s.get("activity"), s.get("parent_tip"), s.get("summary")]
    out += s.get("body") or []
    out += s.get("objectives") or []
    for m in s.get("mistakes") or []:
        out += [m["mistake"], m["fix"]]
    ex = s.get("example") or {}
    out += [ex.get("q"), ex.get("a")] + list(ex.get("steps") or [])
    out += s.get("facts") or []
    for g in s.get("glossary") or []:
        out += [g["term"], g["definition"]]
    out += [_xunesc(m.group(2)) for m in SVG_TEXT.finditer(s.get("visual") or "")]
    out += [_xunesc(m.group(2)) for m in SVG_LABEL.finditer(s.get("visual") or "")]
    return [x for x in out if isinstance(x, str)]


def shape_of(prompt: str) -> str:
    return NUM.sub("#", prompt)


def _audit_flag(iso: str) -> dict:
    """D61: the language's latest recorded translation audit (runs/translate/audit/<iso>.json), if any."""
    f = OUT_RUN / "audit" / f"{iso}.json"
    if not f.exists():
        return {"passed": False, "done": False}
    a = json.loads(f.read_text(encoding="utf-8"))
    human = a.get("grader_kind") == "human"                      # an AI-graded audit is recorded but never earns the 🔵 label
    return {"passed": bool(a.get("passed")) and human, "done": True, "grader_kind": a.get("grader_kind"), "date": a.get("date"), "rule": a.get("rule"),
            "ai_audit_passed": bool(a.get("passed")) and not human}


def translate_pack(pack: dict, pt: PackTranslator, lang: tuple[str, str, str]) -> tuple[dict, dict]:
    iso, name, direction = lang
    is_maths = not pack.get("requires_verification", False)
    # ---------- pass 1: collect every sentence that needs translating
    strings: list[str] = [pack["title"], "Fill the gap:"]
    templates: dict[str, str] = {}                      # prompt shape -> sentinel prompt (maths only)
    for s in pack["skills"]:
        strings += lesson_strings(s)
        for it in s["items"]:
            strings += [it.get("hint")] + [c for c in (it.get("choices") or [])] + list((it.get("why") or {}).values())
            if it["type"] in ("text", "choice"):
                strings += [it["answer"]] + list(it.get("alts") or [])
            p = it["prompt"]
            if is_maths and NUM.search(p):
                sh = shape_of(p)
                if needs_translation(sh) and sh not in templates:
                    k = iter(range(7301, 7400))
                    templates[sh] = NUM.sub(lambda m: str(next(k)), p)
            elif not it.get("fact") is not None or it.get("glossary"):
                strings.append(p)
            else:
                strings.append(p)
    strings += list(templates.values())
    sentences = [x for t in strings if isinstance(t, str) for x in split_sentences(t)]
    pt.subject = pack["id"].rsplit("-", 1)[0]                     # D60: subject-specific dictionary terms (e.g. power@maths)
    pt.prepare(sentences)
    T = pt.T

    # ---------- pass 2: rebuild the pack
    out = copy.deepcopy(pack)
    out["id"] = pack["id"].rsplit("-", 1)[0] + "-" + iso
    out["language"], out["direction"] = iso, direction
    out["title"] = T(pack["title"])
    out["licence"] = "CC BY-NC 4.0 (machine translation made with NLLB-200, a CC BY-NC model; the English original is CC BY-SA 4.0)"
    stats = {"lessons": 0, "lessons_offered": 0, "lessons_english_fallback": 0, "sentences": 0, "sentences_ok": 0, "items": 0, "items_kept": 0, "gap_items": 0,
             "gap_items_kept": 0, "templates": len(templates), "templates_ok": 0}
    tmpl_out: dict[str, str | None] = {}
    for sh, sent in templates.items():
        tr = T(sent)
        nums = NUM.findall(sent)
        good = pt.ok(sent) and all(tr.count(n) == 1 for n in nums)
        if good:
            for i, n in enumerate(nums):
                tr = tr.replace(n, "{%d}" % i)
            tmpl_out[sh] = tr
            stats["templates_ok"] += 1
        else:
            tmpl_out[sh] = None
    fill_gap = T("Fill the gap:")
    for s in out["skills"]:
        log: list[bool] = []
        src = next(x for x in pack["skills"] if x["id"] == s["id"])
        for k in ("title", "easy", "deep", "story", "activity", "parent_tip", "summary"):
            if isinstance(s.get(k), str):
                s[k] = T(s[k], log, term=(k == "title"))
        s["body"] = [T(b, log) for b in s.get("body") or []]
        if s.get("objectives"):
            s["objectives"] = [T(o, log) for o in s["objectives"]]
        if s.get("mistakes"):
            s["mistakes"] = [{"mistake": T(m["mistake"], log), "fix": T(m["fix"], log)} for m in s["mistakes"]]
        if s.get("example"):
            s["example"] = {"q": T(s["example"].get("q"), log), "steps": [T(x, log) for x in s["example"].get("steps") or []], "a": T(s["example"].get("a"), log)}
        s["facts"] = [T(f, log) for f in s.get("facts") or []]
        s["glossary"] = [{"term": T(g["term"], log, term=True), "definition": T(g["definition"], log)} for g in s.get("glossary") or []]
        if s.get("visual"):
            s["visual"] = SVG_TEXT.sub(lambda m: m.group(1) + _xesc(T(_xunesc(m.group(2)), log, term=True)), s["visual"])
            s["visual"] = SVG_LABEL.sub(lambda m: m.group(1) + _xesc(T(_xunesc(m.group(2)), log)).replace('"', "&quot;") + m.group(3), s["visual"])   # D59c: escape, so "&" never breaks a picture
        items = []
        for it in s["items"]:
            stats["items"] += 1
            it = dict(it)
            if it.get("hint"):
                it["hint"] = T(it["hint"]) if pt.ok(it["hint"]) else None          # never a half-English hint
            if "fact" in it and it["type"] == "text" and not it.get("glossary"):          # gap item: rebuild from the translated fact
                stats["gap_items"] += 1
                fact_en = src["facts"][it["fact"]]
                if not pt.ok(fact_en) or not pt.ok("Fill the gap:"):
                    continue                                                                # never an English "Fill the gap:" in front of a translated sentence
                fact_t = s["facts"][it["fact"]]
                hit = None
                for cand in [it["answer"]] + list(it.get("alts") or []):
                    ct = T(cand) if pt.ok(cand) or not needs_translation(cand) else None
                    if ct:
                        hit = gap_hit(ct.rstrip("."), fact_t, cand.rstrip("."), fact_en, it.get("prompt", ""))
                        if hit:
                            break
                if not hit:
                    continue                                                                # T4: the answer must literally be in the fact
                it["prompt"] = f"{fill_gap} " + fact_t[:hit.start()] + "_____" + fact_t[hit.end():]
                it["answer"], it["alts"] = hit.group(0), []
                stats["gap_items_kept"] += 1
            else:
                p = it["prompt"]
                if is_maths and NUM.search(p) and needs_translation(shape_of(p)):
                    tm = tmpl_out.get(shape_of(p))
                    if tm is None:
                        continue                                                            # template failed its checks: exercise not offered
                    nums = NUM.findall(p)
                    it["prompt"] = re.sub(r"\{(\d+)\}", lambda m: nums[int(m.group(1))], tm)
                elif needs_translation(p):
                    if not pt.ok(p):
                        continue
                    it["prompt"] = T(p)
                if it["type"] in ("text", "choice") and needs_translation(str(it["answer"])):
                    if not pt.ok(it["answer"]):
                        continue
                    it["answer"] = T(it["answer"])
                    it["alts"] = [T(a) for a in it.get("alts") or [] if pt.ok(a)]
                if it.get("choices"):
                    if not all(pt.ok(c) or not needs_translation(c) for c in it["choices"]):
                        continue
                    old = it["choices"]
                    it["choices"] = [T(c) for c in old]
                    if it.get("why"):
                        it["why"] = {T(k): T(v) for k, v in it["why"].items()} if all(pt.ok(v) for v in it["why"].values()) else {}
                    if it["answer"] not in it["choices"] or len(set(it["choices"])) != len(old):
                        continue                                                            # T4: correct choice must survive, choices stay distinct
            items.append(it)
        s["items"] = items
        stats["items_kept"] += len(items)
        share = sum(log) / len(log) if log else 1.0
        stats["lessons"] += 1
        stats["sentences"] += len(log)
        stats["sentences_ok"] += sum(log)
        offered = share >= LESSON_MIN_SHARE and len(items) >= min(3, len(src["items"]))   # D60: a lesson with no questions in English (e.g. "with a grown-up") is not blocked
        stats["lessons_offered"] += offered
        tr_info = {"sentences": len(log), "sentences_ok": sum(log), "share_ok_pct": int(round(100 * (share))),
                   "ai_drafted": sum(1 for x in lesson_strings(src) for y in split_sentences(x) if pt.verdict.get(y, {}).get("retry") == "ai-draft"),
                   "methods": dict(collections.Counter(pt.verdict[y].get("retry") or "first-pass" for x in lesson_strings(src) for y in split_sentences(x)
                                                       if needs_translation(y) and pt.verdict.get(y, {}).get("ok"))),   # D61: how each sentence was made (labels)
                   "ready": sum(1 for x in lesson_strings(src) for y in split_sentences(x) if needs_translation(y) and pt.ready1(y)),
                   "reviewed_by": "AI (Claude), not a native speaker" if REVIEW_DIR.joinpath(f"{iso}.json").exists() else None}
        if offered:
            s["translation"] = {"status": "machine-ok", **tr_info}
        else:                                                               # A4: never half-translated; show the clean English lesson, labelled
            keep_id, title_tr = s["id"], (T(src["title"]) if pt.ok(src["title"]) else None)
            s.clear(); s.update(copy.deepcopy(src)); s["id"] = keep_id
            if title_tr and title_tr != src["title"]:
                s["title_tr"] = title_tr                                     # D60: the "translation in progress" card shows a checked title
            s["translation"] = {"status": "english-fallback", "lang": "en", "dir": "ltr", **tr_info}
            stats["lessons_english_fallback"] = stats.get("lessons_english_fallback", 0) + 1
    out["facts"] = [{**f, "text": T(f["text"])} for f in pack["facts"]]
    out["stats"] = {"skills": len(out["skills"]), "items": sum(len(s["items"]) for s in out["skills"]), "facts": len(out["facts"])}
    out["translation"] = {"method": "machine translation with automatic checks T1-T4 (vidya/translate.py)", "model": MODEL_NAME,
                          "model_licence": MODEL_LICENCE, "source_pack": pack["id"], "source_content_sha256": pack["content_sha256"],
                          "language_name": name, "reviewed_by_native_speaker": False, "lesson_min_share": LESSON_MIN_SHARE,
                          "bi_entailment_min": BI_ENTAIL_MIN, "chrf_min": CHRF_MIN, **stats,
                          "audit": _audit_flag(iso)}                     # D61: 🔵 only after a recorded audit passed for this language
    out["content_sha256"] = sha256_bytes(canonical_json({"skills": out["skills"], "facts": out["facts"]}))
    return out, stats


def run_language(nllb: str, packs: list[Path] | None = None, use_nli: bool = True) -> dict:
    lang = LANGS[nllb]
    done = OUT_RUN / f"{lang[0]}.json"
    if done.exists() and not packs and "--force" not in sys.argv:
        return json.loads(done.read_text(encoding="utf-8"))          # resumable: a finished language is not translated again
    t0 = time.time()
    eng = Engine(nllb)
    pt = PackTranslator(eng, use_nli)
    files = packs or sorted(p for p in (ROOT / "packs").glob("*-en.json") if p.stem not in SKIP_PACKS)
    res = {"language": lang[1], "iso": lang[0], "nllb": nllb, "direction": lang[2], "packs": {}}
    for f in files:
        pack = json.loads(f.read_text(encoding="utf-8"))
        out, stats = translate_pack(pack, pt, lang)
        write_json(ROOT / "packs" / f"{out['id']}.json", out, pretty=False)
        res["packs"][out["id"]] = stats
        print(f"    {out['id']}: lessons offered {stats['lessons_offered']}/{stats['lessons']}, sentences ok {stats['sentences_ok']}/{stats['sentences']}, "
              f"exercises kept {stats['items_kept']}/{stats['items']}", flush=True)
    tot = {k: sum(p[k] for p in res["packs"].values()) for k in next(iter(res["packs"].values()))}
    v = list(pt.verdict.values())
    res["total"] = tot
    res["sentence_checks"] = {"unique_sentences": len(v), "pass": sum(x["ok"] for x in v), "fail_numbers": sum(not x["t1"] for x in v),
                              "fail_signs": sum(not x["t2"] for x in v),
                              "fail_round_trip": sum(x["t1"] and x["t2"] and x.get("pure", True) and not x["ok"] for x in v),
                              "fail_script_purity": sum(x["t1"] and x["t2"] and not x.get("pure", True) for x in v),
                              "rescued_by_wide_beam": sum(x.get("retry") == "wide-beam" for x in v),
                              "rescued_by_clauses": sum(x.get("retry") == "clauses" for x in v),
                              "rescued_by_nbest": sum(x.get("retry") == "n-best" for x in v),
                              "rescued_by_ai_draft": sum(x.get("retry") == "ai-draft" for x in v),
                              "rescued_by_term_repair": sum(x.get("retry") == "term-repair" for x in v),
                              "mean_chrf": round(sum(x["chrf"] for x in v if x["chrf"] is not None) / max(1, sum(x["chrf"] is not None for x in v)), 3),
                              "mean_bi_entailment": round(sum(x["bi"] for x in v if x["bi"] is not None) / max(1, sum(x["bi"] is not None for x in v)), 3)}
    res["seconds"] = round(time.time() - t0, 1)
    res["model_calls"] = eng.calls
    res["model"], res["model_licence"], res["author"], res["version"] = MODEL_NAME, MODEL_LICENCE, AUTHOR, __version__
    if (MODEL_DIR / "model.bin").exists():
        res["model_sha256"] = (MT_DIR / "model.sha256").read_text().strip() if (MT_DIR / "model.sha256").exists() else sha256_file(MODEL_DIR / "model.bin")
        (MT_DIR / "model.sha256").write_text(res["model_sha256"])
    write_json(OUT_RUN / f"{lang[0]}.json", res)
    write_ledger(lang[0], pt, files)
    return res


def write_ledger(iso: str, pt: "PackTranslator", files: list) -> None:
    """D60 translation ledger: every English sentence of the starter lessons, with its status and method in this language.
    The app shows a lesson in a language only when every sentence in it is ok. failed/<iso>.json lists what still fails,
    with where it is used, so drafts can be written for exactly those sentences."""
    where: dict[str, list[str]] = {}
    for f in files:
        pk = json.loads(Path(f).read_text(encoding="utf-8"))
        if pk.get("title") in pt.verdict:
            where.setdefault(pk["title"], []).append(f"{pk['id']}:title")          # D61: course titles need review too
        for s in pk["skills"]:
            for x in lesson_strings(s) + [y for it in s["items"] for y in [it.get("prompt"), it.get("hint"), str(it.get("answer", ""))] + list(it.get("choices") or [])]:
                for y in split_sentences(x) if isinstance(x, str) else []:
                    if y in pt.verdict:
                        where.setdefault(y, []).append(f"{pk['id']}:{s['id']}")
    led = {s: {"ok": v["ok"], "method": v.get("retry", "first-pass") if v["ok"] else None, **({"text": v["text"]} if v["ok"] else {}),
               **({"check": v["check"]} if v.get("check") else {}), **({"pattern": v["pattern"]} if v.get("pattern") else {}), "ready": pt.ready1(s)} for s, v in pt.verdict.items()}
    write_json(OUT_RUN / "ledger" / f"{iso}.json", {"language": iso, "sentences": len(led), "ok": sum(x["ok"] for x in led.values()),
                                                    "by_method": {m: sum(1 for x in led.values() if x["method"] == m) for m in ("code-built", "reviewed-rewrite", "reviewed-rewrite-gated", "first-pass", "wide-beam", "clauses", "n-best", "term-repair", "frame", "ai-draft")},
                                                    "ready": sum(1 for x in led.values() if x.get("ready")),
                                                    "ledger": led})
    failed = [{"en": s, "used_in": sorted(set(where.get(s, [])))[:5], "uses": len(where.get(s, [])), "machine": v.get("text"),
               "why": {k: v.get(k) for k in ("t1", "t2", "bi", "chrf", "pure", "missing_terms", "transliterated")},
               **({"review_rewrite_failed": v["review_rewrite_failed"]} if v.get("review_rewrite_failed") else {})} for s, v in pt.verdict.items() if not v["ok"]]
    failed.sort(key=lambda r: -r["uses"])
    write_json(OUT_RUN / "failed" / f"{iso}.json", {"language": iso, "failed": len(failed), "items": failed})
    # D61 review queue: sentences that passed the checks, are used, but are not yet release-ready (need a reviewer's decision)
    R = pt.review()
    queue = [{"en": s, "tr": v["text"], "method": v.get("retry") or "first-pass", "uses": len(where.get(s, [])), "used_in": sorted(set(where.get(s, [])))[:3],
              "stale_review": bool(R.get(s))} for s, v in pt.verdict.items()
             if v.get("ok") and not pt.ready1(s) and v.get("retry") not in ("frame", "reviewed-rewrite-gated") and (where.get(s) or re.search(r"\b7[3-9]\d\d\b", s))]
    queue.sort(key=lambda r: (r["used_in"][:1], r["en"]))
    write_json(OUT_RUN / "review_queue" / f"{iso}.json", {"language": iso, "count": len(queue), "items": queue})


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    codes = [a for a in argv if a in LANGS] or list(LANGS)
    for c in codes:
        print(f"== {LANGS[c][1]} ({c})", flush=True)
        r = run_language(c)
        print(f"   done in {r['seconds']} s: lessons offered {r['total']['lessons_offered']}/{r['total']['lessons']}; "
              f"sentences passing {r['sentence_checks']['pass']}/{r['sentence_checks']['unique_sentences']}", flush=True)


if __name__ == "__main__":
    main()
