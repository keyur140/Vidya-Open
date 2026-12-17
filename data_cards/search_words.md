# Data card: the lesson finder's everyday-word list, `app/data/search_words.json` (decisions D27, D38)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

A learner should not have to know the lesson's title. Typing "sums", "taking away" or "what plants eat" should find the
right lesson, and a spelling slip should not matter. This small list links everyday words to words that really appear in
lessons. It is checked by code: a phrase is kept only if its target word is in a lesson title or word list.

| | |
|---|---|
| Phrases | 184 |
| Language | eng |
| How it was made | Drafted with AI help, then code-checked against the lesson packs (`vidya/search_words.py`); any phrase whose target is not in a lesson is dropped |
| Development test set | 80 searches written before the finder was built (`data/search/dev_queries.json`) |
| Right lesson in the top 3 | finder 78/80; without this word list 67/80; old exact-word search 29/80 |
| England-curriculum course lessons searchable before download | 10,119, shown in a second group (D38) |
| Finding a named course lesson | of 300 sampled: first hit for 286, in the top 8 for 300 when typing the lesson's own words with one letter-swap |
| Known limits | The development set was used while building the finder, so it flatters it. A fresh set of 80 searches is written after the preregistration freeze and scored without changing the finder. English only so far |
