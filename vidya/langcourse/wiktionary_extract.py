# Vidya Open: human-written translations of the course words, from English Wiktionary (via the kaikki.org extraction)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Streams the English Wiktionary extraction once and keeps, for each course word, the translation tables written by
Wiktionary editors (word, romanisation, the sense it belongs to). Output: data/langcourse/wiktionary_translations.json.
Licence of the extracted data: CC BY-SA (Wiktionary); the app shows the source on every word card."""
from __future__ import annotations

import json
import subprocess

from ..provenance import ROOT
from .concepts import NUMBERS, UNITS

KAIKKI = "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl"
OUT = ROOT / "data" / "langcourse" / "wiktionary_translations.json"
NUMBER_WORDS = {0: "zero", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
                12: "twelve", 15: "fifteen", 20: "twenty", 21: "twenty-one", 30: "thirty", 50: "fifty", 100: "hundred"}


def wanted() -> dict:
    w = {}
    for _, _, _, items in UNITS:
        for word, pos, hint, _ in items:
            w.setdefault(word, []).append((pos, hint))
    for n in NUMBERS:
        w.setdefault(NUMBER_WORDS[n], []).append(("num", "number"))
    return w


def main():
    from ..verify3 import UA
    want = wanted()
    out = {k: [] for k in want}
    proc = subprocess.Popen(["curl", "-sSL", "--retry", "5", "-A", UA, KAIKKI], stdout=subprocess.PIPE)
    n = 0
    for line in proc.stdout:
        n += 1
        if b'"translations"' not in line:
            continue
        try:
            e = json.loads(line)
        except Exception:
            continue
        w = e.get("word")
        if w not in want or e.get("lang_code") != "en":
            continue
        trs = list(e.get("translations") or [])
        for s in e.get("senses") or []:
            trs += s.get("translations") or []
        if not trs:
            continue
        glosses = [g for s in e.get("senses") or [] for g in s.get("glosses", [])][:3]
        out[w].append({"pos": e.get("pos"), "glosses": glosses,
                       "translations": [{k: t.get(k) for k in ("code", "lang", "word", "roman", "sense", "tags")} for t in trs if t.get("word")]})
    proc.wait()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False))
    print("lines", n, "words with translations", sum(bool(v) for v in out.values()), "of", len(out), flush=True)


if __name__ == "__main__":
    main()
