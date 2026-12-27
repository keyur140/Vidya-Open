# Vidya Open infrastructure: what it is and what was measured

Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). KP26 Research Lab, London.
Conducted independently; not an official Brunel University London project.

Facts only, taken from this repository's run files on 17 Dec 2026. No comparison with other systems is made here, and no
claim about energy or data-centre use, because neither has been measured.

## Easy words
Vidya Open does all the heavy work once, before release: it translates the lessons, checks every fact and sentence, and
packs everything into files that each carry a fingerprint (SHA-256). A learner's phone then only opens those files. It needs no internet, no server and
no AI service while the learner uses it. The building step used hosted AI reviewers (Claude) to check the translations;
the finished app does not.

## Two stages

| Stage | Where it runs | What it uses | Measured |
|---|---|---|---|
| 1. Build (once per release) | One ordinary computer, CPU only (this run: 4 cores, 15.7 GiB memory, no GPU) | Open models run locally: NLLB-200 distilled 600M (CTranslate2 int8, 651 MB), LaBSE sentence check (1.9 GB), DeBERTa-v3-base NLI meaning check (369 MB) and, for interface drafts, all-MiniLM-L6-v2 (91 MB); the SHA-256 of each model file is in `REPRODUCE.md`; rule checks, release gate, 3-source fact check, second maths solver | Final pass for 16 languages: 0.6 to 11.8 minutes per language, 80.5 minutes in all, two languages at a time (`runs/translate/manifests/*-pass44.json`); each 6,379 of 6,379 sentences ready |
| 1b. Review (once per change) | Hosted AI (Claude), as reviewer and as blind graders | Every lesson sentence and interface string reviewed; 136 blind audits, 60 failed and fixed (`BENCHMARKS.md`) | AI-graded only (🟡); no native-speaker check yet |
| 2. Learning (every day) | The learner's own browser, offline | Pre-built packs, local search, exact maths, encrypted local storage | 0 requests to other hosts (B1); tampered pack refused (B2); unchanged pack verified (B3); learner name not stored readably (B4) (`runs/benchmarks/privacy_integrity.json`) |

![Minutes of the final translation pass per language](docs/figures/f13_build_minutes.png)

![Megabytes a learner downloads](reports/figures/download.png)

The figure was drawn for release 0.1.0. It does not show the packs added after it, which are fetched only when opened.

## The app on the device
- Size (release 0.2.0): 321.9 MB (321,896,788 bytes in 4,738 files) with all 778 lesson packs (297.9 MB packs, 24.0 MB everything else): 161 lessons in each of 16 languages, 10,286 lessons in the 70 base packs, 613 starter lessons in the 11 packs added on 18 December 2026 and 17,715 lessons in the 409 packs added on 25 December 2026 (measured with `du -sb app`). GitHub Pages accepts a site of up to 1 GB.
- First visit: 259,388 bytes transferred; first screen 4,983 ms, lesson 141 ms on a simulated low-cost phone (CPU 6 times slower, slow network) (`runs/perf/current.json`, release 0.2.0, measured 27 December 2026; release 0.1.0 measured again the same day on the same machine: `runs/perf/release_0.1.0_again.json`). The part of the app kept for offline use from the start is 4.0 MB (54 files listed in `app/version.json`, 582,889 bytes compressed; `runs/perf/install_list.json`); every other pack is fetched only when the learner opens it. From 18 to 25 December 2026 the live app also saved the 11 added packs at install (65 files, 1,500,849 bytes compressed); decision D71 corrected this.
- Screens: 140 phone-to-desktop screens checked, 0 with sideways scroll, 0 buttons under 40 px (`runs/responsive/results.json`); 74 screens, 0 accessibility violations (axe-core 4.14.0).
- Every file has a SHA-256 in `SHA256SUMS.txt`; the Merkle root in `MERKLE_ROOT.txt`; `python verify.py` re-checks them and rebuilds the maths pack byte for byte.
- Optional, experimental AI tutor: off by default; if switched on it downloads a small open model once (SmolLM2-1.7B) and runs it on the device (needs WebGPU). Not covered by the automated tests.

## Not measured (stated so nobody assumes otherwise)
- Energy use of the build or of the app.
- Any saving in data-centre use compared with other approaches.
- How the app behaves on real low-cost phones (only a simulated one).
- Whether a similar system exists elsewhere (no systematic search has been made).
