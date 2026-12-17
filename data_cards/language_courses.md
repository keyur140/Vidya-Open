# Data card: "Learn a language" course modules (`app/data/langcourse/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

There is one small file for every language in the world's standard list (7,923 languages). How much each file can teach
depends only on how much checked, openly licensed data exists for that language. Where there is not enough, the file says so
honestly instead of guessing.

| | |
|---|---|
| What it is | `modules.json` (index of every module, with its tier and word count), `index.json` (full courses) and one `<iso639-3>.json` per language |
| Tier 1, full course | 16 app languages + English: letters, numbers, days/months, ~120 everyday words with pictures, 12 simple sentences |
| Tier 2, basics | Letters (Unicode CLDR exemplar characters), numbers and days/months (CLDR via Babel) |
| Tier 3, words | Everyday words from English Wiktionary translation tables (kaikki.org extraction) |
| Tier 4, information | Name, code and status only; the app shows "Course not yet available" |
| Sources and licences | Wiktionary (CC BY-SA 4.0, attribution in each file); Unicode CLDR (Unicode licence); num2words (LGPL, used at build time only); NLLB-200 distilled (CC BY-NC 4.0) for sentences and cross-checks; ISO 639-3 names (SIL) |
| Checks | Script filter (word must be in the language's main script); variety filter (drops Hokkien, Dungan, etc. when not asked for); NLLB cross-check for tier 1; round-trip check for sentences |
| Reproduce | `python -m vidya.langcourse.wiktionary_extract && python -m vidya.langcourse.build && python -m vidya.langcourse.all_languages && python -m vidya.langcourse.fonts` |
| Known limits | Not checked by native speakers. Wiktionary coverage is uneven (big languages have many words, most have few or none). Romanisation is automatic and may differ from the local standard. Speech uses the phone's own voices, which many languages do not have |
