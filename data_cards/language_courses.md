# Data card: "Learn a language" course modules (`app/data/langcourse/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

There is one small file for every language in the world's standard list (7,923 languages). 22 languages have a full course for
beginners. For the other languages, how much a file can teach depends only on how much checked, openly licensed data exists. Where there is
not enough, the file says so honestly instead of guessing. AI wrote the full courses. Dictionaries, programs and separate AI readers checked
them. No native speaker has checked them yet, and every course says so.

| | |
|---|---|
| What it is | `modules.json` (index of every module, with its tier and word count), `index.json` (full courses), one `<iso639-3>.json` per language, and `bank_<iso639-3>.json` (the explanations of all lessons in one language) |
| Tier 1, full course | 22 languages. Words and texts (the same in every language): 479 everyday words in 27 topics (445 with a picture), 33 numbers, 227 sentences, 16 conversations, 11 reading texts. Lessons (writing, sounds, grammar, reading) for 18 of them |
| Tier 2, basics | Letters (Unicode CLDR exemplar characters), numbers and days/months (CLDR via Babel) |
| Tier 3, words | Everyday words from English Wiktionary translation tables (kaikki.org extraction) |
| Tier 4, information | Name, code and status only; the app shows "Course not yet available" |
| Source files of the full courses | `data/langcourse/core/` (words, sentences, texts), `data/langcourse/lessons/` (lessons; `GUIDE.md` explains the format), `data/langcourse/bank/` (explanations), `data/langcourse/review/` (what every reader said and what was decided) |
| Who wrote the full courses | AI (Claude) wrote the English master, the texts in every language and the lessons. The texts are not NLLB output |
| Checks of the full courses | Two editors and a chief editor for the shared texts and the lessons, one editor and a chief editor for the explanations; dictionaries and word lists for every word; back-translation with NLLB-200 for every sentence of three or more words; a solver who answered the questions of the first version without seeing the solutions; blind audits with planted mistakes. English is the master: it had readers and audits of its lessons, but not the dictionary and back-translation checks. Results: `runs/langcourse/check/`, `runs/langcourse/audit/` |
| Checks of the other modules | Script filter (a word must be in the language's main script); variety filter (drops Hokkien, Dungan and others when not asked for) |
| Sources and licences | Unicode CLDR (Unicode licence); Wiktionary (CC BY-SA 4.0, attribution in each file); num2words (LGPL, used at build time only); ISO 639-3 names (SIL). For checking only, not copied into the app: World Loanword Database 4.0 (CC BY 4.0), NorthEuraLex 0.9 (CC BY-SA 4.0), Intercontinental Dictionary Series 4.4 (CC BY 4.0), Grambank 1.0.3 (CC BY 4.0), NLLB-200 distilled (CC BY-NC 4.0) |
| Licence of the full courses | CC BY-SA 4.0 |
| Reproduce | `python -m vidya.langcourse.wiktionary_extract && python -m vidya.langcourse.build && python -m vidya.langcourse.all_languages && python -m vidya.langcourse.course && python -m vidya.langcourse.fonts` |
| Known limits | No native speaker has checked the texts. The first things to look at are listed per language in `review/native/courses/`. The lessons of the languages other than English are explained mostly in English so far, and 4 full courses have no lessons yet. For Dari the dictionaries mostly describe the Persian of Iran, for Pashto partly Northern Pashto. The level is A1 to A2: a first step, not a complete language course. A language has one written standard here (for example Portuguese of Brazil); regional words are given only as "also". Reading help (romanisation) is written for learners and can differ from the local standard. Speech uses the phone's own voices, which many languages do not have. Wiktionary coverage of the word courses is uneven |
