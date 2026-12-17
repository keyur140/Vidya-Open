# Data card: "Easy words" level and "Go deeper" map (decision D54)

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK
*Conducted independently; not an official Brunel University London project.*
**Licence of this card and of the Easy sentences:** CC BY-SA 4.0. Oak-derived sentences keep the Open Government Licence v3.0 attribution of their lesson.

## In easy words
Every lesson can be read three ways. **Standard** is the lesson as written. **Easy words** swaps in simpler sentences, but only ones that
three AI checkers find no change in meaning, with the same numbers and the same subject words, and the lesson's exact words are always shown right under it; otherwise you see the original
sentence. **Go deeper** shows the lesson's own key words, common mistakes and questions next to the key point they belong to; it never adds
new text.

## What is in it
| Item | Where | What it holds |
|---|---|---|
| Easy results, one row per sentence | `runs/easy/<pack>.jsonl` | original, model candidate, status (already easy / rewritten / kept original), reason, judges' scores, reading grades, age band |
| Summary | `runs/easy/summary.json` | totals, by age group, reasons, median grade drop |
| Easy in the app | `levels.easy` in each lesson of `app/packs/*.json` | only paragraphs where at least one sentence was rewritten and passed |
| Translated Easy | `runs/easy_tr/<iso>.json` | paragraphs whose every sentence passed the A3/A4 translation checks |
| Deep map | `levels.deep` in each lesson | indices and lesson ids only (no text) |
| Coverage | `runs/levels/coverage.json` | lessons, Deep links, Easy status by age group |

## How it was made
- **Model:** Qwen2.5-1.5B-Instruct (Apache-2.0), run on this machine's CPU, greedy decoding (no randomness), fixed instructions with three
  examples, told the lesson's age band and the subject words to keep. Code: `vidya/easy_level.py`.
- **Checks for every rewrite (all must pass):** three NLI judges both ways ≥ 0.95 and no contradiction (the D48 "same" relation); numbers
  identical; subject words kept; easier (reading grade ≥ 1.0 lower, at/below the age band's target, or not higher with clearly more common
  words); at most 4 words longer; new words common or at least as common as the words replaced; no casual words for ages 9+.
- **Reading grade:** Flesch–Kincaid grade with a fixed syllable rule (`vidya/readability.py`); an estimate for English, used only to compare
  two versions of the same sentence.
- **Word frequencies:** wordfreq 3.1.1 (code Apache-2.0; data CC BY-SA 4.0, which includes material with its own attribution terms such as
  SUBTLEX and Google Books Ngrams). Its data is frozen, which helps reproduction.
- **Reproducible and resumable:** each row is keyed by the SHA-256 of the original sentence; re-running skips finished rows; stricter rules
  are re-applied to stored rows with `regate()` without re-running any model (a rule can only remove rewrites).

## Audit of accepted rewrites (D58)
A random sample of 50 accepted rewrites (seed 20261122, `runs/easy/audit_50.json`) was judged against one rule: does the simpler sentence
state exactly the same facts, with nothing lost, added, narrowed or distorted? Result: **31 same facts, 13 small loss or shift, 6 clear
change of meaning (12%, 95% interval 4.5%–24.3%)**, for example "performed" (a poem) → "sang", and "lung capacity" → "lungs stronger". The
labels were given by the AI build assistant, not by the author, a teacher or a subject expert. The judges' scores do not separate good
and drifted rewrites (about 0.98–0.99 for both), so no threshold change fixes this. **Therefore the app always shows the lesson's exact
checked words right under every simpler sentence**: the simpler version is a reading help, never a replacement.

## Known limits (stated plainly)
- Many rewrites are rejected, mostly because the judges are not sure the meaning is identical. This is by design: a missed simplification
  costs little; a changed fact would cost a lot.
- Sentences for young children (under 9) are short already, so they rarely become 2 grades easier; most stay as written.
- The judges can still miss a small change of meaning. Eyeballing found two kinds (rarer words, casual tone) and rules were added; others may
  exist. No native speaker or teacher has reviewed the Easy sentences yet.
- The reading-grade formula counts sentence and word length, not meaning; it is an estimate.
- Easy translations exist only for the starter lessons (Oak lessons are English).
