# Languages

## In easy words
The app has the same 161 starter lessons in 16 languages besides English. For every language, a computer made the first translation, an AI reviewer checked and rewrote every sentence, and other AI graders checked samples without knowing which texts had been changed. A real speaker of each language still has to check the word choices. The lists of words to check first are ready.

![Lessons and interface texts translated per language](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/reports/figures/languages.png)

## Where each language stands (copied from BENCHMARKS.md on 17 December 2026)

| Language | Lessons shown | Lesson sentences passing all checks | Interface texts translated | Blind audits run | Failed | Words for a native speaker to check first |
|---|---|---|---|---|---|---|
| Gujarati (`guj`) | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 21 | 8 | 14 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/guj.json)) |
| Amharic (`amh`) | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 15 | 11 | 16 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/amh.json)) |
| Arabic (`arb`) | 161 of 161 | 6,379 of 6,379 | 1,578 of 1,580 (2 identical to English) | 6 | 3 | 26 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/arb.json)) |
| Bengali (`ben`) | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 17 | 10 | 26 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/ben.json)) |
| Chinese (Mandarin) (`cmn`) | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 10 | 6 | 18 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/cmn.json)) |
| French (`fra`) | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 7 | 3 | 23 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/fra.json)) |
| Hausa (`hau`) | 161 of 161 | 6,379 of 6,379 | 1,576 of 1,580 (4 identical to English) | 5 | 2 | 40 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/hau.json)) |
| Hindi (`hin`) | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 7 | 3 | 18 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/hin.json)) |
| Indonesian (`ind`) | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 4 | 0 | 27 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/ind.json)) |
| Pashto (`pbt`) | 161 of 161 | 6,379 of 6,379 | 1,576 of 1,580 (4 identical to English) | 8 | 4 | 25 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/pbt.json)) |
| Portuguese (Brazil) (`por`) | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 6 | 3 | 25 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/por.json)) |
| Dari (`prs`) | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 6 | 1 | 28 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/prs.json)) |
| Russian (`rus`) | 161 of 161 | 6,379 of 6,379 | 1,575 of 1,580 (5 identical to English) | 10 | 4 | 12 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/rus.json)) |
| Spanish (`spa`) | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 4 | 0 | 24 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/spa.json)) |
| Swahili (`swh`) | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 5 | 1 | 32 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/swh.json)) |
| Urdu (`urd`) | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 5 | 1 | 22 ([list](https://github.com/keyur140/Vidya-Open/blob/main/review/native/urd.json)) |

Total: 136 blind audits, 60 failed. A failed audit stays on record; every finding was fixed or kept with a written reason, and a new audit with a fresh random sample was run until one found 0 serious errors. The full list with every seed is in [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md).

![Blind audits per language: passed and failed](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f11_audits_by_language.png)

## What is and is not translated
- Translated: the 161 lessons of the 19 starter subjects written for Vidya Open, their quizzes, and the whole interface.
- Not translated yet: the 10,119 England-curriculum lessons from Oak National Academy (shown in English) and the 18,328 lessons added after the registration (613 on 18 December and 17,715 on 25 December 2026; almost all of them still wait for the fact check).
- "Lessons shown" in the table means that the translation is ready. A lesson opens for a learner only when its facts are confirmed too: today that is 66 of the 161 in every language (the 65 maths lessons and 1 geography lesson).
- Portuguese is Brazilian Portuguese. The Persian of Afghanistan is listed as Dari.
- "Learn a language" has a module for each of the 7,923 languages in ISO 639-3; 22 of them are full courses for beginners written by AI, not yet checked by native speakers (what to look at first is in [review/native/courses/](https://github.com/keyur140/Vidya-Open/tree/main/review/native/courses)); how much the other modules teach depends on how much checked open data exists (details in the [README](https://github.com/keyur140/Vidya-Open/blob/main/README.md)).

## Can you help?
If you speak one of these languages, the most useful thing is to read the short list for your language (last column) and say which words a teacher would really use. Please open an issue: https://github.com/keyur140/Vidya-Open/issues
