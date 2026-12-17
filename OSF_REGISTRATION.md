# OSF registration

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X  
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK  
*Conducted independently; not an official Brunel University London project.*

> **In easy words:** the research plan (`preregistration/osf_preregistration.md`) is not registered yet. When the author
> registers it on OSF, the plan is locked in public before the final tests are run, so the rules cannot be changed after
> seeing the results. This page will then hold the link, the date and the fingerprints, all copied from OSF and the files.

| What | Value |
|---|---|
| Registration | not yet (only the author can register; planned by 26 December 2026) |
| OSF project | none: on 17 December 2026 OSF did not allow a new project to be created, so the files are attached to the registration itself |
| Registration draft | prepared on 17 December 2026 with the OSF Preregistration form, private until the author registers it |
| Plan | `preregistration/osf_preregistration.md` (draft v0.1) and `reports/Preregistration.pdf` |
| Release archived with it | `vidya-open-0.1.0.zip`, with `SHA256SUMS.txt` and `MERKLE_ROOT.txt` inside; the zip's own SHA-256 is given on the GitHub release page and on OSF |
| Translation results archived with it | `BENCHMARKS.md`, `runs/benchmarks/translation_audits.json`, every audit's sample, key and grades (`runs/translate/audit/`, `runs/ui_translate/audit/`), failed audits included |
| Models | NLLB-200 distilled 600M (CTranslate2 int8), LaBSE, DeBERTa-v3-base NLI and all-MiniLM-L6-v2; SHA-256 of each model file in `REPRODUCE.md` |
| Licence | code AGPL-3.0-only or commercial (`COMMERCIAL.md`); lessons CC BY-SA 4.0; machine-translated text CC BY-NC 4.0 (model licence) |

## Steps

1. Done, 17 December 2026: the repository is public on GitHub (https://github.com/keyur140/Vidya-Open). The release zip is published there by the `release` workflow, which the author starts.
2. The same zip, the plan, the benchmarks and the checksum files are attached to the OSF registration draft, and each uploaded file is checked against its SHA-256.
3. The author registers the plan on OSF (this locks it). Only the author can do this step.
4. The OSF registration link and date are written here and in `preregistration/osf_preregistration.md`; then the confirmatory studies are run once.
