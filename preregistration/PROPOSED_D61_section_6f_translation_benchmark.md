<!-- ADOPTED 2026-11-25: approved by the author and added to osf_preregistration.md as section 6f (decision D61). Kept here as the approved text.
Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
Note: Conducted independently; not an official Brunel University London project. -->

## 6f. Study 5 (planned, confirmatory): do the automatic translation checks pick out the better translations? (FLORES-200)

### In plain words
We translate a public, held-out set of sentences (FLORES-200) with the same open model and the same automatic checks the app uses.
Then we compare, with standard scores, the translations our checks accept with the ones they reject. If the checks work, accepted
translations should score higher. We also report how many sentences each language gets through, and whether numbers and signs
always survive. No human review is used here, so this measures the automatic part of the system only.

### Question
RQ5: Among machine translations made by the app's pipeline, do the sentences that pass the automatic checks have higher reference-based
quality than the sentences that fail them?

### Data
- **FLORES-200 devtest** (1,012 English sentences with professional translations; licence CC BY-SA 4.0). It is not used anywhere in
  building the app, its dictionaries, patterns or thresholds. Before any download the source list (site, licence, robots.txt) is shown
  to the author, as for every new source.
- **Languages:** (a) the 16 lesson languages, all 1,012 sentences; (b) every other FLORES-200 language that NLLB-200 supports, on one
  fixed random sample of 200 sentences (seed 2026112406, drawn once, list of sentence IDs and its SHA-256 recorded before translation).

### Systems (fixed before the run)
- **S0:** NLLB-200-distilled-600M first pass (CTranslate2 int8, beam 4), exactly as in `vidya/translate.py`.
- **S1:** the full automatic pipeline of the frozen build (retries, patterns, checks T1–T4, script purity, dictionary terms,
  transliteration, LaBSE thresholds as calibrated per language). The review store, the audit-gated route and any human or AI review are
  **not** used: FLORES sentences are new text.

### Measures
- chrF++ and spBLEU (sacreBLEU, FLORES-200 SentencePiece; the full sacreBLEU signature is recorded), per sentence and per language.
- Number and sign preservation (the T1/T2 rules) on every output.
- Coverage: share of sentences S1 accepts, per language.

### Hypotheses and tests (confirmatory)
- **H5a (main):** for each language, mean sentence-level chrF++ of S1-accepted sentences is higher than that of S1-rejected sentences.
  Test across the 16 lesson languages: one-sided Wilcoxon signed-rank on the per-language difference, α = 0.05.
  Within each language: one-sided Mann–Whitney U, Holm correction across the 16 languages (reported, secondary).
- **H5b:** 100% of S1-accepted outputs keep every number and sign of the source (deterministic; any exception is reported as a failure).
- **Descriptive (no hypothesis):** coverage per language; the same comparison for the ~200-language sample (reported with its smaller
  sample size, no claims beyond description); S1 vs S0 on the sentences S1 accepts.

### What would count against us
H5a not supported (accepted sentences not better than rejected ones) means the automatic checks do not select better translations,
and the release gate's reliance on human/AI review is the only safeguard. This result is reported in full either way.

### Excluded from this study (stated so they are never mixed)
- The internal blind AI audits (seeds 61–64, Easy words, interface) are **exploratory quality checks** of the app's own lessons, graded by
  an AI, not by native speakers. They are reported separately and never as confirmatory results.
- No learning-outcome claim is made from this study.

### Run rule
Run once on the frozen build; inputs, outputs, scores and the sacreBLEU signature are hashed into the run manifest. Any deviation is
written to `deviations.json` before results are looked at.
