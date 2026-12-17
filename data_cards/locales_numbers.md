# Data card: how each language writes numbers, `app/data/locales.json` (decision D31)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

In Gujarati, 123 is written ૧૨૩; in Hindi १२३; in Arabic ١٢٣. Some languages also group digits differently (in India,
1,234,567 is written 12,34,567). This file tells the app how to write and read numbers in each language, so a learner sees
numbers the way their school writes them, and can type an answer either way.

| | |
|---|---|
| Source | Unicode CLDR 48.2.0 (cldr-numbers-full, cldr-core), licence Unicode-3.0 |
| Built by | `vidya/locale_base.py` (from the published CLDR packages; nothing typed by hand) |
| Languages with number data | 884 |
| Digit sets included | 22 |
| Languages offered their own digits by default | 49 (`arb, asm, ben, bgc, bgn, bho, bod, brx, ccp, ckb, div, doi, dzo, gom, guj, hin, hnj, jav, kan, kas, khm, lao, lrc, mai, mal, mar, mni, mww, mya, mzn, npi, nqo, ory, pan, pbt, pes, prs, raj, san, sat, sdh, snd, tam, tel, tha, uig, urd, vai, xnr`) |
| Checks run | 644,283 (2,366 real maths answers formatted and read back in every language) |
| Failures | 0 |
| Differences from the browser's own number formatter | 1 (recorded in `runs/numbers/results.json`) |
| Learner control | Settings: "Numbers" lets anyone switch between their own digits and 123 |
| Known limits | A digit set is offered only when its name matches the language's own script, so a Latin-script language is never offered another script's digits. Words for numbers ("twenty-three") are not translated here; only digits and grouping |

## Where it is used

The interface translator formats every number inside text and inside pictures (SVG), skipping code, input boxes and the
calculator. Typed answers are read in any script's digits (fix F5), so a learner may answer ૧૯ or 19.
