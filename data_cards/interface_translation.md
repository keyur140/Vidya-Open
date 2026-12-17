# Data card: the app's interface in other languages (`app/data/ui/<language>.json`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

The app is written in English. For each other language there is one small file that says, for every button, menu and
message, what to show instead. When a learner picks a language, the app swaps the text on the screen and, for
right-to-left languages, mirrors the whole page. If a phrase has no safe translation, the English phrase is shown.

| | |
|---|---|
| What it is | One JSON file per language: `{"strings": {English phrase: translated phrase}, "source_of": {...}, counts}` plus `index.json` listing the languages |
| How phrases are found | Automatically, by reading the app's JavaScript and HTML (`vidya/ui_strings.py`), plus subject and topic names from the UNESCO lists. Values inserted by code become placeholders such as `{0}` |
| Source 1: word list | The shortest and most visible words and phrases (Home, Back, Save, Search lessons...) come from `vidya/ui_glossary.py`. **Drafted by an AI assistant (Claude, by Anthropic); not yet checked by native speakers.** Full list for 12 languages; a shorter list of the surest words for Swahili, Pashto, Hausa and Amharic |
| Source 2: model | Longer text is translated by the same open model as the lessons (NLLB-200 distilled, CC BY-NC 4.0) with the same checks: numbers kept, signs kept, meaning kept when translated back. Placeholders must survive. One- and two-word phrases from the model are accepted only if the round trip returns the same words |
| Source 3: AI drafts (D49, 21 Nov 2026) | Texts the model could not translate safely were drafted by an AI assistant (Claude, by Anthropic) in `vidya/ui_drafts/<language>.json`. A draft is used only if it passes the same checks: numbers, signs and placeholders kept, no stray English words in non-Latin scripts, and meaning kept when the open model translates it back (closest of 4 back-translations; sentence-embedding similarity with all-MiniLM-L6-v2, Apache-2.0: labels ≥ 0.55, sentences ≥ 0.75). Marked `ai-draft` in `source_of`; rejected drafts listed in `runs/ui_translate/drafts_rejected_<language>.json` |
| Plural forms (D50) | Counted texts can carry one form per plural category of the language (`plurals`, from `vidya/ui_plurals.json`, AI-drafted; Russian and Arabic so far); the app picks the form with Intl.PluralRules for the chosen language |
| Fallback | Anything that still fails stays in English |
| Licence | CC BY-NC 4.0 (because of the translation model's licence) |
| Reproduce | `python -m vidya.ui_translate` (uses the cached model; finished phrases are cached) |
| Known limits | No native-speaker review. A button word can be correct on its own and still wrong in its context. After the AI review of every string (D61), 1,575 to 1,580 of 1,580 strings are translated per language; the rest are the same in every language (for example "{0} MB"). Numbers use each language's own digits where it has them (D31). Language names in the list also show the language's own name where the phone knows it |
