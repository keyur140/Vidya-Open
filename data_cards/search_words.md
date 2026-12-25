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
| Development set, right lesson in the top 3, this build (780 lessons) | finder 76/80; without this word list 59/80; old exact-word search 29/80 |
| The same development set on the registered build (167 lessons) | finder 78/80; without this word list 67/80; old exact-word search 29/80 |
| Registered check on new searches (plan section 6d-3; decisions D72 addenda 1 and 2) | 80 searches written after the freeze by a separate AI writer that had not seen the finder, for lessons drawn by seed (`data/search/confirmatory_queries.json`); the finder was not changed |
| New searches, right lesson in the top 3, registered build (167 lessons) | finder 65/80 (exact 95% interval 71% to 89%); without this word list 60/80; old exact-word search 13/80. Spelling slips 20/20, everyday words 26/38, questions 9/10, partial words 10/12 |
| New searches on this build (780 lessons; not the registered measure) | finder 54/80 (exact 95% interval 56% to 78%) |
| England-curriculum course lessons searchable before download | 10,119, shown in a second group (D38) |
| Finding a named course lesson | of 300 sampled: first hit for 286, in the top 8 for 300 when typing the lesson's own words with one letter-swap |
| Known limits | The development set was used while building the finder, and its figure did not hold on new searches: 78/80 became 65/80 on the registered build. The new searches were written by an AI, not collected from learners. English only so far |
