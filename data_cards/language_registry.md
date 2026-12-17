# Data card: Language registry (`data/taxonomy/languages_iso639_3.json`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

This card describes the list of all the world's languages (7,923 codes) that the app knows about, so every language
has a place ready for lessons, even before any lessons are written in it.

| | |
|---|---|
| What it is | All 7,923 ISO 639-3 language codes (7,078 living), each with name, scope, type and writing direction |
| Source | ISO 639-3 tables (SIL International) via the `pycountry` package |
| Use | Gives every language a slot in the app and in the Atlas |
| Writing direction | Marked right-to-left for a listed set of Arabic-script, Hebrew-script and Syriac-script languages; everything else defaults to left-to-right. Languages with several scripts may need a per-pack override. |
| Known limits | Codes are not speaker counts. Some languages that communities consider distinct share a macrolanguage code. |
