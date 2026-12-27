# Vidya Open: translate the 18 starter courses (161 lessons) into one more language, exactly as for the 16 app languages.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""python3 scripts/languages/translate_starter.py <NLLB code>      e.g. swe_Latn

`python3 -m vidya.translate <code>` translates every English pack whose name ends in -en. Since 18 December that also
includes the 11 added packs (plus00-plus10), which no learner can open yet and which the 16 app languages do not have.
This script gives the translator only the 18 starter packs, so a new language gets the same lessons as the 16.
vidya/translate.py itself is not changed."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from vidya import translate as T  # noqa: E402

STARTER = ["arts", "business", "care", "civics", "computing", "engineering", "farming", "geography", "health", "history",
           "humanities", "life", "maths", "money", "science", "services", "society", "teaching"]

if __name__ == "__main__":
    code = sys.argv[1]
    files = [T.ROOT / "packs" / f"{n}-en.json" for n in STARTER]
    print(f"== {T.LANGS[code][1]} ({code}), {len(files)} starter packs", flush=True)
    r = T.run_language(code, files)
    print(f"   done in {r['seconds']} s: lessons offered {r['total']['lessons_offered']}/{r['total']['lessons']}; "
          f"sentences passing {r['sentence_checks']['pass']}/{r['sentence_checks']['unique_sentences']}", flush=True)
