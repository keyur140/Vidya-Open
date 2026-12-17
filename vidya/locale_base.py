# Vidya Open: the number "base" of every language (decision D31)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""For every language the Unicode CLDR standard has number data for, this writes how numbers are written there: the
language's own digits (૧૨૩, १२३, ١٢٣ ...), the decimal mark (3.5 or 3,5), and how big numbers are grouped (1,000,000 or
10,00,000). Nothing is typed in by hand and nothing is guessed: a language that CLDR has no data for keeps international
digits, and the app says so. Only true positional decimal digits are used (Unicode category Nd), so systems that cannot be
used for school arithmetic in the same way (Ethiopic numerals, Chinese number characters, Roman numerals) are left out.

Source: Unicode CLDR (packages cldr-numbers-full and cldr-core from the npm registry), licence Unicode-3.0."""
from __future__ import annotations

import json
import subprocess
import tarfile
import unicodedata

from .provenance import ROOT, sha256_file

CLDR_VERSION = "48.2.0"
CACHE = ROOT / "data" / "_cache" / "cldr_npm"
SPECIAL = {"prs": "fa-AF", "pes": "fa", "cmn": "zh", "arb": "ar", "swh": "sw", "pbt": "ps"}      # app code -> CLDR locale where the simple rule is not enough


def _fetch(pkg: str):
    d = CACHE / pkg
    if not (d / "package").exists():
        d.mkdir(parents=True, exist_ok=True)
        subprocess.run(["npm", "pack", f"{pkg}@{CLDR_VERSION}", "--silent"], cwd=d, check=True, capture_output=True)
        with tarfile.open(next(d.glob("*.tgz"))) as t:
            t.extractall(d, filter="data")
    return d / "package"


def build() -> dict:
    nums, core = _fetch("cldr-numbers-full"), _fetch("cldr-core")
    systems = json.loads((core / "supplemental" / "numberingSystems.json").read_text(encoding="utf-8"))["supplemental"]["numberingSystems"]
    digits = {k: v["_digits"] for k, v in systems.items() if v.get("_type") == "numeric" and len(v["_digits"]) == 10
              and all(unicodedata.category(c) == "Nd" for c in v["_digits"])}
    tax = json.loads((ROOT / "data/taxonomy/languages_iso639_3.json").read_text(encoding="utf-8"))
    two = {x["alpha_2"]: x["code"] for x in tax if x["alpha_2"]}
    valid = {x["code"] for x in tax}
    from .langcourse.all_languages import MACRO_TO_APP
    want = {}                                                          # app code -> CLDR locale folder
    for f in sorted(p.name for p in (nums / "main").iterdir()):
        if "-" in f:
            continue                                                   # plain language locales only (the language's main form)
        code = two.get(f, f if len(f) == 3 else None)
        code = MACRO_TO_APP.get(code, code)
        if code in valid:
            want.setdefault(code, f)
            if code in MACRO_TO_APP.values():                          # also keep the macro code itself if the app lists it
                pass
    want.update({k: v for k, v in SPECIAL.items() if (nums / "main" / v).exists()})
    langs, used = {}, set()
    for code, loc in sorted(want.items()):
        n = json.loads((nums / "main" / loc / "numbers.json").read_text(encoding="utf-8"))["main"][loc]["numbers"]
        default = n["defaultNumberingSystem"]
        native = (n.get("otherNumberingSystems") or {}).get("native", default)
        own = native if native in digits and native != "latn" else (default if default in digits and default != "latn" else None)
        sysname = own or "latn"
        sym = n.get(f"symbols-numberSystem-{sysname}") or n.get(f"symbols-numberSystem-{default}") or n["symbols-numberSystem-latn"]
        pat = (n.get(f"decimalFormats-numberSystem-{sysname}") or n.get(f"decimalFormats-numberSystem-{default}") or n["decimalFormats-numberSystem-latn"])["standard"].split(";")[0]
        whole = pat.split(".")[0].split(",")
        entry = {"t": loc, "dec": sym["decimal"], "grp": sym["group"], "g1": len(whole[-1]) if len(whole) > 1 else 3,
                 "g2": len(whole[-2]) if len(whole) > 2 else (len(whole[-1]) if len(whole) > 1 else 3), "min": int(n.get("minimumGroupingDigits", 1))}
        if own:
            entry["nu"] = own; entry["everyday"] = default; used.add(own)      # "everyday" = what CLDR says is the usual choice today
        langs[code] = entry
    # ---- every other language (D31, "all languages"): CLDR knows the main SCRIPT of about 7,200 languages. If languages that
    # do have number data use their own digits with that script (Devanagari -> देवनागरी digits, learned from Hindi, Marathi,
    # Nepali ...), the same digits are OFFERED to the other languages written in that script. Offered, not imposed: the default
    # for them stays 0-9 because no standard says which they use. Languages in Latin, Cyrillic, Greek etc. already use 0-9.
    likely = json.loads((core / "supplemental" / "likelySubtags.json").read_text(encoding="utf-8"))["supplemental"]["likelySubtags"]
    script_of = {}
    for k, v in likely.items():
        if "-" in k or k == "und":
            continue
        code = two.get(k, k if len(k) == 3 else None)
        code = MACRO_TO_APP.get(code, code)
        if code in valid:
            script_of.setdefault(code, v.split("-")[1])
    seen_with = {}                                                     # script -> digit systems that CLDR languages of that script use
    for code, e in langs.items():
        # safety: the digits must belong to that script (CLDR names digit systems after their script: deva, gujr, arab, arabext,
        # tamldec ...). Without this, Javanese digits (used by a language now mostly written in Latin letters) would be offered
        # to every Latin-script language.
        if "nu" in e and code in script_of and e["nu"].startswith(script_of[code].lower()):
            seen_with.setdefault(script_of[code], {}); seen_with[script_of[code]][e["nu"]] = seen_with[script_of[code]].get(e["nu"], 0) + 1
    offered = 0
    for code, sc in sorted(script_of.items()):
        if code in langs or sc not in seen_with:
            continue
        opts = [k for k, _ in sorted(seen_with[sc].items(), key=lambda kv: (-kv[1], kv[0]))]
        langs[code] = {"opt": opts}; used.update(opts); offered += 1
    script_known = len(script_of)
    out = {"about": "How each language writes numbers (decision D31). Built by vidya/locale_base.py from Unicode CLDR; nothing typed by hand.",
           "source": f"Unicode CLDR {CLDR_VERSION} (cldr-numbers-full, cldr-core), licence Unicode-3.0",
           "digits": {k: digits[k] for k in sorted(used)}, "languages": langs}
    dest = ROOT / "app" / "data" / "locales.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    full = {k: v for k, v in langs.items() if "t" in v}
    rep = {"cldr_version": CLDR_VERSION, "languages_in_iso_list": len(tax), "languages_with_number_data": len(full),
           "languages_with_their_own_digits": sum(1 for v in full.values() if "nu" in v), "digit_systems_used": sorted(used),
           "languages_with_decimal_comma": sum(1 for v in full.values() if v["dec"] == ","),
           "languages_with_indian_grouping": sum(1 for v in full.values() if v["g2"] == 2),
           "languages_with_known_main_script": script_known, "more_languages_offered_their_scripts_digits": offered,
           "scripts_with_own_digits": {k: list(v) for k, v in sorted(seen_with.items())},
           "languages_whose_script_uses_0_to_9": script_known - offered - sum(1 for k in full if k in script_of and "nu" in full[k]),
           "languages_with_no_known_script_keep_0_to_9": len(tax) - script_known,
           "own_digits_but_everyday_use_is_international": sorted(k for k, v in full.items() if v.get("everyday") == "latn"),
           "bytes": dest.stat().st_size, "sha256": sha256_file(dest)}
    (ROOT / "runs" / "locale").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "locale" / "locale_base.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
    return rep


if __name__ == "__main__":
    r = build(); print({k: v for k, v in r.items() if k != "own_digits_but_everyday_use_is_international"}); print(len(r["own_digits_but_everyday_use_is_international"]), r["own_digits_but_everyday_use_is_international"][:40])
