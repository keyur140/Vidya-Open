# Orthography check (read-only): vowel signs, marks, script mixing, homoglyphs, normalization. Usage: ortho.py iso [iso...]
import json, sys, unicodedata as U, re
from collections import Counter, defaultdict
ROOT = "/home/user/work/vidya-open/"
INDIC = {"guj": (0x0A80, 0x0AFF), "hin": (0x0900, 0x097F), "ben": (0x0980, 0x09FF)}
SCRIPT = {"guj": "GUJARATI", "hin": "DEVANAGARI", "ben": "BENGALI", "amh": "ETHIOPIC", "rus": "CYRILLIC",
          "arb": "ARABIC", "urd": "ARABIC", "pbt": "ARABIC", "prs": "ARABIC", "cmn": "CJK"}
LATIN = {"fra", "spa", "por", "ind", "swh", "hau"}
def sc(ch):
    n = U.name(ch, "")
    for s in ("GUJARATI","DEVANAGARI","BENGALI","ETHIOPIC","CYRILLIC","ARABIC","LATIN","GREEK","CJK","HIRAGANA","KATAKANA","HANGUL","TAMIL","TELUGU","GURMUKHI","ORIYA","KANNADA","MALAYALAM","HEBREW","ARMENIAN","GEORGIAN","THAI"):
        if n.startswith(s): return s
    return None
def check(iso, t):
    errs = []
    if U.normalize("NFC", t) != t: errs.append("not-NFC")
    if re.search("[​‌‍⁠﻿­]", t) and iso not in ("urd","pbt","prs","arb","hin","ben","guj"): errs.append("zero-width")
    if re.search("[​⁠﻿­]", t): errs.append("zero-width")
    if "�" in t: errs.append("replacement-char")
    for w in re.findall(r"\w+", t):
        ss = {sc(c) for c in w if c.isalpha() or U.category(c).startswith("M")} - {None}
        if len(ss) > 1: errs.append("mixed-script-word:" + w)
    want = SCRIPT.get(iso)
    if iso in INDIC:
        lo, hi = INDIC[iso]
        for i, c in enumerate(t):
            cat = U.category(c); nm = U.name(c, "")
            if not (lo <= ord(c) <= hi): continue
            prev = t[i-1] if i else ""
            pn = U.name(prev, "") if prev else ""
            if cat in ("Mn", "Mc"):
                okbase = prev and (lo <= ord(prev) <= hi) and (U.category(prev) in ("Lo", "Mn", "Mc"))
                if not okbase: errs.append(f"mark-without-base:{nm}@{i}")
                elif "VOWEL SIGN" in nm and "VOWEL SIGN" in pn: errs.append(f"two-vowel-signs:{t[max(0,i-3):i+2]}")
                elif "VOWEL SIGN" in nm and ("SIGN ANUSVARA" in pn or "SIGN CANDRABINDU" in pn or "SIGN VISARGA" in pn): errs.append(f"anusvara-before-vowel:{t[max(0,i-3):i+2]}")
                elif "SIGN NUKTA" in nm and ("VOWEL SIGN" in pn or "SIGN VIRAMA" in pn): errs.append(f"nukta-after-sign:{t[max(0,i-3):i+2]}")
                elif "VOWEL SIGN" in nm and prev and "LETTER" in pn and U.category(prev) == "Lo" and any(k in pn for k in (" LETTER A"," LETTER AA"," LETTER I"," LETTER II"," LETTER U"," LETTER UU"," LETTER E"," LETTER AI"," LETTER O"," LETTER AU"," LETTER VOCALIC")) and pn.split("LETTER ")[1] in ("A","AA","I","II","U","UU","E","AI","O","AU","VOCALIC R","VOCALIC L"):
                    errs.append(f"vowel-sign-on-vowel-letter:{t[max(0,i-3):i+2]}")
                elif c == prev: errs.append(f"doubled-mark:{t[max(0,i-3):i+2]}")
                if "SIGN VIRAMA" in nm and (i+1 == len(t) or not (lo <= ord(t[i+1]) <= hi)) and iso != "hin":
                    errs.append(f"word-final-virama:{t[max(0,i-4):i+1]}")
    if iso in ("arb","urd","pbt","prs"):
        for i, c in enumerate(t):
            if U.category(c) == "Mn" and 0x064B <= ord(c) <= 0x0652:
                prev = t[i-1] if i else ""
                if not prev or sc(prev) != "ARABIC" or U.category(prev) == "Mn" and prev == c: errs.append(f"harakat-bad:{t[max(0,i-3):i+2]}")
        if (iso in ("urd","prs") and re.search("[\u064a\u0643]", t)) or (iso == "pbt" and "\u0643" in t): errs.append("arabic-yeh/kaf-in-" + iso)
        if iso == "arb" and re.search("[یک]", t): errs.append("persian-yeh/keheh-in-arabic")
    if iso == "rus":
        for w in re.findall(r"\w+", t):
            if re.search("[а-яё]", w, re.I) and re.search("[a-z]", w, re.I): errs.append("latin-in-cyrillic-word:" + w)
        if re.search(r"\d[ху]\b|(?<![А-Яа-яёЁ])[ху](?=\s*[=+−×÷²³<>≠≤≥])|[=+−×÷]\s*[ху](?![А-Яа-яёЁ])", t): errs.append("cyrillic-variable-in-formula")
    if iso == "amh":
        if re.search("[፩-፼]", t): errs.append("ethiopic-numeral")
    return errs
def texts(iso):
    out = {}
    led = json.load(open(ROOT + f"runs/translate/ledger/{iso}.json"))["ledger"]
    for en, v in led.items():
        if v.get("text"): out[("ledger", en)] = v["text"]
    try:
        st = json.load(open(ROOT + f"vidya/mt_review/{iso}.json"))["items"]
        for en, v in st.items(): out[("review", en)] = v["tr"]
    except FileNotFoundError: pass
    return out
if __name__ == "__main__":
    for iso in sys.argv[1:]:
        T = texts(iso); bad = defaultdict(list); kinds = Counter()
        for k, t in T.items():
            for e in check(iso, t):
                kinds[e.split(":")[0]] += 1; bad[e.split(":")[0]].append((k[0], k[1], t, e))
        json.dump({k: v for k, v in bad.items()}, open(f"/home/user/work/review/ortho/{iso}.json", "w"), ensure_ascii=False, indent=1)
        print(iso, len(T), "texts", dict(kinds) or "clean")
