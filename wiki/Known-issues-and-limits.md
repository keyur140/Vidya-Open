# Known issues and limits

## In easy words
Things went wrong while this was built, and some things are not done. They are all written down, with what was done about each one.

## The list
[ISSUES.md](https://github.com/keyur140/Vidya-Open/blob/main/ISSUES.md) has 66 entries on 27 December 2026: what was wrong, how it was found, what was done, and whether it is fixed or open.

## Open on the day of release
- **No native-speaker review.** Every translation is AI-checked only. The words to check first are listed per language in [review/native/](https://github.com/keyur140/Vidya-Open/tree/main/review/native).
- **No real learners.** The research is computer-only; learners are simulated.
- **Registered tests: each was run once; the last one finished on 26 December 2026.** The research plan was registered on OSF on 17 December 2026 ([doi 10.17605/OSF.IO/2GE6C](https://doi.org/10.17605/OSF.IO/2GE6C)). The safety part of the confirmatory studies was run once on 18 December 2026 (P1 holds: 2 of 1,405 planted false facts and 0 of 349 sealed false answers confirmed; see DECISIONS.md D64). The tutor test also ran once that day (D67: P2 holds, 0 of 481 genuine lines rejected; H3 2,010 of 2,023 planted errors caught). The small-model part ran once between 18 and 25 December 2026 (D68): H5 (accuracy on maths items falls as the level rises) is supported for OLMo-2 1B and Qwen2.5 1.5B and not supported for SmolLM2 1.7B and Phi-3.5 3.8B; of the 260 lessons the four models wrote, 13 passed every gate (all by Qwen2.5). Some prompts got no answer within the 600-second limit and count as empty answers (deviations DEV-7 and DEV-8); the limit depends on the machine. The lesson finder was checked once on 25 December 2026 (D72): the right lesson was among the first three for 65 of 80 new searches. The Atlas (Study 1) was downloaded and analysed once that day (D73): structured open material was found for 119 of 7,078 living languages. Wikimedia refused 294 of 612 requests for an article count; a second reading from its data files shows that this changes the result very little. The cross-check of every England key point (Study 4b, D72) finished that day: 743 of 41,079 key points are also stated by another publisher family and none is contradicted; only 2 of 10,119 lessons have every key point confirmed elsewhere, which does not make the others wrong. The translation check on FLORES-200 (Study 5, D74) finished on 26 December 2026: in 14 of the 16 app languages the translations the checks accept score higher against a professional translation than the ones they refuse (p = 0.00008); in Hindi and Indonesian slightly lower. No accepted translation lost a number or sign. The checks accepted 84% of sentences in the app languages and 72% in 184 other languages; Santali accepted none (DEV-10) and Greek 4 of 200. The run stopped twice (lack of memory, a workspace restart) and went on with the unfinished languages. Tables: BENCHMARKS.md.
- **Not signed.** No signing key exists yet; file fingerprints are in place.
- **England-curriculum lessons are English only.** The 10,119 Oak National Academy lessons are not translated.
- **The fact checker is very strict.** In the registered run on sealed claims written by others (18 December 2026) it let through 0 of 349, 0 of 818 and 0 of 242 false claims, and confirmed only 5 of 349, 0 of 20 and 0 of 419 true ones (ARC, HaluEval, PubHealth). Of the project's own 378 true facts it confirmed 36. On the practice part before the freeze: 0 of 95 false and 1 of 91 true.
- **Simpler wording can drift.** A spot check of 50 "Easy words" sentences found 6 that changed the meaning, so the lesson's exact words are always shown under the simpler sentence.
- **Translated text and commercial use.** Machine-translated text made with NLLB-200 falls under that model's CC BY-NC 4.0 licence.

## Added on 25 December 2026
- **Most lessons written by AI wait.** Of the 18,328 English lessons added after the release, learners can open 1. The others wait until three sources confirm every fact or a named teacher or expert approves them. They were written, read and audited by AI only. Waiting does not mean wrong.
- **Small faults remain in them.** In the last sample audit 56 of 450 randomly drawn lessons had a small fault (none serious).
- **What a learner can open.** 10,186 lessons in English and 66 in each other language; the other starter lessons wait for the fact check in every language.
- **Left-over English on some screens.** A strict language test finds 34 screens in 10 languages with a few words in Latin letters (names and an author note); see row 55 of ISSUES.md.
- **The added lessons are English only.**

## Report a problem
- A wrong translation, a broken screen, a wrong fact: https://github.com/keyur140/Vidya-Open/issues
- A security problem: see [SECURITY.md](https://github.com/keyur140/Vidya-Open/blob/main/SECURITY.md)
