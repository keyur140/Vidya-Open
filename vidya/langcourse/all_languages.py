# Vidya Open: a "Learn a language" module for every one of the 7,923 ISO 639-3 languages
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every language gets a module. How much is inside depends only on checked data that exists for it:
  tier 1  full course    letters, numbers, days and months, everyday words with pictures, simple sentences   (app languages)
  tier 2  basics course  CLDR letters, numbers, days and months, plus Wiktionary words if any              (CLDR languages)
  tier 3  word course    20 or more everyday words from Wiktionary editors, with pictures                  (Wiktionary languages)
  tier 4  info module    name, code, status (living, extinct...), direction; "course not yet available - help build it"
Nothing is machine-generated in tiers 2-4. The index (app/data/langcourse/modules.json) lists all 7,923 modules; a module file
is written only when there is something to learn. Runs automatically on every build."""
from __future__ import annotations

import json
import re
import unicodedata

from ..provenance import ROOT, write_json
from . import module_file, tier_of
from .build import LANG, NUMBERS, NUMBER_WORDS, OUT, UNITS, WIKT, cldr_calendar, cldr_letters, pick_translation

# Wiktionary and CLDR often use a macrolanguage code; the app's full courses use the main individual language.
MACRO_TO_APP = {"ara": "arb", "swa": "swh", "pus": "pbt", "zho": "cmn", "msa": "zsm", "fas": "pes", "est": "ekk", "lav": "lvs", "aze": "azj",
                "uzb": "uzn", "nep": "npi", "ori": "ory", "orm": "gaz", "kur": "kmr", "mon": "khk", "yid": "ydd", "que": "quy", "grn": "gug",
                "sqi": "als", "kon": "kng", "aym": "ayr", "kau": "knc", "ful": "fuv", "zza": "diq", "lah": "pnb", "hbs": "hrv", "kok": "gom"}
TIER_NAMES = {1: "full course", 2: "basics course", 3: "word course", 4: "information only"}


def registry():
    return json.loads((ROOT / "data" / "taxonomy" / "languages_iso639_3.json").read_text(encoding="utf-8"))


def to639_3(code: str, two_to_three: dict, valid: set) -> str | None:
    c = (code or "").split("-")[0].split("_")[0].lower()
    c = two_to_three.get(c, c)
    c = MACRO_TO_APP.get(c, c)
    return c if c in valid else None


def direction_of(words, default="ltr") -> str:
    rtl = sum(unicodedata.bidirectional(ch) in ("R", "AL") for w in words for ch in w)
    ltr = sum(unicodedata.bidirectional(ch) == "L" for w in words for ch in w)
    return "rtl" if rtl > ltr else default


def main():
    reg = registry()
    valid = {r["code"] for r in reg}
    two = {r["alpha_2"]: r["code"] for r in reg if r.get("alpha_2")}
    wikt = json.loads(WIKT.read_text(encoding="utf-8")) if WIKT.exists() else {}
    # Wiktionary words for every language code present
    by_lang: dict[str, dict] = {}
    concept_list = [(u, w, pos, hint, pic) for u, _, _, ws in UNITS for w, pos, hint, pic in ws]
    codes_seen = {t["code"] for entries in wikt.values() for e in entries for t in e["translations"] if t.get("code")}
    for wcode in codes_seen:
        iso = to639_3(wcode, two, valid)
        if not iso or iso in LANG:
            continue
        got = by_lang.setdefault(iso, {"items": {}, "numbers": {}, "wcodes": set()})
        got["wcodes"].add(wcode)
    for iso, got in by_lang.items():
        codes = sorted(got["wcodes"])
        for u, w, pos, hint, pic in concept_list:
            t = pick_translation(wikt.get(w) or [], pos, hint, codes)
            if t and f"{u}:{w}" not in got["items"]:
                got["items"][f"{u}:{w}"] = {"id": f"{u}:{w}", "unit": u, "word": t["word"], "roman": t.get("roman"), "picture": pic,
                                            "source": "Wiktionary", "check": "one human source"}
        for n in NUMBERS:
            t = pick_translation(wikt.get(NUMBER_WORDS[n]) or [], "num", "number", codes)
            if t:
                got["numbers"][n] = {"n": n, "word": t["word"], "roman": t.get("roman"), "check": "one human source"}
    # CLDR languages
    from babel import localedata
    cldr = {}
    for loc in localedata.locale_identifiers():
        base = loc.split("_")[0]
        iso = to639_3(base, two, valid)
        if iso and iso not in LANG and iso not in cldr and "_" not in loc:
            cldr[iso] = loc
    index, counts = [], {1: 0, 2: 0, 3: 0, 4: 0}
    units = [{"id": u, "title": t, "icon": i} for u, t, i, _ in UNITS]
    for r in reg:
        iso = r["code"]
        if iso in LANG:
            tier = 1
            f = OUT / module_file(iso)
            n_words = len(json.loads(f.read_text(encoding="utf-8"))["items"]) if f.exists() else 0
            index.append({"code": iso, "name": r["name"], "tier": tier, "words": n_words, "status": r["type"], "dir": r["direction"]})
            counts[tier] += 1
            continue
        w = by_lang.get(iso, {"items": {}, "numbers": {}})
        items, numbers = list(w["items"].values()), list(w["numbers"].values())
        letters, days, months, native = [], [], [], ""
        if iso in cldr:
            try:
                cal = cldr_calendar(cldr[iso])
                days, months, native = cal["days"], cal["months"], cal["language_name_native"]
            except Exception:
                pass
            try:
                letters = cldr_letters(cldr[iso].replace("_", "-"), iso)
            except Exception:
                letters = []
        tier = tier_of({"letters": letters, "days": days, "items": items})
        d = direction_of([x["word"] for x in items] + days, r["direction"])
        if tier < 4 or items:
            write_json(OUT / module_file(iso), {"format": "vidya-langcourse/1", "language": iso, "language_name_native": native, "tier": tier,
                                            "units": units, "letters": letters, "numbers": numbers, "days": days, "months": months,
                                            "items": items, "sentences": [], "direction": d,
                                            "sources": {"letters": "CLDR (Unicode Consortium)", "days_months": "CLDR via Babel",
                                                        "words": "English Wiktionary translation tables (CC BY-SA), via kaikki.org"},
                                            "licence": "CC BY-SA 4.0 (contains Wiktionary data)",
                                            "status": "automatically built from checked data; not yet reviewed by a native speaker"}, pretty=False)
        index.append({"code": iso, "name": r["name"], "tier": tier, "words": len(items), "status": r["type"], "dir": d})
        counts[tier] += 1
    write_json(OUT / "modules.json", index, pretty=False)
    summary = {"modules": len(index), "by_tier": {TIER_NAMES[k]: v for k, v in counts.items()},
               "languages_with_any_words": sum(1 for x in index if x["words"]), "cldr_languages": len(cldr)}
    write_json(ROOT / "runs" / "langcourse" / "all_languages.json", summary)
    print(summary, flush=True)
    return summary


if __name__ == "__main__":
    main()
