# Data card: Subject lesson packs (English), `packs/<subject>-en.json`

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

Nine subject packs (reading and writing, science, health, history, geography, citizenship and law, computing, arts and music,
money skills). Each lesson has a picture, an easy-words version, a go-deeper version, a quiz with an explanation for every
wrong answer, and a picture word list. Learners only see a lesson after **every** fact in it is confirmed by 3 independent
publishers. Until then it is "held" (teachers can preview it in Reviewer mode).

| | |
|---|---|
| What it is | 46 lessons across 9 subjects; facts written as gap sentences; multiple-choice questions grounded in a lesson fact (build gate) |
| Language | English (`eng`), left-to-right |
| Licence | CC BY-SA 4.0 (original text and SVG pictures) |
| Verification | `requires_verification: true`; per lesson `verification.status` = `verified` only if all facts pass the 3-source check (see `data_cards/fact_verification.md`) |
| Build gates | every fact has a gap, every lesson has easy + deep text, every lesson has a picture, every wrong option explained, every MCQ grounded in a fact, prerequisites exist |
| Known limits | Written in English and machine-translated into 16 languages (see `data_cards/translations.md` if present, and RESULTS.md); written by the project, not yet reviewed by subject teachers; lessons cover core topics, not full national syllabuses |
