# Kolibri and Vidya Open: a side-by-side of public facts (D61)

> **Replaced on 17 Dec 2026 by [`offline_comparison.md`](offline_comparison.md).** This file is kept unchanged below as the record of 25 Nov 2026; its Vidya Open column describes that date (for example, 15 languages were still held back then).

Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
Compiled 2026-11-25. Kolibri facts come only from the public pages listed below, as they read on that date. Vidya Open facts come from this repository's run files.
Nothing here says one is better. Kolibri is a mature, widely deployed platform; Vidya Open is an unreleased research build.

| Topic | Kolibri (Learning Equality) | Vidya Open (this build) |
|---|---|---|
| Code licence | MIT [1][2] | GNU AGPL-3.0-only + Ethical Charter (`LICENSE`, `ETHICAL_CHARTER.md`) |
| Offline | Offline-first; internet needed once to download, then use is offline [3][4] | Offline PWA; 0 requests to other hosts in a measured learner session (`runs/benchmarks/privacy_integrity.json`, B1) |
| Platforms | Windows, macOS, Linux; server deployments [5][6] | Any modern browser (installable web app) |
| Content source | Curated, openly licensed resources, mostly from organisations with an educational mandate; Kolibri Studio lets curriculum experts build "channels" [4] | Own lessons (each fact needs 3 independent publisher groups) plus open-licence curricula (Oak National Academy, OGL v3.0) |
| Library size | "More than 100,000 free open learning resources in many languages, used in more than 190 countries and territories" [7] | 10,286 lessons in 70 packs (`app/version.json` build index) |
| Sync between devices | Peer-to-peer sync of content and data [6] | Not built; progress stays on the device (encrypted) |
| Teacher tools | Coach tools, assignments, reports [4] | Not built (single-learner app; reviewer mode only) |
| Translation of lessons | Content is available in many languages (per channel) [8] | Machine translation behind a release gate; Gujarati fully reviewed by AI (not a native speaker); 15 other languages held back until reviewed (DECISIONS D61) |
| Digital Public Good | Verified DPG (evaluated 12 May 2024) [9] | Not assessed |

Sources (Kolibri):
1. learningequality.org/download/ — "released for use under the open-source MIT license".
2. github.com/learningequality (repository list, licence: MIT).
3. interoperable-europe.ec.europa.eu/node/704034 — download requires internet once, then use is offline.
4. learningequality.org/kolibri/ — offline-first platform; Kolibri Studio channels; content from organisations with an educational mandate.
5. linuxlinks.com/kolibri-offline-first-learning-platform/ — Linux, macOS, Windows.
6. mintlify.wiki/learningequality/kolibri/introduction — peer-to-peer synchronisation; desktop and server platforms.
7. github.com/sponsors/learningequality — 100,000+ resources, 190+ countries and territories.
8. inee.org/ar/node/8890 — "available in dozens of languages".
9. digitalpublicgoods.net/r/kolibri — Verified DPG, licence MIT, last evaluated 12.05.2024.

## Easy words
Kolibri is a big, proven free learning app used around the world. This table only lists what each one's public pages and files say,
side by side. It does not claim Vidya Open is better.
