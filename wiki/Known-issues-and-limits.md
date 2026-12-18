# Known issues and limits

## In easy words
Things went wrong while this was built, and some things are not done. They are all written down, with what was done about each one.

## The list
[ISSUES.md](https://github.com/keyur140/Vidya-Open/blob/main/ISSUES.md) has 34 entries on 18 December 2026: what was wrong, how it was found, what was done, and whether it is fixed or open.

## Open on the day of release
- **No native-speaker review.** Every translation is AI-checked only. The words to check first are listed per language in [review/native/](https://github.com/keyur140/Vidya-Open/tree/main/review/native).
- **No real learners.** The research is computer-only; learners are simulated.
- **Final tests not run yet.** The research plan was registered on OSF on 17 December 2026 ([doi 10.17605/OSF.IO/2GE6C](https://doi.org/10.17605/OSF.IO/2GE6C)). The safety part of the confirmatory studies was run once on 18 December 2026 (P1 holds: 2 of 1,405 planted false facts and 0 of 349 sealed false answers confirmed; see DECISIONS.md D64). The tutor test also ran once that day (D67: P2 holds, 0 of 481 genuine lines rejected; H3 2,010 of 2,023 planted errors caught). The small-model part (H5, Study 3) is still to be run, once.
- **Not signed.** No signing key exists yet; file fingerprints are in place.
- **England-curriculum lessons are English only.** The 10,119 Oak National Academy lessons are not translated.
- **The fact checker is very strict.** On practice claims written by others it let through 0 of 95 false claims but only 1 of 91 true ones.
- **Simpler wording can drift.** A spot check of 50 "Easy words" sentences found 6 that changed the meaning, so the lesson's exact words are always shown under the simpler sentence.
- **Translated text and commercial use.** Machine-translated text made with NLLB-200 falls under that model's CC BY-NC 4.0 licence.

## Report a problem
- A wrong translation, a broken screen, a wrong fact: https://github.com/keyur140/Vidya-Open/issues
- A security problem: see [SECURITY.md](https://github.com/keyur140/Vidya-Open/blob/main/SECURITY.md)
