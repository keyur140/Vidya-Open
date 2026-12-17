# Offline-first learning tools: a side-by-side of public facts (replaces `kolibri_comparison.md` of 25 Nov 2026)

Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). KP26 Research Lab, London.
Conducted independently; not an official Brunel University London project.

Compiled 2026-12-17. Facts about other tools come only from their own public pages, downloaded on that date; the address and SHA-256
of each downloaded page are listed in `runs/benchmarks/sources-20261217/pages.sha256.md` (the pages belong to their owners and are not copied here). Vidya Open facts come from this repository's run files.
Nothing here says one tool is better. Kolibri and Kiwix are mature, widely used projects; Vidya Open is a research build
whose first public version came out on 17 Dec 2026. The three tools do different jobs: Kolibri is a learning platform with a large library and
teacher tools; Kiwix is a reader for offline copies of Wikipedia and other content; Vidya Open is a single-learner lesson app.

| Topic | Kolibri (Learning Equality) | Kiwix | Vidya Open (this build, 17 Dec 2026) |
|---|---|---|---|
| What it is | "an ecosystem of open digital products and tools centered around an offline-first learning platform" [K2] | Delivers "Wikipedia, Project Gutenberg books, and other treasures entirely offline through a free, open-source reader" [W2] | Offline lesson app (installable web app) with a fact checker and a translation release gate (DECISIONS D61 to D63) |
| Latest version | 0.19.5, released 14 July 2026 [K1] | not stated on the pages read | 0.1.0, built 17 Dec 2026 (`app/version.json`); first public version |
| Code licence | MIT [K1][D1] | "open-source" [W1]; licence not stated on the pages read | GNU AGPL-3.0-only + Ethical Charter (`LICENSE`, `ETHICAL_CHARTER.md`) |
| Offline use | "designed to enable quality teaching and learning with tech but without the Internet" [K2] | "entirely offline" [W2] | 0 requests to other hosts in a measured learner session (`runs/benchmarks/privacy_integrity.json`, B1, 17 Dec 2026) |
| Platforms | Windows, Debian/Ubuntu, Raspberry Pi (server and hotspot), macOS, Python, Android app [K1][K2] | not listed on the pages read | Any modern browser; installable as an app |
| Reach | "Installed in 220+ countries and territories" [K2] | "10M+ users worldwide", "212+ countries and territories" [W1] | First public version on 17 Dec 2026; no users counted (the app does not track anyone) |
| Library | Library "contains educational materials in over 173 languages" [K2] | Wikipedia, Project Gutenberg and other content [W2] | 10,286 lessons in 70 packs; 161 lessons in each of 16 languages (2,576 translated lessons in 288 packs) (`app/packs/`) |
| Interface languages | 31 listed on the download page [K1] | "100+ supported languages" [W1] | 16 (`app/data/ui/`); each reviewed string by string by AI |
| Content checks | Content chosen from organisations "with learning design" expertise; Kolibri Studio lets curriculum experts tailor resources [K2] | Content from Wikipedia and other open sources [W2] | Each fact needs 3 independent publisher groups; maths answers checked by a second solver (2,486 of 2,486 agree) |
| Translation checks | not stated on the pages read | not stated on the pages read | Every lesson sentence and interface string reviewed by AI; 136 blind AI audits, 60 failed and fixed, all listed (`BENCHMARKS.md`); no native-speaker check yet (🟡) |
| Teacher tools and sync | Coach dashboard and reports; homework done on the Android app syncs to the classroom server [K2] | not part of the reader | Not built; progress stays on the device (encrypted) |
| Needs a server or an AI model while learning | Runs its own local server (on a computer, Raspberry Pi or the Android app) [K1][K2] | not stated on the pages read | No: the whole app runs in the browser; lessons, translations and checks are built before release, and the app makes 0 requests to other hosts (B1). No AI model runs in a data centre. An optional, experimental AI tutor (SmolLM2-1.7B, Apache-2.0 weights) is off by default; when a learner switches it on, it downloads once and then runs on the device itself (needs WebGPU; not covered by the automated tests; `app/js/tutor.js`) |
| Size of the full app | not stated on the pages read | depends on the content file chosen [W2] | 137.4 MB for the whole app with all 358 lesson packs (113.6 MB packs, 23.7 MB the rest; `app/`); the first visit downloads 274,722 bytes (`runs/perf/current.json`) |
| Speed on a cheap phone | not stated on the pages read | not stated on the pages read | First screen 5,050 ms, lesson 183 ms, 274,722 bytes on a simulated low-cost phone with a slow network (`runs/perf/current.json`) |
| Accessibility | not stated on the pages read | not stated on the pages read | axe-core 4.14.0: 44 screens, 0 violations (`runs/a11y_audit/results.json`) |
| Digital Public Good | Verified DPG since 22 Apr 2022, last evaluated 28 Jul 2026, licence MIT [D1] | no DPG page found on 17 Dec 2026 | Not assessed |

"not stated on the pages read" means only that: the fact may exist elsewhere.

Sources (downloaded 2026-12-17):
- [K1] https://learningequality.org/download/ (version, release date, platforms, interface languages, MIT licence)
- [K2] https://learningequality.org/kolibri/ (offline-first, 220+ countries, 173 languages, coach tools, sync, Studio)
- [W1] https://kiwix.org/en/ (10M+ users, 212+ countries and territories, 100+ languages, open-source)
- [W2] https://kiwix.org/en/about/ (offline reader for Wikipedia and Project Gutenberg)
- [D1] https://www.digitalpublicgoods.net/r/kolibri (Verified DPG, MIT, last evaluated 28.07.2026)

## Easy words
This table puts three tools that work without the internet side by side. Each line about another tool is copied from that
tool's own website, and a copy of the page is kept. Kolibri and Kiwix are big, well-known projects used in many countries;
Vidya Open is a small research app whose first public version came out on 17 Dec 2026. The table does not say which one is better, because
they do different jobs.
