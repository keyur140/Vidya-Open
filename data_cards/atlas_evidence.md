# Data card: Free Education Atlas evidence (`data/catalog/`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

This card describes the list of places where free learning material exists, for each subject, level and language.
It tells you where the data came from, its licence, and its weak points (for example: "material exists" does not mean "material is good").
The list was downloaded once, on 25 December 2026. Wikipedia's owner stopped answering halfway because the program asked too fast, so part of
its language editions is missing. We read the same numbers again from its official files; the overall result hardly changes.

| | |
|---|---|
| What it is | 11,026 downloaded records saying "open learning material exists for field F, level L, language ℓ", from Wikimedia (150), the Kiwix catalogue (10,348) and Project Gutenberg (528, one for each language, field and level group), plus the 20 records that the catalogue file gives |
| Files | `catalog.yaml` (sources and licences), `snapshots.json` (SHA-256, size and time of each download), `evidence.json` (parsed records), `manual_evidence.csv` (for records entered by the author; it holds none). Tables of the download and of the cross-check: `runs/confirmatory/study1/fetch/` |
| When and how | 25 December 2026, 14:58 to 15:04 UTC, once, with the registered program, on a GitHub machine. The raw downloads are not kept |
| Missing | 294 of the 612 open Wikimedia editions asked for their article count ("429 Too Many Requests"). They count as missing. An added check read all 618 editions from Wikimedia's data files on the same day |
| Rule not kept | The registered program reads an address that Wikimedia's robots.txt disallows. The author allowed this once, as an exception (DECISIONS.md D73) |
| Licence rules | Primary outcomes use only open licences. Non-commercial material appears only in a sensitivity analysis |
| Known biases | Existence is not quality. One record can mark many cells: a Kiwix package such as the PhET simulations counts for all 80 fields at five levels, although it covers physics and mathematics; for 47 of the 119 living languages with structured material it is the only structured record. One Wikipedia edition also marks all fields. Sources listing "many" languages need manual evidence, and there is none, so material for the early years is undercounted. Gutenberg levels are a fixed rule, not judged per book |
| Full Atlas (exploratory) | A second, stricter reading in `runs/atlas_full/` (DECISIONS.md D75): each Kiwix package counts only for the subjects its name covers, and eight approved sources were added. Result: structured material in 9,728 cells (0.19%), for 233 languages, in at least 25% of the cells of 12. It does not replace the registered result |
| Personal data | None |
