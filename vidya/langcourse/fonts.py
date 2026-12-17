# Vidya Open: fonts for every script used in the language courses (open Noto fonts, loaded only when needed)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Scans every course file, finds which writing systems appear, and fetches the matching Noto Sans font (SIL Open Font
Licence) for scripts that many phones do not include. app/fonts/fonts.css declares each font with a unicode-range, so a
browser downloads a font only when a letter of that script is on screen; the offline worker then keeps it.
Very large scripts (Chinese, Japanese, Korean) are left to the device, because nearly every device has them.
If a font cannot be fetched, the app's glyph check shows the romanised form instead of empty boxes."""
from __future__ import annotations

import json
import re
import unicodedata
import urllib.request
from collections import defaultdict

from ..provenance import ROOT, sha256_file

APP = ROOT / "app"
FONTS = APP / "fonts"
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
URL = "https://cdn.jsdelivr.net/gh/notofonts/notofonts.github.io/fonts/{fam}/hinted/ttf/{fam}-Regular.ttf"
SKIP = {"LATIN", "CJK", "HIRAGANA", "KATAKANA", "HANGUL", "DIGIT", "COMBINING", "MODIFIER", "ZERO", "NO-BREAK", "SPACE", "APOSTROPHE",
        "FULLWIDTH", "HALFWIDTH", "IDEOGRAPHIC", "SUPERSCRIPT", "SUBSCRIPT", "VULGAR", "LEFT", "RIGHT", "HYPHEN", "BOPOMOFO", "YI"}
FAMILY = {"NKO": "NotoSansNKo", "OL": "NotoSansOlChiki", "NEW": "NotoSansNewTaiLue", "TAI": "NotoSansTaiTham", "CANADIAN": "NotoSansCanadianAboriginal",
          "OLD": None, "GREEK": None, "CYRILLIC": None, "ARABIC": "NotoNaskhArabic", "HEBREW": "NotoSansHebrew", "DEVANAGARI": "NotoSansDevanagari",
          "BENGALI": "NotoSansBengali", "GURMUKHI": "NotoSansGurmukhi", "GUJARATI": "NotoSansGujarati", "ORIYA": "NotoSansOriya",
          "TAMIL": "NotoSansTamil", "TELUGU": "NotoSansTelugu", "KANNADA": "NotoSansKannada", "MALAYALAM": "NotoSansMalayalam",
          "SINHALA": "NotoSansSinhala", "THAI": "NotoSansThai", "LAO": "NotoSansLao", "TIBETAN": "NotoSerifTibetan", "MYANMAR": "NotoSansMyanmar",
          "GEORGIAN": "NotoSansGeorgian", "ARMENIAN": "NotoSansArmenian", "ETHIOPIC": "NotoSansEthiopic", "KHMER": "NotoSansKhmer",
          "MONGOLIAN": "NotoSansMongolian", "THAANA": "NotoSansThaana", "SYRIAC": "NotoSansSyriac", "TIFINAGH": "NotoSansTifinagh",
          "CHEROKEE": "NotoSansCherokee", "VAI": "NotoSansVai", "ADLAM": "NotoSansAdlam", "JAVANESE": "NotoSansJavanese", "BALINESE": "NotoSansBalinese",
          "SUNDANESE": "NotoSansSundanese", "BUGINESE": "NotoSansBuginese", "CHAM": "NotoSansCham", "LIMBU": "NotoSansLimbu", "LEPCHA": "NotoSansLepcha",
          "MEETEI": "NotoSansMeeteiMayek", "SAURASHTRA": "NotoSansSaurashtra", "BAMUM": "NotoSansBamum", "OSAGE": "NotoSansOsage",
          "TAGALOG": "NotoSansTagalog", "SYLOTI": "NotoSansSylotiNagri", "CHAKMA": "NotoSansChakma", "OSMANYA": "NotoSansOsmanya", "GOTHIC": None,
          "RUNIC": "NotoSansRunic", "OGHAM": "NotoSansOgham", "COPTIC": "NotoSansCoptic", "SAMARITAN": "NotoSansSamaritan", "MANDAIC": "NotoSansMandaic",
          "YI": None, "LISU": "NotoSansLisu", "MIAO": "NotoSansMiao", "WANCHO": "NotoSansWancho", "HANIFI": "NotoSansHanifiRohingya",
          "MEDEFAIDRIN": "NotoSansMedefaidrin", "GUNJALA": "NotoSansGunjalaGondi", "MASARAM": "NotoSansMasaramGondi", "NYIAKENG": "NotoSansNyiakengPuachueHmong"}


def script_of(ch: str) -> str | None:
    if not ch.isalpha():
        return None
    w = unicodedata.name(ch, "").split(" ")
    return w[0] if w and w[0] not in SKIP else None


def scan() -> dict:
    """script -> {"cps": set of code points, "languages": set}"""
    found = defaultdict(lambda: {"cps": set(), "languages": set()})
    for f in sorted((APP / "data" / "langcourse").glob("*.json")):
        if f.stem in ("modules", "index"):                         # the two index files (every course file has a 3-letter name)
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        if not isinstance(d, dict):
            continue
        texts = [x.get("word", "") for x in d.get("items", [])] + d.get("letters", []) + d.get("days", []) + d.get("months", []) + \
                [x.get("word", "") for x in d.get("numbers", [])] + [x.get("text", "") for x in d.get("sentences", [])]
        for t in texts:
            for ch in t or "":
                sc = script_of(ch)
                if sc:
                    found[sc]["cps"].add(ord(ch))
                    found[sc]["languages"].add(f.stem)
    return found


def ranges(cps: set) -> str:
    """Unicode block-sized ranges that cover the code points seen (rounded to blocks of 128)."""
    blocks = sorted({cp // 128 for cp in cps})
    out, start, prev = [], None, None
    for b in blocks:
        if start is None:
            start = prev = b
        elif b == prev + 1:
            prev = b
        else:
            out.append((start, prev)); start = prev = b
    if start is not None:
        out.append((start, prev))
    return ", ".join(f"U+{a * 128:04X}-{(b + 1) * 128 - 1:04X}" for a, b in out)


def main():
    FONTS.mkdir(parents=True, exist_ok=True)
    found = scan()
    css, report = ["/* Vidya Open: script fonts (Noto Sans and Noto Naskh/Serif, SIL Open Font Licence 1.1). Loaded only when needed. */"], {}
    for sc, info in sorted(found.items(), key=lambda kv: -len(kv[1]["languages"])):
        fam = FAMILY.get(sc, "NotoSans" + sc.title().replace("-", ""))
        if not fam:
            report[sc] = {"languages": len(info["languages"]), "font": "device font (no separate Noto font needed or available)"}
            continue
        f = FONTS / f"{fam}-Regular.ttf"
        if not f.exists():
            try:
                data = urllib.request.urlopen(urllib.request.Request(URL.format(fam=fam), headers={"User-Agent": UA}), timeout=40).read()
                if len(data) < 2000 or data[:4] not in (b"\x00\x01\x00\x00", b"OTTO", b"true"):
                    raise ValueError("not a font file")
                f.write_bytes(data)
            except Exception as ex:
                report[sc] = {"languages": len(info["languages"]), "font": None, "error": str(ex)[:80]}
                continue
        css.append(f'@font-face {{ font-family: "Vidya Scripts"; src: url("{f.name}") format("truetype"); font-display: swap; unicode-range: {ranges(info["cps"])}; }}')
        report[sc] = {"languages": len(info["languages"]), "font": f.name, "bytes": f.stat().st_size, "sha256": sha256_file(f)}
    (FONTS / "fonts.css").write_text("\n".join(css) + "\n", encoding="utf-8")
    (FONTS / "LICENCE-FONTS.txt").write_text("The Noto fonts in this folder are licensed under the SIL Open Font License, Version 1.1 "
                                            "(https://openfontlicense.org). Copyright the Noto Project Authors (https://github.com/notofonts).\n", encoding="utf-8")
    out = {"scripts": len(found), "fonts_bundled": sum(1 for v in report.values() if isinstance(v.get("font"), str) and v["font"].endswith(".ttf")),
           "total_bytes": sum(v.get("bytes", 0) for v in report.values()), "by_script": report}
    (ROOT / "runs" / "langcourse").mkdir(parents=True, exist_ok=True)
    (ROOT / "runs" / "langcourse" / "fonts.json").write_text(json.dumps(out, indent=1))
    print({k: out[k] for k in ("scripts", "fonts_bundled", "total_bytes")}, flush=True)
    return out


if __name__ == "__main__":
    main()
