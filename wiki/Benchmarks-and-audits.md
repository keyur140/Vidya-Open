# Benchmarks and audits

## In easy words
Every test that was run is listed, also the ones that failed. The table file is made by a program from the result files, so nobody types the numbers by hand.

## The main file
[BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) is made by `python3 scripts/benchmarks_table.py`. The tests workflow fails if the file does not match the result files.

## Headline numbers (17 December 2026; screens, speed, install size and tests measured again on 25 December 2026)

| Check | Result | File |
|---|---|---|
| Blind translation audits | 136 run, 60 failed, all listed; the last audit of each kind passed for every language | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Final translation pass (pass 44) | 6,379 of 6,379 sentences ready and 161 of 161 lessons in each of 16 languages | [runs/translate/manifests/](https://github.com/keyur140/Vidya-Open/tree/main/runs/translate/manifests) |
| Privacy and integrity (B1 to B4) | 0 requests to other hosts; tampered pack refused; unchanged pack verified; learner name not stored readably | [privacy_integrity.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/benchmarks/privacy_integrity.json) |
| Screen sizes | 140 screens, 0 with sideways scroll, 0 buttons under 40 px | [runs/responsive/](https://github.com/keyur140/Vidya-Open/tree/main/runs/responsive) |
| Accessibility (axe-core 4.14.0) | 74 screens, 0 violations | [runs/a11y_audit/](https://github.com/keyur140/Vidya-Open/tree/main/runs/a11y_audit) |
| Speed on a simulated low-cost phone | first screen 4,983 ms, lesson 141 ms, first visit 259,388 bytes (release 0.2.0, 27 December 2026; release 0.1.0 measured again the same day: 5,047 ms, 152 ms, 300,653 bytes) | [runs/perf/current.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/perf/current.json) |
| Files saved at install | 54 files, 582,889 bytes compressed (release 0.2.0; release 0.1.0: 54 files, 560,104 bytes; from 18 to 25 December 2026 the live app saved 65 files, 1,500,849 bytes, a fault corrected by decision D71) | [runs/perf/install_list.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/perf/install_list.json) |
| Maths answers | 2,486 of 2,486 agree between two separate solvers | [reports/RESULTS.md](https://github.com/keyur140/Vidya-Open/blob/main/reports/RESULTS.md) |
| Lesson finder, registered check on 80 new searches (25 December 2026) | right lesson in the top 3 for 65 of 80 (exact 95% interval 71% to 89%); on the searches used while building the finder it was 78 of 80 | [confirmatory_eval.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/search/confirmatory_eval.json) |
| Automated tests | 161 passed, and 7 browser tests at every push (all 18 browser tests run before each release) | [tests workflow](https://github.com/keyur140/Vidya-Open/actions/workflows/tests.yml) |

![Blind audits per language](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f11_audits_by_language.png)

![Blind audits by what they checked](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f12_audits_by_kind.png)

![Waiting time on a simulated low-cost phone](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/reports/figures/speed.png)

Blue means an audit passed with 0 serious errors; orange means it failed. The waiting-time figure was drawn for release 0.1.0.

## Registered runs (each run once, after the plan was registered on 17 December 2026)
- **Fact checker, safety** (18 December 2026): 2 of 1,405 planted false facts and 0 of 349 sealed false exam answers were confirmed; the primary hypothesis P1 (fewer than 1% on both sets) holds. The plan's strict target of zero was missed by two. True facts confirmed: 36 of 378.
- **Outside tests on the sealed parts** (18 December 2026): false claims confirmed: 0 of 818 (HaluEval) and 0 of 242 (PubHealth). True claims confirmed: 5 of 349 (ARC), 0 of 20 (HaluEval), 0 of 419 (PubHealth).
- **Tutor** (18 December 2026): 0 of 481 genuine lesson lines wrongly rejected (P2 holds); 2,010 of 2,023 planted errors caught (H3 holds).
- **Small models** (18 to 25 December 2026): accuracy on maths items fell as the level rose for 2 of 4 models (H5 supported for qwen2.5:1.5b and OLMo-2 1B, not supported for smollm2:1.7b and phi3.5:3.8b). Lessons fit to ship: 13 of 65 for qwen2.5:1.5b, 0 of 65 for each of the other three.
- **Lesson finder** (25 December 2026): right lesson in the top 3 for 65 of 80 new searches.
- **The Atlas** (25 December 2026): structured open material (textbooks, courses, simulations) was found for 119 of 7,078 living languages, any open material for 2.30% of the 5,096,160 cells of field, level and language. The counting rule is generous: one Kiwix package counts for all 80 fields at several levels.
- **The full Atlas** (exploratory, 26 December 2026, D75): each package counts only for its own subjects, and eight more sources were read (PhET, OpenStax, Open Textbook Library, LibreTexts, StoryWeaver, Global Digital Library, African Storybook, and the subject lists of Wikibooks and Wikiversity; Bloom Library could not be read). Structured open material: 9,728 of 5,096,160 cells (0.19%), 233 languages with some, 12 with it in at least a quarter of their cells, none at doctorate level.
- **Registered cross-check of the England lessons (Study 4b, finished 25 December 2026):** 743 of 41,079 key points (1.81%; exact 95% interval 1.68% to 1.94%) are also stated by at least one publisher family outside the UK public sector, 56 by at least three; 0 are contradicted. 2 of 10,119 lessons have every key point confirmed elsewhere (D72 addendum 4).
- **Finished on 26 December 2026:** the translation check on FLORES-200 (Study 5): H5a supported (14 of 16 app languages higher for accepted translations, p = 0.00008), H5b holds (0 of 13,603). Table in BENCHMARKS.md.
- Tables with every count and p-value: [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md). Record of each run and of every deviation: [DECISIONS.md](https://github.com/keyur140/Vidya-Open/blob/main/DECISIONS.md) and `deviations.json`.

## How to read a failed audit
A failed audit means the graders found at least one serious error in the sample. The fail is kept. Every finding is fixed, or kept with a written reason, and a new audit with a new random seed is run. The record of what was fixed after each fail is in [CHANGES.md](https://github.com/keyur140/Vidya-Open/blob/main/CHANGES.md).

## The 613 starter lessons added on 18 December 2026
- Blind AI audits: 7 gradings, 6 failed and were kept, every finding fixed; the last one (seed 791) passed with 0 serious findings in 90 lessons. Every one of the 613 lessons was graded at least once.
- Blind audits of the lesson pictures (all 613 pictures as images each time): seed 792 failed (30 serious), seed 793 failed (3 serious), seed 794 passed (0 serious, 147 minor). Failed audits are kept.
- 3-source fact check (frozen verifier, publisher copies rebuilt on 18 December 2026): 3 of 1,226 facts confirmed, so 0 of 613 lessons are shown to learners yet; 0 of 600 planted wrong facts were confirmed.
- Details: [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) and decision D65 in [DECISIONS.md](https://github.com/keyur140/Vidya-Open/blob/main/DECISIONS.md).

## The 17,715 lessons for open-curriculum topics (18 to 25 December 2026)
- Written by AI so that every topic of the open curricula that were collected has a lesson (decision D69). They are not part of the registered studies.
- Blind AI readings: every lesson was read at least once with a fixed rubric (first reading of 17,715: 11,424 without a finding, 4,949 minor, 1,342 serious); every finding was corrected and the changed lessons were read again (8 readings in all).
- Sample audits: seed 795 failed (4 serious findings in 703 lessons) and is kept; seed 796 passed (0 serious, 92 minor in 689 lessons). In its random part 56 of 450 lessons still had a small fault.
- Every accepted answer was read in its sentence by two AI readers: 1,087 of 19,431 removed.
- 3-source fact check (frozen verifier, as for the registered run): 92 of 35,430 facts confirmed, 23 flagged, the rest held; 1 of 17,715 lessons has every fact confirmed and is shown to learners; 0 of 600 planted wrong facts were confirmed.
- The other 17,714 lessons are in the app for reviewers only, until a named teacher or expert approves them. Waiting does not mean wrong.
- Details: [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) and decision D69 in [DECISIONS.md](https://github.com/keyur140/Vidya-Open/blob/main/DECISIONS.md).

## Limits
- All graders are AI. AI graders can miss errors and can agree with each other for the wrong reason.
- A sample audit shows the error rate of the sample; it does not prove that every sentence is right.
- The phone speed is from a simulated phone, not a real one.
- The lessons written by AI were read and audited by AI models of one family. No teacher or subject expert has read them.
- The side-by-side of public facts about other offline tools makes no "better" claim: [offline_comparison.md](https://github.com/keyur140/Vidya-Open/blob/main/runs/benchmarks/offline_comparison.md).
