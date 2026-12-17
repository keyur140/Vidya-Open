# Data card: bundled fonts (`app/fonts/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

Phones often lack fonts for minority writing systems, so letters show as empty boxes. The app carries open Noto fonts for
the scripts its course files use. A phone only downloads a font when a page needs it, and keeps it for offline use.

| | |
|---|---|
| What it is | `.ttf` Noto fonts, `fonts.css` (one `@font-face` per script with `unicode-range`), `LICENCE-FONTS.txt` |
| How chosen | `vidya/langcourse/fonts.py` scans every character in the course and interface files, finds its Unicode script, and fetches the matching Noto family from the public Noto distribution |
| Licence | SIL Open Font Licence 1.1 (allows bundling and redistribution) |
| Fallback | Before showing a word the app checks (hidden canvas) that the phone can draw it; if not, it shows romanisation and a note |
| Known limits | A few scripts had no file at the source at build time (listed in `runs/langcourse/fonts.json`); those fall back to the phone's fonts and the glyph check |
