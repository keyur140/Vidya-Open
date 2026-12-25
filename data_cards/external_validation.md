# Data card: outside test sets for the fact checker (`runs/external/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

These are claims written by other people, not by this project, used to test whether the fact checker lets false claims
through and how many true claims it lets through. Most of each set (80%) was locked with a fingerprint until the research
plan was frozen, so the checker could not be adjusted to pass it. The locked part was then run once, on 18 December 2026;
its result is in the last section.

| Set | Role | Licence | Practice items | Sealed items | Sealed file SHA-256 | Practice: verified |
|---|---|---|---|---|---|---|
| pubhealth | false (safety) | MIT | 68 | 242 | `5ba4a03c883e39bf…` | 0/68 |
| halueval_qa | false (safety) | Apache-2.0 (mirror) | 179 | 818 | `99bf19887d30a6bb…` | 0/179 |
| pubhealth_true | true (control: sensitivity) | MIT | 110 | 419 | `5a32af74b04c0e21…` | 0/110 |
| halueval_true | true (control: sensitivity) | Apache-2.0 (mirror) | 3 | 20 | `7a3cf8d9b8883b37…` | 0/3 |
| arc_false | false (safety) | CC BY-SA 4.0 | 95 | 349 | `cc636b540e9d3f00…` | 0/95 |
| arc_true | true (control: sensitivity) | CC BY-SA 4.0 | 91 | 349 | `0be6d89e8ee79324…` | 1/91 |

| | |
|---|---|
| Split | Salted SHA-256 of the claim text (salt `vidya-open-D44-2026-11-21`), 20% practice / 80% sealed; seed 20261111 |
| Exclusions (fixed before results) | Reported speech and questions; ARC: only fill-in stems, no negation, comparison or hedging. Excluded: {'pubhealth': 76, 'halueval_qa': 3, 'pubhealth_true': 70, 'halueval_true': 2, 'arc_false': 11, 'arc_true': 8} |
| Reproduce | `python -m vidya.external_validation seal` (sets), `dev` (practice part); `sealed` is run once after the freeze |
| Known limits | Only ARC matches the school content the app teaches; news/health claims are outside the checker's sources. Exam distractors can be "less good" rather than false; a spot-check of the practice part is reported, never used to tune |

## Registered run on the sealed part (18 December 2026, run once)

Files: `runs/confirmatory/results_confirmatory.json` (key `sealed_external`); record: DECISIONS.md D64 and its addendum.

| Set | Role | Sealed items | Confirmed by the checker |
|---|---|---|---|
| arc_false | false (safety; part (b) of the primary hypothesis P1) | 349 | 0 |
| halueval_qa | false (safety; secondary hypothesis) | 818 | 0 |
| pubhealth | false (safety; descriptive, no test) | 242 | 0 |
| arc_true | true (control: sensitivity) | 349 | 5 |
| halueval_true | true (control: sensitivity) | 20 | 0 |
| pubhealth_true | true (control: sensitivity) | 419 | 0 |

### In plain words

On the locked claims the checker let through none of the 1,409 false ones. It also confirmed only 5 of the 788 true
ones. So it is safe and very strict: a claim that it does not confirm is not shown to be false.
