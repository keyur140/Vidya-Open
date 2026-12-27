# Infrastructure

## In easy words
All the heavy work is done once, before release: translating, checking, and packing the lessons into files that each carry a fingerprint. A learner's phone then only opens those files. While learning it needs no internet, no server and no AI service. Building the release did use hosted AI reviewers (Claude) to check the translations; the finished app does not.

## Two stages

| Stage | Where it runs | Measured |
|---|---|---|
| Build, once per release | One ordinary computer, CPU only (this run: 4 cores, 15.7 GiB memory, no GPU), with open models run locally: NLLB-200 distilled 600M (651 MB), LaBSE (1.9 GB), a DeBERTa-v3-base NLI model (369 MB) and all-MiniLM-L6-v2 (91 MB) | Final pass for 16 languages: 0.6 to 11.8 minutes per language, 80.5 minutes in all |
| Review, once per change | Hosted AI (Claude) as reviewer and as blind graders | 136 blind audits, 60 failed and fixed; AI-graded only |
| Learning, every day | The learner's own browser, offline | 0 requests to other hosts; tampered pack refused |

![Minutes of the final translation pass per language](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f13_build_minutes.png)

## The app on the device
- Size: 321.9 MB with all 778 lesson packs (release 0.2.0) (409 packs of lessons for open-curriculum topics added on 25 December 2026, 172.1 MB; 11 packs of starter lessons added on 18 December 2026). A device saves 54 files (4.0 MB) at install; every other pack is fetched only when it is opened.
- First visit: 259,388 bytes transferred; first screen 4,983 ms and a lesson 141 ms on a simulated low-cost phone (release 0.2.0, measured 27 December 2026; release 0.1.0 measured again the same day: 300,653 bytes, 5,047 ms, 152 ms).
- Optional, experimental AI tutor: off by default. If switched on, it downloads a small open model once (SmolLM2-1.7B) and runs it on the device (needs WebGPU). It is not covered by the automated tests.

![Megabytes a learner downloads](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/reports/figures/download.png)

The figure was drawn for release 0.1.0. It does not show the packs added after it, which are fetched only when opened.

## Not measured
- Energy use of the build or of the app.
- Any saving in data-centre use compared with other approaches.
- Behaviour on real low-cost phones (only a simulated one).
- Whether a similar system exists elsewhere (no systematic search has been made).

Full page with file references: [INFRASTRUCTURE.md](https://github.com/keyur140/Vidya-Open/blob/main/INFRASTRUCTURE.md).
