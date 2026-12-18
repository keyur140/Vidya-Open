# Benchmarks and audits

## In easy words
Every test that was run is listed, also the ones that failed. The table file is made by a program from the result files, so nobody types the numbers by hand.

## The main file
[BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) is made by `python3 scripts/benchmarks_table.py`. The tests workflow fails if the file does not match the result files.

## Headline numbers on 17 December 2026

| Check | Result | File |
|---|---|---|
| Blind translation audits | 136 run, 60 failed, all listed; the last audit of each kind passed for every language | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Final translation pass (pass 44) | 6,379 of 6,379 sentences ready and 161 of 161 lessons in each of 16 languages | [runs/translate/manifests/](https://github.com/keyur140/Vidya-Open/tree/main/runs/translate/manifests) |
| Privacy and integrity (B1 to B4) | 0 requests to other hosts; tampered pack refused; unchanged pack verified; learner name not stored readably | [privacy_integrity.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/benchmarks/privacy_integrity.json) |
| Screen sizes | 100 screens, 0 with sideways scroll, 0 buttons under 40 px | [runs/responsive/](https://github.com/keyur140/Vidya-Open/tree/main/runs/responsive) |
| Accessibility (axe-core 4.14.0) | 44 screens, 0 violations | [runs/a11y_audit/](https://github.com/keyur140/Vidya-Open/tree/main/runs/a11y_audit) |
| Speed on a simulated low-cost phone | first screen 5,050 ms, lesson 183 ms, first visit 274,722 bytes | [runs/perf/current.json](https://github.com/keyur140/Vidya-Open/blob/main/runs/perf/current.json) |
| Maths answers | 2,486 of 2,486 agree between two separate solvers | [reports/RESULTS.md](https://github.com/keyur140/Vidya-Open/blob/main/reports/RESULTS.md) |
| Automated tests | 112 passed | [tests workflow](https://github.com/keyur140/Vidya-Open/actions/workflows/tests.yml) |

![Blind audits per language](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f11_audits_by_language.png)

![Blind audits by what they checked](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f12_audits_by_kind.png)

![Waiting time on a simulated low-cost phone](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/reports/figures/speed.png)

Blue means an audit passed with 0 serious errors; orange means it failed.

## How to read a failed audit
A failed audit means the graders found at least one serious error in the sample. The fail is kept. Every finding is fixed, or kept with a written reason, and a new audit with a new random seed is run. The record of what was fixed after each fail is in [CHANGES.md](https://github.com/keyur140/Vidya-Open/blob/main/CHANGES.md).

## The 613 starter lessons added on 18 December 2026
- Blind AI audits: 7 gradings, 6 failed and were kept, every finding fixed; the last one (seed 791) passed with 0 serious findings in 90 lessons. Every one of the 613 lessons was graded at least once.
- Blind audits of the lesson pictures (all 613 pictures as images each time): seed 792 failed (30 serious), seed 793 failed (3 serious), seed 794 passed (0 serious, 147 minor). Failed audits are kept.
- 3-source fact check (frozen verifier, publisher copies rebuilt on 18 December 2026): 3 of 1,226 facts confirmed, so 0 of 613 lessons are shown to learners yet; 0 of 600 planted wrong facts were confirmed.
- Details: [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) and decision D65 in [DECISIONS.md](https://github.com/keyur140/Vidya-Open/blob/main/DECISIONS.md).

## Limits
- All graders are AI. AI graders can miss errors and can agree with each other for the wrong reason.
- A sample audit shows the error rate of the sample; it does not prove that every sentence is right.
- The phone speed is from a simulated phone, not a real one.
- The side-by-side of public facts about other offline tools makes no "better" claim: [offline_comparison.md](https://github.com/keyur140/Vidya-Open/blob/main/runs/benchmarks/offline_comparison.md).
