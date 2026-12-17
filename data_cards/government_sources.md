# Data card: open government sources used by the fact checker (decision D33)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

To check a fact, Vidya Open asks many unrelated publishers. This card lists the government sources added in Phase 3.
All sites of one country count as ONE voice ("family"), so a country cannot confirm itself three times. We only read
sites that have an open licence and that allow our reader in their robots.txt file. Sites that block AI crawlers are
left out, even when their content is free to read.

| Publisher | Family | Licence | Pages kept | Licence checked |
|---|---|---|---|---|
| European Commission (Learning Corner) | European Union | CC BY 4.0 (Commission Decision 2011/833/EU) | 363 | 2026-11-15 |
| Met Office (UK) | UK public sector | Open Government Licence v3.0 | 143 | 2026-11-15 |
| NHS (England) | UK public sector | Open Government Licence v3.0 | 1763 | 2026-11-15 |
| Oak National Academy (UK Department for Education arm's-length body) | UK public sector | Open Government Licence v3.0 | 11030 | 2026-11-15 |
| Centers for Disease Control and Prevention | US Government | US federal government work, public domain | 911 | 2026-11-15 |
| Consumer Financial Protection Bureau | US Government | US federal government work, public domain | 800 | 2026-11-15 |
| U.S. Energy Information Administration (Energy Kids) | US Government | US federal government work, public domain | 210 | 2026-11-15 |
| NASA (science.nasa.gov) | US Government | US federal government work, public domain (NASA media guidelines) | 1500 | 2026-11-15 |
| U.S. National Park Service | US Government | US federal government work, public domain (unless marked) | 595 | 2026-11-15 |
| U.S. Geological Survey | US Government | US federal government work, public domain | 536 | 2026-11-15 |

Pages are found through each site's own sitemap, read slowly (a pause between pages), with the honest name
"VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)". The page snapshots themselves
are not shipped in the zip (size); each has a SHA-256 in the manifest so anyone can rebuild and compare.

## Left out, and why

| Site | Reason |
|---|---|
| bom.gov.au | refuses our crawler (HTTP 403) |
| ck12.org | refuses our crawler (HTTP 403) |
| gov.ie | refuses our crawler (HTTP 403) |
| healthdirect.gov.au, csiro.au, moneysmart.gov.au, sorted.org.nz | licence page not found; not used until checked |
| hse.ie | robots.txt blocks AI crawlers (GPTBot, ClaudeBot, CCBot) |
| ipcc.ch | refuses our crawler (HTTP 403) |
| ncert.nic.in | free to read but not openly licensed |
| nhm.ac.uk | robots.txt blocks AI crawlers |
| noaa.gov/education | refuses our crawler (HTTP 403) |
| parliament.uk | refuses our crawler (HTTP 403) |
| sciencelearn.org.nz | robots.txt blocks AI crawlers |
| siyavula.com | licence CC BY-ND (no adaptations) |
| teara.govt.nz | refuses our crawler (HTTP 403) |
| unesco.org | robots.txt blocks AI crawlers (GPTBot, ClaudeBot, CCBot) |
| vikaspedia.in | no open licence found |
| who.int | robots.txt blocks AI crawlers (CCBot, AIBOT and others) |
