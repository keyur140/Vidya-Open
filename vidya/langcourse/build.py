# Vidya Open: build the beginner language course for every app language (runs automatically on every build)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One file per language: app/data/langcourse/<iso>.json. The app pairs any two of them: "I speak" S and "I want to learn" T.
Meanings and instructions are shown in S; words, sounds and letters are practised in T.

Where each part comes from, and how sure we are (every item carries its source):
  letters        CLDR exemplar characters (Unicode Consortium)                         -> "standard data"
  days, months   CLDR via the Babel library                                            -> "standard data"
  numbers        number-spelling rules (num2words) and Wiktionary editors; both shown when they agree -> "two sources agree"
  words          Wiktionary translation tables written by editors, cross-checked with the open translation model:
                   both agree -> "two sources agree"; Wiktionary only -> "one human source"; model only -> NOT used
  sentences      the open translation model with the usual checks (numbers kept, meaning kept when translated back)
                   -> "machine translation"; sentences that fail are not used
Adding a language to the app (any language with a translated pack) adds its course on the next build, with no extra code."""
from __future__ import annotations

import json
import re
import sys
import time
import unicodedata
import urllib.request

from .. import AUTHOR
from . import content_sha256, module_file
from ..provenance import ROOT, write_json
from .concepts import NUMBERS, SENTENCES, UNITS
from .wiktionary_extract import NUMBER_WORDS, OUT as WIKT

OUT = ROOT / "app" / "data" / "langcourse"
RUN = ROOT / "runs" / "langcourse"
CACHE = ROOT / "data" / "_cache" / "cldr"
# app language (ISO 639-3) -> (Wiktionary codes in preference order, CLDR/Babel locale, num2words code or None, NLLB code)
LANG = {
    "eng": (["en"], "en", "en", "eng_Latn"), "hin": (["hi"], "hi", None, "hin_Deva"), "spa": (["es"], "es", "es", "spa_Latn"),
    "arb": (["ar"], "ar", "ar", "arb_Arab"), "fra": (["fr"], "fr", "fr", "fra_Latn"), "cmn": (["cmn", "zh"], "zh-Hans", None, "zho_Hans"),
    "ben": (["bn"], "bn", "bn", "ben_Beng"), "por": (["pt"], "pt", "pt", "por_Latn"), "rus": (["ru"], "ru", "ru", "rus_Cyrl"),
    "urd": (["ur"], "ur", None, "urd_Arab"), "ind": (["id"], "id", "id", "ind_Latn"), "swh": (["sw"], "sw", None, "swh_Latn"),
    "pbt": (["ps"], "ps", None, "pbt_Arab"), "prs": (["prs", "fa"], "fa-AF", "fa", "prs_Arab"), "guj": (["gu"], "gu", None, "guj_Gujr"),
    "hau": (["ha"], "ha", None, "hau_Latn"), "amh": (["am"], "am", "am", "amh_Ethi"),
}
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"


def norm(w: str) -> str:
    w = unicodedata.normalize("NFC", (w or "").strip().lower())
    return re.sub(r"[\s‌‍\-–'’.,!?¿¡،؟。？！]+", " ", w).strip()


def cldr_letters(locale: str, iso: str = "") -> list[str]:
    """The letters of a language from Unicode CLDR. Without internet and without a saved copy: the letters that the module of iso has already."""
    f = CACHE / f"{locale}.json"
    if not f.exists():
        try:
            return _fetch_letters(locale, f)
        except OSError:
            if (OUT / module_file(iso)).exists():
                return json.loads((OUT / module_file(iso)).read_text(encoding="utf-8"))["letters"]
            raise
    return _letters(locale, f)


def _fetch_letters(locale: str, f) -> list[str]:
    url = f"https://raw.githubusercontent.com/unicode-org/cldr-json/main/cldr-json/cldr-misc-full/main/{locale}/characters.json"
    data = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30).read()
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)
    return _letters(locale, f)


def _letters(locale: str, f) -> list[str]:
    j = json.loads(f.read_text(encoding="utf-8"))
    ex = j["main"][locale]["characters"]["exemplarCharacters"].strip("[]")
    out = []
    for tok in re.findall(r"\{[^}]+\}|\\u[0-9a-fA-F]{4}|.", ex):
        tok = tok.strip("{}")
        if tok.startswith("\\u"):
            tok = chr(int(tok[2:], 16))
        if tok.strip() and tok not in "-\\":
            out.append(tok)
    return out


def cldr_calendar(locale: str) -> dict:
    """Weekday and month names of one CLDR locale. Babel before 2.19 mixes locales up when many are read in one program:
    a table that a language takes over from the CLDR root is then filled with the names of a language read earlier
    (ISSUES.md, row LC1). So an old Babel is refused, and names that are only the CLDR root's own codes (Sun, M01) count
    as "no data"."""
    import babel
    from babel import Locale
    if tuple(int(x) for x in babel.__version__.split(".")[:2]) < (2, 19):
        raise RuntimeError(f"Babel {babel.__version__} mixes up the calendar names of languages; install babel>=2.19")
    L = Locale.parse(locale.replace("-", "_"))
    days = [L.days["stand-alone"]["wide"][i] for i in (6, 0, 1, 2, 3, 4, 5)]          # Sunday first
    months = [L.months["stand-alone"]["wide"][i] for i in range(1, 13)]
    if days[0] == "Sun":
        days = []
    if months[0] == "M01":
        months = []
    return {"days": days, "months": months, "language_name_native": L.get_display_name(L) or ""}


SCRIPT_WORD = {"Latn": "LATIN", "Deva": "DEVANAGARI", "Arab": "ARABIC", "Hans": "CJK", "Beng": "BENGALI", "Cyrl": "CYRILLIC",
               "Gujr": "GUJARATI", "Ethi": "ETHIOPIC"}


def in_script(word: str, script: str | None) -> bool:
    """True if most letters of the word belong to the expected script (stops, e.g., Cyrillic Dungan under 'Chinese')."""
    if not script:
        return True
    key = SCRIPT_WORD.get(script)
    letters = [ch for ch in word if ch.isalpha()]
    if not key or not letters:
        return True
    hits = sum(1 for ch in letters if key in unicodedata.name(ch, ""))
    return hits >= 0.8 * len(letters)


VARIETY_TAGS = {"Hokkien", "Cantonese", "Dungan", "Hakka", "Wu", "Teochew", "Min", "Xiang", "Gan", "Jin", "Shanghainese", "Taishanese",
                "Min-Nan", "Min-Dong", "Taiwanese", "Egyptian-Arabic", "Moroccan-Arabic", "Gulf-Arabic", "Levantine-Arabic", "Iraqi-Arabic",
                "Hijazi-Arabic", "Sudanese-Arabic", "Tunisian-Arabic", "Algerian-Arabic", "Iranian-Persian"}


def clean_word(w: str, script: str | None) -> str:
    """Wiktionary writes Chinese as 'traditional /simplified'; keep the simplified form for Simplified Chinese."""
    if script == "Hans" and "/" in w:
        return w.split("/")[-1].strip()
    return w.strip()


def pick_translation(entries: list, pos: str, hint: str, codes: list[str], script: str | None = None):
    """Best Wiktionary translation for this sense: same part of speech, translation sense mentioning the hint if possible,
    written in the language's own script."""
    cands = []
    for e in entries:
        if pos not in ("phrase", "particle", "intj") and e.get("pos") not in (pos, "num", "name"):
            continue
        for t in e["translations"]:
            if t.get("code") not in codes or not in_script(t["word"], script):
                continue
            score = (10 if hint and hint.split()[0] in (t.get("sense") or "").lower() else 0) + (5 - codes.index(t["code"]))
            tags = t.get("tags") or []
            if any(x in tags for x in ("obsolete", "archaic", "dated", "rare", "vulgar", "slang", "literary")):
                score -= 20
            if any(x in tags for x in VARIETY_TAGS):
                continue                                   # another language or variety filed under the same code (Hokkien, Dungan, ...)
            cands.append((score, t))
    if not cands:
        return None
    cands.sort(key=lambda x: -x[0])
    best = dict(cands[0][1])
    best["word"] = clean_word(best["word"], script)
    return best


def build_language(iso: str, wikt: dict, engine=None) -> dict:
    codes, locale, n2w, nllb = LANG[iso]
    t0 = time.time()
    items, stats = [], {"two_sources": 0, "one_human_source": 0, "model_only_not_used": 0, "missing": 0}
    for unit_id, unit_title, unit_icon, words in UNITS:
        for word, pos, hint, pic in words:
            cid = f"{unit_id}:{word}"
            if iso == "eng":
                items.append({"id": cid, "unit": unit_id, "word": word, "picture": pic, "source": "English", "check": "source language"})
                continue
            t = pick_translation(wikt.get(word) or [], pos, hint, codes, nllb.split("_")[1])
            mt = engine.translate_word(word, pos) if engine else None
            if not t:
                stats["model_only_not_used" if mt else "missing"] += 1
                continue
            agree = bool(mt) and norm(mt) in {norm(t["word"])} | {norm(x) for x in re.split(r"[,/;]", t["word"])}
            stats["two_sources" if agree else "one_human_source"] += 1
            items.append({"id": cid, "unit": unit_id, "word": t["word"], "roman": t.get("roman"), "picture": pic,
                          "source": "Wiktionary" + (" + translation model" if agree else ""), "check": "two sources agree" if agree else "one human source"})
    numbers = []
    for n in NUMBERS:
        words = set()
        if n2w:
            try:
                from num2words import num2words
                words.add(num2words(n, lang=n2w))
            except Exception:
                pass
        wt = pick_translation(wikt.get(NUMBER_WORDS[n]) or [], "num", "number", codes, nllb.split("_")[1]) if iso != "eng" else {"word": NUMBER_WORDS[n]}
        wword = wt["word"] if wt else None
        if wword:
            words.add(wword)
        if not words:
            continue
        agree = bool(n2w) and bool(wword) and len({norm(w) for w in words}) == 1
        numbers.append({"n": n, "word": wword or sorted(words)[0], "roman": (wt or {}).get("roman"),
                        "check": "two sources agree" if agree or iso == "eng" else ("number rules" if not wword else "one human source")})
    cal = cldr_calendar(locale)
    letters = cldr_letters(locale, iso)
    sentences = []
    if engine and iso != "eng":
        for en, pic in SENTENCES:
            tr = engine.translate_sentence(en)
            if tr:
                sentences.append({"en": en, "text": tr, "picture": pic, "check": "machine translation"})
    elif iso == "eng":
        sentences = [{"en": en, "text": en, "picture": pic, "check": "source language"} for en, pic in SENTENCES]
    units = [{"id": u, "title": t, "icon": i} for u, t, i, _ in UNITS]
    data = {"format": "vidya-langcourse/1", "language": iso, "locale": locale, "author": AUTHOR,
            "language_name_native": cal["language_name_native"], "units": units, "letters": letters, "numbers": numbers,
            "days": cal["days"], "months": cal["months"], "items": items, "sentences": sentences,
            "sources": {"letters": "CLDR exemplar characters (Unicode Consortium, Unicode licence)", "days_months": "CLDR via Babel",
                        "words": "English Wiktionary translation tables (CC BY-SA), via the kaikki.org extraction; cross-checked with NLLB-200",
                        "sentences": "NLLB-200 distilled (CC BY-NC 4.0) with round-trip checks"},
            "licence": "CC BY-SA 4.0 (contains Wiktionary data)", "status": "automatically built; not yet checked by a native speaker"}
    data["content_sha256"] = content_sha256(data)
    OUT.mkdir(parents=True, exist_ok=True)
    write_json(OUT / module_file(iso), data, pretty=False)
    return {"language": iso, "words": len(items), "numbers": len(numbers), "letters": len(letters), "sentences": len(sentences),
            **stats, "seconds": round(time.time() - t0, 1)}


class CourseEngine:
    """Thin wrapper over the lesson translation engine (same model, same cache, same checks)."""

    def __init__(self, nllb: str):
        from ..translate import Engine, PackTranslator
        self.eng = Engine(nllb)
        self.pt = PackTranslator(self.eng, use_nli=True)

    def prepare(self, words, sentences):
        self.pt.prepare(list(words) + list(sentences))

    def translate_word(self, word, pos):
        t = self.eng.cache["fwd"].get(word)
        return t.strip(" .。") if t else None

    def translate_sentence(self, s):
        v = self.pt.verdict.get(s)
        return self.eng.cache["fwd"][s] if v and v["ok"] else None


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    wikt = json.loads(WIKT.read_text(encoding="utf-8")) if WIKT.exists() else {}
    from ..translate import OUT_RUN
    langs = ["eng"] + sorted(p.stem for p in OUT_RUN.glob("*.json") if p.stem in LANG)        # every language with translated packs
    if argv:
        langs = [l for l in langs if l in argv] or argv
    RUN.mkdir(parents=True, exist_ok=True)
    summary = {}
    words = [w for _, _, _, ws in UNITS for w, _, _, _ in ws]
    for iso in langs:
        eng = None
        if iso != "eng":
            eng = CourseEngine(LANG[iso][3])
            eng.prepare(words, [s for s, _ in SENTENCES])
        summary[iso] = build_language(iso, wikt, eng)
        if eng:
            eng.eng.save()
        print("  course", summary[iso], flush=True)
        write_json(RUN / "summary.json", {"languages": summary, "pairs": len(summary) * (len(summary) - 1)})
    write_json(OUT / "index.json", sorted(summary), pretty=False)
    return summary


if __name__ == "__main__":
    main()
