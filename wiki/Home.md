# Vidya Open

<p align="center"><img src="https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/mascot.png" alt="Vidi the owl, the mascot of Vidya Open" width="150"></p>

![version](https://img.shields.io/badge/version-0.2.0-blue) ![code](https://img.shields.io/badge/code-AGPL--3.0--only%20or%20commercial%20(dual%20licence)-green) ![lessons](https://img.shields.io/badge/lessons-CC%20BY--SA%204.0-green) ![languages](https://img.shields.io/badge/languages-16%20%2B%20English-informational) ![audits](https://img.shields.io/badge/blind%20audits-136%20(60%20failed%2C%20all%20listed)-orange) ![offline](https://img.shields.io/badge/works-offline-purple)

Free, offline learning app with lessons in English and 16 more languages. It runs in a web browser, needs no account, and works without internet after the first visit.

- **Open the app:** https://keyur140.github.io/Vidya-Open/
- **Download everything:** https://github.com/keyur140/Vidya-Open/releases/latest
- **Every benchmark and audit, failed ones included:** [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md)
- **What went wrong and what was done:** [ISSUES.md](https://github.com/keyur140/Vidya-Open/blob/main/ISSUES.md)

**Author (sole author):** KEYUR SHAILESHKUMAR PATEL, ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Brunel University London; KP26 Research Lab, London. Contact: kp26.research.lab@gmail.com
*Conducted independently; not an official Brunel University London project.*

## In easy words
Vidya Open is a learning app. You open it once with internet, and after that it works with no internet at all. It costs nothing and asks for no name or email. The lessons are in 17 languages. Computers and AI checked the translations many times, and every check is written down here, also the ones that failed. No native speaker has checked the translations yet, and no real learners have been studied.

![The same app on a phone, a tablet and a laptop, in dark colours and in right-to-left languages](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/responsive_design.png)

## Status on 27 December 2026 (version 0.2.0, released 27 December; 0.1.0 was released and registered on 17 December)

| What | Number | Where it comes from |
|---|---|---|
| Lessons in English | 10,186 that a learner can open (65 maths, 1 geography, 10,119 from Oak National Academy, 1 of the lessons for open-curriculum topics). 28,614 exist: 167 written for Vidya Open, 10,119 from Oak, 613 starter lessons added 18 Dec 2026 and 17,715 topic lessons added 25 Dec 2026; those not shown wait for the fact check or a named expert (decisions D65, D69) | [README](https://github.com/keyur140/Vidya-Open/blob/main/README.md) |
| Languages besides English | 16, each with 161 of 161 lessons translated and passing the translation checks; a learner can open 66 of them, the same as in English, until the facts of the others are confirmed | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Lesson sentences passing all checks, per language | 6,379 of 6,379 | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Interface texts translated, per language | 1,575 to 1,580 of 1,580 (the rest are the same as in English) | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Blind translation audits | 136 run, 60 failed, every one listed | [BENCHMARKS.md](https://github.com/keyur140/Vidya-Open/blob/main/BENCHMARKS.md) |
| Automated tests | 161 passed, and 7 browser tests at every push (all 18 browser tests run before each release) | [tests workflow](https://github.com/keyur140/Vidya-Open/actions/workflows/tests.yml) |
| Files with a SHA-256 fingerprint | all of them | [SHA256SUMS.txt](https://github.com/keyur140/Vidya-Open/blob/main/SHA256SUMS.txt) |

![Every blind translation audit per language: 136 run, 60 failed, all on record](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f11_audits_by_language.png)

## Limits, stated plainly
- All translation audits were graded by AI. No native speaker has reviewed the translations yet.
- The research is computer-only. No real learners took part.
- The research plan was registered on OSF on 17 December 2026 ([doi 10.17605/OSF.IO/2GE6C](https://doi.org/10.17605/OSF.IO/2GE6C)). Results from before that day are exploratory. Of the final tests it describes, these were run once each by 26 December 2026: the fact-checker safety test and the sealed outside tests (18 December; P1 holds, D64), the tutor tests (18 December; P2 and H3 hold, D67), the small-model study (18 to 25 December; H5 supported for 2 of 4 models, D68), the lesson finder check (25 December; 65 of 80 new searches, D72), the Atlas (Study 1, 25 December; structured open material found for 119 of 7,078 living languages, D73), the cross-check of every England key point (Study 4b, 25 December; 743 of 41,079 key points also stated by another publisher family, none contradicted, D72) and the translation check on FLORES-200 (Study 5, 25 to 26 December; H5a supported: accepted translations score higher in 14 of 16 app languages, p = 0.00008; H5b holds: 0 of 13,603 accepted translations lose a number or sign, D74).
- The release is not signed with a key yet; file fingerprints are in place.

## Pages
- [Getting started](Getting-started)
- [Languages](Languages)
- [How a translation reaches a learner](How-translation-works)
- [Benchmarks and audits](Benchmarks-and-audits)
- [Infrastructure](Infrastructure)
- [Reproduce and verify](Reproduce-and-verify)
- [Known issues and limits](Known-issues-and-limits)
- [Preregistration and OSF](Preregistration-and-OSF)
- [Licence and citation](Licence-and-citation)
- [Questions and answers](FAQ)
