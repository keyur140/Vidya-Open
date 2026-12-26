# OSF registration

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X  
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK  
*Conducted independently; not an official Brunel University London project.*

> **In easy words:** the research plan is **registered and public on OSF** since 17 December 2026 (https://doi.org/10.17605/OSF.IO/2GE6C).
> It is locked: the rules for the final tests cannot be changed after seeing the results. The final (confirmatory) tests
> had not been run when it was registered; they are run once, as the plan says. Everything published before that is practice (exploratory).

| What | Value |
|---|---|
| Status | **REGISTERED** 17 December 2026, 23:11:30 UTC (approved by the author the same day; public; no embargo) |
| Registration link and DOI | https://osf.io/2ge6c/ · https://doi.org/10.17605/OSF.IO/2GE6C |
| Template | OSF Preregistration |
| OSF project | none: on 17 December 2026 OSF did not allow a new project to be created, so the files are attached to the registration itself |
| Plan | `preregistration/osf_preregistration.md` and `reports/Preregistration.pdf`; plan SHA-256 `705f39c0b8f46ae1f2f53e8314d7015ef938e67c39493a2b5ca2b35d59b2fa21` |
| Git commit registered | `7bdf0c53c00d3276236d79a870f73befb7158b68` (version 0.1.0) |
| Release archived with it | `vidya-open-0.1.0.zip`, 192,597,232 bytes, 10,443 files, SHA-256 `017950a576cf4e1e5878a91f0e0937ce2943d17a2a54c84b0b1bee9d3aed1c3f`; Merkle root of the files inside `0241bbe9887e580897e3dff707e7ae6dccc0513e8be955d8e8c8e462eecf4b54`. The `release` workflow rebuilds this zip from the registered commit and refuses to publish if the SHA-256 differs |
| Files on OSF | 27 files (plan, PDF, zip and its SHA-256, `SHA256SUMS.txt`, `MERKLE_ROOT.txt`, `README.md`, licence files, `REPRODUCE.md`, `INFRASTRUCTURE.md`, `DECISIONS.md`, `deviations.json`, `CHANGES.md`, `ISSUES.md`, ethics review, `BENCHMARKS.md`, audit results, `RESULTS.md`, exploratory run report, `confirmatory.py`, its dry run, the sealed manifest). OSF's SHA-256 matched the file of the registered commit for every one, before and after registering |
| Foreknowledge statement (the author's choice) | "Authors have observed the data, but have not performed the proposed analyses": development parts were seen and used for tuning, as the plan discloses; the sealed parts and the confirmatory sets were not opened |
| Translation results archived with it | `BENCHMARKS.md`, `runs/benchmarks/translation_audits.json` and, inside the zip, every audit's sample, key and grades (`runs/translate/audit/`, `runs/ui_translate/audit/`), failed audits included |
| Models | NLLB-200 distilled 600M (CTranslate2 int8), LaBSE, DeBERTa-v3-base NLI and all-MiniLM-L6-v2; SHA-256 of each model file in `REPRODUCE.md` |
| Licence | code AGPL-3.0-only or commercial (`COMMERCIAL.md`); lessons CC BY-SA 4.0; machine-translated text CC BY-NC 4.0 (model licence). OSF's own licence menu has no AGPL entry, so it shows CC BY-SA 4.0, the licence of the written plan |

## Kept exactly as registered

The plan `preregistration/osf_preregistration.md`, `reports/Preregistration.pdf` and the other reports are not edited after
registration, so that their fingerprints stay equal to the copies on OSF. This is why the first lines of the plan still say
"DRAFT v0.1, not yet frozen" and "the OSF DOI will be added here": that was true when the file was locked. The link and the DOI
are recorded on this page, in `preregistration/REGISTERED.md`, in `README.md`, `CITATION.cff` and `.zenodo.json` instead.

## Steps

1. Done, 17 December 2026: the repository is public on GitHub (https://github.com/keyur140/Vidya-Open).
2. Done, 17 December 2026: the zip, the plan, the benchmarks and the checksum files were attached to the OSF registration draft, and each uploaded file was checked against its SHA-256.
3. Done, 17 December 2026: the author chose the foreknowledge statement, gave the go, and approved the registration. A registration cannot be undone.
4. Done, 17 December 2026: link, DOI, commit and fingerprints are written here and in `README.md`, `CITATION.cff`, `.zenodo.json` and the wiki.
5. The release zip is published on GitHub by the `release` workflow. It is built from the registered commit and compared with the SHA-256 on OSF. The tag `v0.1.0` sits on a later commit of the main branch that differs only in documents and workflow files (`ISSUES.md`, issue 29).
6. Since 18 December 2026 the confirmatory studies are run, each once, as registered. Done: the fact-checker safety test and the sealed outside tests (18 December; P1 holds, D64), the tutor tests (18 December; P2 and H3 hold, D67), the small-model study (18 to 25 December; H5 supported for 2 of 4 models, D68), the lesson finder check (25 December; 65 of 80 new searches, D72), the Atlas (Study 1, 25 December; structured open material found for 119 of 7,078 living languages, D73), the cross-check of every England key point (Study 4b, 25 December; 743 of 41,079 key points also stated by another publisher family, none contradicted, D72) and the translation check on FLORES-200 (Study 5, 25 to 26 December; H5a supported: accepted translations score higher in 14 of 16 app languages, p = 0.00008; H5b holds: 0 of 13,603 accepted translations lose a number or sign, D74). Every registered study has now been run. The results are in `BENCHMARKS.md`, `DECISIONS.md` and `runs/confirmatory/` of this repository. Any change after registration is recorded in `DECISIONS.md` and `deviations.json` (DEV-1 to DEV-11 so far) with its date and reason.
