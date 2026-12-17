# Data card: Free Education Atlas evidence (`data/catalog/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

This card describes the list of places where free learning material exists, for each subject, level and language.
It tells you where the data came from, its licence, and its weak points (for example: "material exists" does not mean "material is good").

| | |
|---|---|
| What it is | Records saying "open learning material exists for field F, level L, language ℓ". They come from the catalog, three fetchers (Wikimedia sitematrix with article counts, Kiwix OPDS, Project Gutenberg CSV) and a team-recorded manual file |
| Files | `catalog.yaml` (sources and licences), `snapshots.json` (SHA-256 of each download), `evidence.json` (parsed records), `manual_evidence.csv` |
| Licence rules | Primary outcomes use only open licences. NC material appears only in a sensitivity analysis. |
| Status in this release | Fetchers are built and unit-tested on fixtures, but **not yet run** (no internet in the build environment). Run `python run_all.py --fetch` once. |
| Known biases | Existence is not quality. One Wikipedia edition can mark many cells. Sources listing "many" languages need manual evidence. Gutenberg levels are a fixed rule, not judged per book. |
| Personal data | None |
