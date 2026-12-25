# Known issues and limits

## In easy words
Things went wrong while this was built, and some things are not done. They are all written down, with what was done about each one.

## The list
[ISSUES.md](https://github.com/keyur140/Vidya-Open/blob/main/ISSUES.md) has 58 entries on 25 December 2026: what was wrong, how it was found, what was done, and whether it is fixed or open.

## Open on the day of release
- **No native-speaker review.** Every translation is AI-checked only. The words to check first are listed per language in [review/native/](https://github.com/keyur140/Vidya-Open/tree/main/review/native).
- **No real learners.** The research is computer-only; learners are simulated.
- **Registered tests: all run once.** The research plan was registered on OSF on 17 December 2026 ([doi 10.17605/OSF.IO/2GE6C](https://doi.org/10.17605/OSF.IO/2GE6C)). The safety part of the confirmatory studies was run once on 18 December 2026 (P1 holds: 2 of 1,405 planted false facts and 0 of 349 sealed false answers confirmed; see DECISIONS.md D64). The tutor test also ran once that day (D67: P2 holds, 0 of 481 genuine lines rejected; H3 2,010 of 2,023 planted errors caught). The small-model part ran once between 18 and 25 December 2026 (D68): H5 (accuracy on maths items falls as the level rises) is supported for OLMo-2 1B and Qwen2.5 1.5B and not supported for SmolLM2 1.7B and Phi-3.5 3.8B; of the 260 lessons the four models wrote, 13 passed every gate (all by Qwen2.5). Some prompts got no answer within the 600-second limit and count as empty answers (deviations DEV-7 and DEV-8); the limit depends on the machine. Tables: BENCHMARKS.md.
- **Not signed.** No signing key exists yet; file fingerprints are in place.
- **England-curriculum lessons are English only.** The 10,119 Oak National Academy lessons are not translated.
- **The fact checker is very strict.** On practice claims written by others it let through 0 of 95 false claims but only 1 of 91 true ones.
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
