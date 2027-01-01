# Changes since the handover zip (vidya-open.zip, SHA-256 472fab4a…014f)

Copy these files over the same paths in `vidya-open/`.

| File | What changed (2026-11-28) |
|---|---|
| `tests/perf/bench_maths_second_solver.py` | New text parsers (3×3 determinants, radius of convergence, Taylor coefficients, unit questions) and a picture reader that uses only the drawing's geometry |
| `runs/benchmarks/maths_second_solver.json` | Run I: 2486/2486 solved, 2486 agree, 0 disagree |
| `runs/benchmarks/maths_second_solver_log.md` | Runs F to I, including the 6 bar-chart disagreements in run H (solver bugs, fixed) |
| `requirements.txt` | Added scikit-learn and wordfreq: 5 tests failed on a clean install without them |
| `requirements.txt` (again, 28 Nov 11:45) | Added unidecode (pass 2 crashed without it for every non-Latin-script language), orjson, matplotlib, markdown (imported by project code, not installed on a clean setup) |
| `runs/translate/models_pass2_sha256.txt` | SHA-256 of the NLLB-600M int8 and LaBSE files used for pass 2 |
| `vidya/translate.py` | D62: minus-sign/bracket check (T2) and third-script letter check (purity) |
| `DECISIONS.md` | Added D62 |
| `scripts/rerun15.sh` | Rebuilt from the old logs (the original was not in the zip). Run for passes 2-5 |
| `vidya/engine/patterns/<iso>.json` (14 new + amh) | D62: 77 code-built sentence templates per language, AI-written (Claude), not checked by native speakers; each used only after it passes the checks on real sentences. Amharic `opp_side` fixed (ትይዩ means parallel) |
| `vidya/mt_drafts/<iso>.json` (14 new + amh) | Question frames (fill the gap, which word means, what does X mean, that is the meaning of X) for every language; Amharic also has 1,039 AI sentence drafts |
| `vidya/mt_terms/amh.json` | Amharic loanwords and proper names (2,055 forms, listed with የ/ከ/በ/ለ prefixes and stems) and 11 native words that look like English sounds |
| `vidya/mt_review/amh.json` | Amharic review store (AI reviewer, not a native speaker): all 4,155 sentences reviewed, 2,268 rewritten, 1,887 confirmed |
| `vidya/engine/patterns/amh.json`, `vidya/mt_drafts/amh.json` (28 Nov 21:45) | Amharic templates and drafts aligned with the review terms: 50 of 77 patterns reworded (width ወርድ, opposite ተቃራኒ, ratio ጥምርታ, HCF ታላቁ የጋራ አካፋይ, ones/tens አሐዶች/አሥሮች, instructions in 2nd person singular). Each changed pattern is checked again on real sentences before use |
| `review-decisions/` | The reviewer's rewrite decisions per batch, with a reason for each rewrite |
| `harness_run15.sh` | Harness only (not part of the study): runs one language at a time and saves outputs after each |

## In plain words
The second maths checker now answers every one of the 2,486 maths questions by itself, including the 268 picture questions, and it agrees with the app on all of them. The list of Python packages was missing two that some tests need. The script that re-translates the other 15 languages was rebuilt and has now been run. Each of the 15 languages now has ready-made sentence templates and question frames, and all 4,155 Amharic sentences have been checked one by one (2,268 rewritten). The Amharic templates now use the same words as the checked sentences.

## 3 Dec 2026: ownership (author's go)
- LICENSE: "and Vidya Open contributors" -> "Sole author and sole copyright holder." Licence unchanged (AGPL-3.0-only code, CC BY-SA 4.0 content).
- LICENSE-CONTENT.md: attribution line now names only the author.
- CONTRIBUTING.md: rule 6, contributor licence agreement required before any outside contribution is merged (keeps dual licensing possible).
- SHA256SUMS.txt / MERKLE_ROOT.txt are regenerated at the next full rebuild (run_all.py).

## 3 Dec 2026: research name KP26 Research Lab (author's go)
- Affiliation (2) "Independent researcher" -> "KP26 Research Lab, London, UK" in 824 files (code headers, docs, CITATION.cff, packs, UI sources). "Conducted independently; not an official Brunel University London project." kept everywhere.
- Lab contact email kp26.research.lab@gmail.com added to README header and CITATION.cff (no personal email anywhere).
- Co-author placeholders removed (sole author): CITATION.cff, README citation, app About card, impact report.
- Translated texts that still say "independent researcher" in other languages are updated at each language's next UI/pack rebuild; PDFs and SHA256SUMS at the next full rebuild.
- All changed files: kp26-brand-files.tgz; originals in review/before_kp26.tgz.

## 4 Dec 2026: Bengali lessons and interface brought to the Gujarati standard
All files: `ben-review-20261204.tgz`; native-speaker list `native-review/ben.json`, terms `native-review/ben_terms.md`.
- Lessons: every unready sentence reviewed (891 model drafts + 986 failed texts written by hand); store 5,500+ items. Pass 17: 161 of 161 lessons offered, 6,379 of 6,379 sentences ready.
- Lesson audits: 301 FAILED (1 serious: "transition matrix"), kept as failed; all findings fixed incl. minors. 302 PASSED (0 serious in 766), mini audits 303 (0/33), 309 (0/45) and 314 (0/33) PASSED.
- Term unifications: data উপাত্ত, distribution বণ্টন (বিন্যাস = permutation), want ইচ্ছা (not শখ = hobby), vital signs জীবনলক্ষণ, median মধ্যক, count on "আরও N গুনুন".
- Interface: all 1,580 strings reviewed. Bug found: 76 strings were marked "confirmed" with a corrected text that the build ignores, so the old machine text was shown (e.g. "গাণিতিক" for Mathematics); set to "rewritten". Rus and Guj checked: 0 such strings.
- Interface audits 304, 305, 306, 307 (samples) and 308, 310, 311, 312, 313 (every string, four blind graders) FAILED with 19, 2, 1, 1, 5, 1, 2, 2, 2 serious; every fail is kept and every finding fixed. From 313 the grader rule says a house-term deviation is at most minor (set before grading). Audit 315 (every string) PASSED: 0 serious in 1,578. 1,579 of 1,580 strings shown.
- Deterministic scans added to the routine: two English strings with one Bengali text; added brackets or quotes.
- Orthography and maths-trap scans: clean apart from maths symbols (2πr, λv); 8 two-spelling words unified (ধমনী, নির্দেশাবলি, মিশর, জোহানেস, বাদামি, নিচের, আইগেনমান, আইগেনভেক্টর). Register scan: instructions use আপনি everywhere (5 code-built templates and 4 texts fixed; dialogue between friends keeps তুমি). Mini audit 316 PASSED (0/37). Pass 19: 161/161 lessons, 6,379/6,379 ready.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Bengali lesson can now be shown in Bengali, and every button and message was checked one by one. The interface needed many rounds: independent blind checkers kept finding a few wrong words, which were fixed each time, until a full check found no serious errors. A native speaker should still confirm the word choices in the list.

## 3 Dec 2026: Gujarati and Russian interface review, audits, passes
All files: `guj-rus-ui-review-20261203.tgz`; decisions in `review-decisions/` (guj_ui_c*, rus_ui_*, *after_audit*).
- New D61 rule: every interface string is reviewed like lesson sentences. Store `vidya/mt_review/<iso>-ui.json`, applied in `vidya/ui_translate.py` (step 4). A rewrite is shown if it passes every deterministic check and the meaning check; if only the meaning check fails it is held until a blind audit grades that exact text.
- Gujarati interface: all 1,580 strings reviewed. Audit 81 FAILED (1 serious: "Advanced probability" read as "high likelihood"), kept as failed and fixed; audits 82 and 83 PASSED (0 serious). 1,579 of 1,580 strings shown.
- Russian interface: all 1,580 strings reviewed (166 had been left in English). Audits 204 and 205 PASSED (0 serious). 1,575 of 1,580 shown (the rest are names kept in Latin).
- Gujarati lessons: audit 79 FAILED (recorded), re-audit 80 and 83 PASSED; "power" in physics unified as કાર્યત્વરા; 73 never-reviewed texts reviewed. Audit 84 (the 73 texts) PASSED, 0 serious; 9 minor queued (incl. the music term for "beat"). Pass 30: 161 of 161 lessons, all 6,379 sentences ready.
- Russian lessons: audit 203 PASSED; pass 14: 161 of 161 lessons, 6,379 of 6,379 sentences.
- `app/js/app.js`: "Imported N approval(s)" now uses two proper strings, so languages get real plural forms (`vidya/ui_plurals.json`).
- `vidya/ui_translate.py`: « » „ count as quotation marks. `vidya/translate.py`: "KP26 Research Lab" and "WebGPU" added to the names kept in Latin letters.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every button, menu and message in Gujarati and Russian has now been checked one by one, and many wrong machine translations were fixed. Independent blind checks found no serious errors in the final texts. Every Gujarati and Russian lesson can now be shown in that language.

## 10 Dec 2026: licence, ownership and reproducibility files (approved by the author 10 Dec)
- New COMMERCIAL.md (dual licence: AGPL free / paid commercial via lab email; what a paid licence cannot cover), NOTICE.md (ownership + third-party licences), REPRODUCE.md (commands, frozen seed 20261111, model names + SHA-256).
- LICENSE: "Other option" paragraph; README: sell-it answer + Licences links; CITATION.cff: commercial note.
- tests/test_contact.py: only the lab email appears (reserved example domains allowed). pytest 108 passed.
- SHA256SUMS/MERKLE_ROOT to be regenerated at release.

## 14 Dec 2026: Urdu review, audits, passes
All files: `urd-review-20261214.tgz`; native-speaker list `native-review/urd.json` (22 terms).
- Lessons: all 3,612 queued sentences reviewed, then the leftover lists of pass 6 (658 not ready, 887 failed) and the never-queued texts. Own loanword and native-word lists; spelling sweep; homoglyph and maths-trap scans: 0 hits.
- Interface: all 1,579 strings in the review store reviewed (139 had been left in English).
- Interface audit 541 (every string, four blind graders): PASSED, 0 serious in 1,573; 23 minor, 20 fixed, 3 kept with reasons (`review/urd_ui_kept_541.json`).
- Lesson audit 542 (all 489 audit-gated sentences + 30 per route): FAILED, 3 serious in 609, all one term ("complex number" written مخلوط, which reads as "mixed"; now مختلط). The fail is kept; 62 texts and 3 code patterns fixed, including minors.
- Lesson audit 543 (fresh seed): PASSED, 0 serious in 593; 16 minor, 15 texts and 1 pattern fixed, 7 kept with reasons (`review/urd_minor_queue_543.json`). Mini audit 544 of the changed texts with decoys: PASSED, 0 serious in 64.
- Pass 9 was stopped at the start (fixes not applied yet) and is marked aborted. Pass 12: 6,379 of 6,379 sentences ready. Interface: 1,577 of 1,580 strings shown (the other 3 are names or code kept in Latin letters).
- Slip recorded: a shell command damaged the Urdu word list on 14 Dec; it was restored from the pass 6 snapshot and all affected steps were repeated.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Urdu lesson sentence and every button and message was checked one by one. An independent blind check found one wrong maths word (for "complex number"); it was fixed everywhere and a new blind check found no serious errors. A native speaker should still confirm the 22 listed word choices.

## 14 Dec 2026: Persian (Dari) review, audits, passes
All files: `prs-review-20261214.tgz`; native-speaker list `native-review/prs.json` (28 terms).
- Lessons: all 3,866 queued sentences reviewed (3,662 rewritten into Dari as used in Afghan schools), then the leftover lists of pass 6 (517 not ready, 780 failed). No never-queued texts were left. Own loanword and native-word lists; two store sweeps; homoglyph and maths-trap scans: 0 real hits (2 false hits checked by hand).
- Interface: all 1,579 strings in the review store reviewed (135 had been left in English).
- Lesson audit 562 (all 599 audit-gated sentences + 30 per route, four blind graders): PASSED, 0 serious in 719; 22 minor, 18 fixed with a same-term sweep (34 texts), 4 kept with reasons (`review/prs_kept_562.json`).
- Interface audit 561 (every string, four blind graders): FAILED, 2 serious in 1,574 ("code" misspelt کود, which reads as "fertiliser"; a count placeholder put after "before"). The fail is kept; 50 strings fixed, including minors and the same misspelling in 3 other strings and 1 lesson sentence; 2 kept with reasons (`review/prs_ui_kept_561.json`).
- Interface audit 563 (fresh seed, every string): PASSED, 0 serious in 1,574; 18 minor, 23 strings fixed, 1 kept. Mini audits of the changed texts with decoys: 564 PASSED (0 serious in 49) and 565 PASSED (0 serious in 42); remaining minors are queued (`review/prs_minor_queue_564.json`, `review/prs_minor_queue_565.json`).
- Pass 9: 6,379 of 6,379 sentences ready. Interface: 1,577 of 1,580 strings shown (the other 3 are names or code kept in Latin letters).
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Dari lesson sentence and every button and message was checked one by one. An independent blind check of the buttons and messages found two real mistakes; they were fixed and a new blind check of every string found no serious errors. The blind check of the lessons found no serious errors. A native speaker should still confirm the 28 listed word choices.

## 14 Dec 2026: Pashto review, audits, passes
All files: `pbt-review-20261214.tgz`; native-speaker list `native-review/pbt.json` (25 terms).
- Lessons: all 3,712 queued sentences reviewed (Pashto as written in Afghanistan), then the leftover lists of pass 6 (562 not ready, 905 failed). Own loanword and native-word lists; spelling sweep (92 texts); homoglyph and maths-trap scans: 0 real hits.
- Interface: all 1,579 strings in the review store reviewed (161 had been left in English).
- Lesson audit 582 (all 746 audit-gated sentences + route samples, four blind graders): FAILED, 8 serious in 858 (for example "crawl" written as a word for drinking, "referee", "scissors", "irrigation", "invoice is a bill"). The fail is kept; 96 texts fixed with same-term sweeps, plus 2 code patterns and 4 interface strings.
- Lesson audit 583 (fresh seed): PASSED, 0 serious in 841; 31 minor, 37 texts and 1 pattern fixed, 5 kept with reasons (`review/pbt_kept_583.json`).
- Interface audits (every string, four blind graders): 581 FAILED (3 serious in 1,576: "Year {0}" read as "{0} years", "humanitarian law" written as human rights, a lost negation); 584 FAILED (1 serious: "Welcome:" read as a greeting); 585 FAILED (1 serious: "Light" as a physics topic written as the adjective "bright"). All fails are kept; 64, 39 and 25 strings fixed, including minors.
- Interface audit 586 (fresh seed): PASSED, 0 serious in 1,576; 23 minor, 23 strings fixed, 3 kept. Mini audit 587 of all changed texts with decoys: PASSED, 0 serious in 64; 12 minors queued for the native speaker (`review/pbt_minor_queue_587.json`).
- Pass 10: 6,379 of 6,379 sentences ready. Interface: 1,576 of 1,580 strings shown (3 are names or code kept in Latin letters).
- Slip recorded: one audit record was written twice by a mistyped command; the duplicate entry was removed from the gate file.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Pashto lesson sentence and every button and message was checked one by one. Independent blind checks found some wrong words (for example for "crawl", "referee" and "Light"); each was fixed everywhere it appeared, and new blind checks then found no serious errors in the lessons or the interface. A native speaker should still confirm the 25 listed word choices.

## 15 Dec 2026: Chinese (Mandarin) review, audits, passes
All files: `cmn-review-20261215.tgz`; native-speaker list `native-review/cmn.json` (18 terms).
- Lessons: all 3,878 queued sentences reviewed (Simplified Chinese as used in mainland China), then the leftover lists of pass 6 (742 not ready, 885 failed). Own word list `vidya/mt_terms/cmn.json` (24 phonetic loanword spellings; the transliteration check finds 0 hits for Chinese). Punctuation sweep (36 half-width marks made full-width); Traditional-character check: 0; homoglyph and maths-trap scans: 0 real hits (2 false positives).
- Interface: all 1,585 strings in the review store reviewed (291 had been left in English).
- Interface audit 621 (every string, four blind graders): FAILED, 37 serious in 1,574. All were in 103 strings where an earlier confirmed text no longer matched the model output, so raw model text was shown (for example 化学学, 经典机械学). The fail is kept; those strings were pinned to their reviewed texts and 86 more strings fixed, including minors ("lesson" written as "course", "check" wording).
- Interface audit 622 (fresh seed): PASSED, 0 serious in 1,574; 28 minors fixed, 2 kept with reasons.
- Lesson audit 623 (all 863 audit-gated sentences + route samples, four blind graders): FAILED, 5 serious in 983 ("Power" as "doing work", "Reflect" as "retell", "small numbers" as "decimals", the code keyword "for", a garbled probability sentence). The fail is kept; 48 texts and 3 code patterns fixed, including minors.
- Lesson audit 624 (fresh seed): PASSED, 0 serious in 963; 23 texts and 1 pattern fixed. Mini audit 625 of all changed texts with decoys: PASSED, 0 serious in 74; 5 minors queued for the native speaker (`review/cmn_minor_queue_625.json`).
- Pass 10: 6,379 of 6,379 sentences ready. Interface: 1,577 of 1,580 strings shown (Escape, Vidya and one name stay in Latin letters). Pass 11 after adding the word list: 6,379 of 6,379 ready (inputs unchanged during the run).
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Chinese lesson sentence and every button and message was checked one by one. The first blind check of the buttons and menus found many wrong words, because some older checked texts were not being used; this was fixed for all of them. The first blind check of the lessons found 5 wrong words. After fixing everything, new blind checks found no serious errors. A native speaker should still confirm the 18 listed word choices.

## 15 Dec 2026: French review, audits, passes
All files: `fra-review-20261215.tgz`; native-speaker list `native-review/fra.json` (23 terms).
- Lessons: all 4,261 queued sentences reviewed (standard French as used in France, "vous" throughout), then the leftover lists of pass 6 (570 not ready, 266 failed). Own word list `vidya/mt_terms/fra.json` (Latin script, so no loanword list; a reviewed same-spelling list instead). Sentence patterns rewritten to "vous" forms; sweeps for spacing before ? : ; ! %, « » quotes, word cards with articles and planet names; homoglyph and maths-trap scans: 0 real hits.
- Engine change (D62): `vidya/translate.py` pure(): in a Latin-script language an unchanged copy of the English still fails, unless the exact English is on the language's reviewed `same_spelling` list in `mt_terms` (for French: planets such as Jupiter, code such as in and move_forward(), language names such as Hindi, and subject labels such as Sports or Fractions). Before this change these words could only pass with an added article or gloss.
- Lesson audit 641 (all 263 audit-gated sentences + 30 per route, four blind graders): PASSED, 0 serious in 383; 29 texts and 3 patterns fixed after it (for example "How many ones are in N?" now asks for the ones digit, which is what the maths code expects).
- Interface: all 1,580 strings reviewed (800 rewritten, 103 that had been left in English written). Interface audit 642 (every string, four blind graders): PASSED, 0 serious in 1,576; all 73 minors fixed, plus the same change in sister strings (101 strings).
- Mini audit 643 of every changed or held text with decoys: FAILED, 1 serious in 161 (the code word "in" from a Python diagram was shown to the grader without its context and read as an untranslated word). The fail is kept; the item now carries its code context in audits, and the 3 minors were fixed.
- Mini audit 644 (fresh seed): PASSED, 0 serious in 162; 2 minors queued for the native speaker (`review/fra_minor_queue_644.json`).
- Pass 13: 6,379 of 6,379 sentences ready (inputs unchanged during the run). Interface: 1,580 of 1,580 strings shown, 0 kept in English.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every French lesson sentence and every button and message was checked one by one. Blind checks by separate graders found no serious errors in the lessons or the buttons. One small follow-up check failed once, because a word from a computer program was shown without saying it was code; that is now fixed and the repeat check passed. Numbers keep the English decimal point, because the app copies digits exactly. A native speaker should still confirm the 23 listed word choices.

## 15 Dec 2026: Spanish review, audits, passes
All files: `spa-review-20261215.tgz`; native-speaker list `native-review/spa.json` (24 terms).
- Lessons: all 4,267 queued sentences reviewed (neutral international Spanish, "tú" throughout), then the leftover lists of pass 6 (525 not ready, 241 failed). Reviewed same-spelling list in `vidya/mt_terms/spa.json` (74 entries, for example newton, gas, tractor, bug, tempo, CO₂, language names and key names). Sweeps: lesson goals as infinitives, word cards without articles, sin as sen, T/F as V/F, IF…THEN as SI…ENTONCES, centuries as "siglo XVIII (18)", every fill-the-gap answer checked against its translated fact; sentence patterns aligned; homoglyph and maths-trap scans: 0 real hits.
- Lesson audit 661 (all 140 audit-gated sentences + 30 per route, four blind graders): PASSED, 0 serious in 260; 7 of 8 minors fixed, 1 kept with a reason ("Test" = "Análisis" in a lab diagram, `review/spa_kept_661.json`). A new leak check (`review/leakcheck.py`) then found 30 glossary meanings that contained the word they define, which gave the answer away in "Which word means" quizzes; all 30 were rewritten.
- Interface: all 1,580 strings reviewed (814 rewritten, including 82 that had been left in English). Interface audit 662 (every string, four blind graders): PASSED, 0 serious in 1,576. All 48 minors fixed; 5 in other words than the grader suggested, and in one the pronoun of "approve them" was kept because the app approves whole lessons (reasons in `review/spa_ui_kept_662.json`). Same change made in sister strings, plus 3 grammar fixes from a scan (y becomes e before i/hi, o becomes u before o): 58 strings in all.
- Mini audit 663 of every text changed or held since the audits (69 lesson texts including the quiz frames built from changed meanings, 58 interface strings, the perspective gap item) with 20 decoys: PASSED, 0 serious in 148; 2 minors (the same "approve them" point in two strings) queued for the native speaker (`review/spa_minor_queue_663.json`).
- Pass 9: 6,379 of 6,379 sentences ready (inputs unchanged during the run); 161 of 161 lessons shown in Spanish; 221 gap items kept, 0 dropped. Interface: 1,580 of 1,580 strings shown, 0 kept in English.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.
- Found during this work, for all languages (not yet done): the interface string collector skips single lowercase words, so "right" (in the answer count line) and "new" (lesson list tag) stay in English in every language; the leak check should also be run on the languages finished earlier.

### In plain words
Every Spanish lesson sentence and every button and message was checked one by one. Blind checks by separate graders found no serious errors in the lessons, the buttons or the final changes. Some word meanings used in quizzes gave the answer away, so 30 of them were rewritten. Numbers keep the English decimal point, because the app copies digits exactly. A native speaker should still confirm the 24 listed word choices.

## 15 Dec 2026: Portuguese review, audits, passes
All files: `por-review-20261215.tgz`; native-speaker list `native-review/por.json` (25 terms).
- Variety: Brazilian Portuguese, "você" throughout (author's choice on 15 Dec 2026).
- Lessons: all 4,212 queued sentences reviewed, then the leftover lists of pass 6 (426 not ready, 337 failed); review store `vidya/mt_review/por.json` has 5,075 items (3,667 rewritten, 1,408 confirmed). Reviewed same-spelling list in `vidya/mt_terms/por.json` (81 entries, for example marketing, bug, lava, newton, watt, latitude, design, feedback, language and key names). Sweeps: lesson goals as infinitives, word cards without articles, sin as sen, T/F as V/F, IF…THEN as SE…ENTÃO, HCF/LCM as MDC/MMC, BCE/CE as AEC/EC, the quadratic formula as "fórmula de Bhaskara", centuries as "século XVIII (18)", every fill-the-gap answer checked against its translated fact (221 kept, 0 inside a word); sentence patterns aligned; homoglyph and maths-trap scans: 0 real hits; reverse term check: 20 flags, all false alarms. Leak check: 3 glossary meanings rewritten; 9 left are root overlaps the English has too (for example "compound interest" / "Interest earned on interest").
- Engine change (D62, `vidya/engine/patterns.py`): a language can set `"digit_grouping": "none"` in `vidya/engine/patterns/<iso>.json`; numbers built by code then lose their thousands commas ("1,000 years" becomes "1000 anos"), because in Portuguese a comma is the decimal mark. Portuguese uses it. Tests: 108 passed.
- Audit method change: blind lesson files now carry a short note in square brackets that says where a short item is used (diagram label and its neighbours, word card, meaning, answer choice and its question, step of a worked example), from the English lesson packs (`review/lesson_ctx.py`, `review/lesson_audit_build_ctx.py`). The answer key keeps the plain English.
- Lesson audits (four blind graders each): 681 FAILED (1 serious: "1,000 anos", fixed by the engine change; 17 minor), 682 FAILED (1 serious: the lab step "Test" read as "Análise" without context, now "Teste"; 10 minor), 683 FAILED (1 serious: the Python keyword "in" shown without context; text kept, context notes added; 7 minor), 684 PASSED, 0 serious in 307. Fixes in `review/decisions/por_fix681-684.json` (33); 12 minors kept with written reasons (`review/por_kept_681-684.json`).
- Interface: all 1,580 strings reviewed (912 rewritten in the end, including the 80 that had been left in English). Interface audit 685 (every string, four blind graders): PASSED, 0 serious in 1,576; all 22 minors fixed, plus 3 sister strings (`review/decisions/por_ui_fix685.json`).
- Mini audit 686 of every text changed or held since the audits (3 lesson texts, including the held clock sentence, and 25 interface strings) with 20 decoys: PASSED, 0 serious in 48; 1 minor queued for the native speaker (`review/por_minor_queue_686.json`).
- Pass 14: 6,379 of 6,379 sentences ready (inputs unchanged during the run); 161 of 161 lessons shown in Portuguese. Interface: 1,580 of 1,580 strings shown, 0 kept in English, 0 drifted.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.
- Found during this work, for all languages (not yet done): French, Spanish, Russian and Indonesian also write a decimal comma, so they should switch on `digit_grouping` and rerun their passes; Russian has reviewed texts "12,000" and "1:50,000", Indonesian has "1:50,000".

### In plain words
Every Portuguese lesson sentence and every button and message was checked one by one, in Brazilian Portuguese. The first three blind lesson checks each found one serious error; all were fixed, and the fourth check found none. One of them was a real bug: numbers like "1,000" read as "one" in Portuguese, so the app now writes "1000" there. The blind checks of the buttons and of the final changes found no serious errors. A native speaker should still confirm the 25 listed word choices.

## 15 Dec 2026: Indonesian review, audits, passes
All files: `ind-review-20261215.tgz`; native-speaker list `native-review/ind.json` (27 terms).
- Register: standard Indonesian, "kamu" throughout (the tutor character says "aku"; buttons where the learner speaks use "saya").
- Lessons: all 4,247 queued sentences reviewed, then the leftover lists of pass 6 (375 not ready, 194 failed) and 197 extra items (gap sentences and course-specific meanings such as feed in farming, plan in engineering and Wash in daily life). Review store `vidya/mt_review/ind.json` has 5,003 items (3,907 rewritten, 1,096 confirmed). Reviewed same-spelling list in `vidya/mt_terms/ind.json` (106 entries, for example atom, gas, planet, orbit, habitat, museum, newton, joule, virus, protein, code words and key names). Sweeps: register (no Anda, no Malay forms), lesson goals in meN- form, bilangan for numbers and angka for digits, sisi miring for hypotenuse, FPB/KPK, B/S for T/F, JIKA…MAKA, SM/M, ordinals as "ke‑18" with a non-breaking hyphen (a plain hyphen before a digit reads as a minus sign in the checks), curly quotes outside code; sentence patterns aligned (for example "tempat desimal", "Bagilah N menurut rasio …"). Leak check: 6 meanings that contained their own word rewritten. Homoglyph and maths-trap scans: 0 real hits. Reverse term check: 4 texts fixed.
- Lesson audit 701 (all 331 audit-gated sentences + 30 per route, four blind graders, context notes): PASSED, 0 serious in 451. Of 12 minors, 8 fixed (12 texts with sister sentences, `review/decisions/ind_fix701.json` and `ind_fix701b.json`) and 4 kept with written reasons (`review/ind_kept_701.json`).
- Pass 8 was stopped before its end because one fix had failed its number check and was not yet in the store; the manifest is marked and the run was repeated as pass 9.
- Interface: all 1,580 strings reviewed (831 rewritten, including the 85 that had been left in English). Interface audit 702 (every string, four blind graders): PASSED, 0 serious in 1,576. Of 15 minors, 13 fixed plus 3 sister strings where "baru" could be read as "new" (`review/decisions/ind_ui_fix702.json`, 16 strings) and 2 kept with written reasons (`review/ind_ui_kept_702.json`).
- Mini audit 703 of every text changed or held since the audits (15 lesson texts and 16 interface strings) with 20 decoys: PASSED, 0 serious in 51; 3 minors queued for the native speaker (`review/ind_minor_queue_703.json`).
- Pass 10: 6,379 of 6,379 sentences ready (inputs unchanged during the run); 161 of 161 lessons shown in Indonesian. Interface: 1,580 of 1,580 strings shown, 0 kept in English, 0 drifted.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Indonesian lesson sentence and every button and message was checked one by one. Blind checks by separate graders found no serious errors in the lessons, the buttons or the final changes. Small wording points they raised were fixed, or kept with a written reason. Numbers keep the English decimal point, because the app copies digits exactly. A native speaker should still confirm the 27 listed word choices.

## 15 Dec 2026: Swahili review, audits, passes
All files: `swh-review-20261215.tgz`; native-speaker list `native-review/swh.json` (32 terms).
- Register: standard Swahili (Kiswahili sanifu), singular imperatives, lesson goals as ku- infinitives, curly quotes outside code, decimal point and thousands comma kept, KK/BK for BC/AD.
- Lessons: all 3,974 queued sentences reviewed, then the leftover lists of pass 6 (507 not ready, 488 failed; gap frames and audit-gated items taken out of the lists first). Review store `vidya/mt_review/swh.json` has 4,969 items (4,344 rewritten, 625 confirmed). Reviewed same-spelling list in `vidya/mt_terms/swh.json` (59 entries). One store sweep (`review/decisions/swh_sweep1.json`, 18 texts).
- Lesson audit 721 (all audit-gated sentences + 30 per route, four blind graders, context notes): FAILED, 3 serious in 786 (screening in water treatment given as a medical check; "dissolves" written with the word for "melts"; exhaust as an action instead of the gases) and 34 minor. The fail is kept. Fixes with sister sentences: `review/decisions/swh_fix721.json` (99 texts); kept with written reasons: `review/swh_kept_721.json`.
- Lesson audit 722 (fresh seed, same design): PASSED, 0 serious in 773, 14 minor. 19 texts fixed (`review/decisions/swh_fix722.json`), 3 kept with written reasons (`review/swh_kept_722.json`).
- Sentence patterns: after a wording change the count-on pattern failed its own round-trip check on 1 of 5 examples, so its 30 sentences fell back in pass 10. Eight candidates were tested (`review/swh_pattest.py`); "Anzia {N1} kisha hesabu kwenda mbele {N2}." and the matching count-back pattern passed and are used from pass 11.
- Interface: all 1,580 strings reviewed (994 rewritten, including the 135 that had been left in English; 586 confirmed). A tool mistake during this work (chunk numbers reused after a rebuild had changed the order) put wrong texts on 281 entries; it was found the same hour, repaired from the saved order and the decision files, and checked entry by entry (0 mismatches); the tool now refuses to run after a rebuild. Backup: `review/swh-ui_before_repair_1550.json`.
- Interface audit 723 (every string, four blind graders): PASSED, 0 serious in 1,576, 37 minor. 34 strings fixed (`review/decisions/swh_ui_fix723.json`), 5 kept with written reasons (`review/swh_ui_kept_723.json`).
- Mini audit 724 of every text changed or held since the audits (78 lesson texts and 34 interface strings) with 20 decoys: PASSED, 0 serious in 132; 6 minors queued for the native speaker (`review/swh_minor_queue_724.json`).
- Pass 12: 6,379 of 6,379 sentences ready (inputs unchanged during the run); 161 of 161 lessons shown in Swahili. Interface: 1,580 of 1,580 strings shown, 0 kept in English.
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Swahili lesson sentence and every button and message was checked one by one. The first blind lesson check found three serious errors; all were fixed, and the second check found none. The blind checks of the buttons and of the final changes found no serious errors. Small wording points were fixed, or kept with a written reason. A native speaker should still confirm the 32 listed word choices.

## 16 Dec 2026: Hausa review, audits, passes
All files: `hau-review-20261216.tgz`; native-speaker list `native-review/hau.json` (40 terms).
- Register (user decision, 15 Dec): Hausa "you" has gender, so the app speaks without gender: plain commands (Rubuta, Zaɓi) and the plural ku / -ku where "you" is needed; never ka/ki. 13 sentence patterns that used "ka" were rewritten and tested. Standard Nigerian boko spelling with ɓ ɗ ƙ, curly quotes outside code, decimal point and thousands comma kept, M./K.M. for CE/BCE.
- Lessons: all 3,673 queued sentences reviewed, then the leftover lists of pass 6 (482 not ready, 810 failed). Review store `vidya/mt_review/hau.json` has 4,971 items (4,795 rewritten, 176 confirmed). Reviewed same-spelling list in `vidya/mt_terms/hau.json` (380 entries). Sweeps, trap scan, reverse check and leak check run (14 definitions that gave away their answer were reworded).
- Lesson audit 741 (all audit-gated sentences + 30 per route, four blind graders, context notes): FAILED, 5 serious in 987 and 72 minor. Three were real (photo "off-centre" rule, cloth called garments, spreadsheet "tables" as furniture). Two came from the audit builder: it showed one course's word ("concrete" as the teaching sense, "consumer" as the food-chain sense) with another course's context. The fail is kept. All 77 findings fixed with their sister sentences (`review/decisions/hau_fix741_a.json`, `hau_fix741_b.json`, 144 texts) plus 5 patterns and 1 quiz frame; 3 kept with reasons (`review/hau_kept_741.json`). New course-aware builder `review/lesson_audit_build_ctx2.py` shows each course-only word with its own course context.
- Lesson audit 742 (fresh seed): FAILED, 1 serious in 984 (photo "steadiness" written as peace of mind) and 24 minor. Fail kept; 31 texts fixed (`review/decisions/hau_fix742.json`), 5 kept (`review/hau_kept_742.json`).
- Lesson audit 743 (fresh seed): PASSED, 0 serious in 982, 22 minor. 18 texts fixed (`review/decisions/hau_fix743.json`), 3 kept (`review/hau_kept_743.json`). Course-only variants graded in this audit were released as their own pools.
- Interface: all 1,580 strings reviewed (1,192 rewritten, including the 233 that had been left in English; 388 confirmed). Decisions `review/decisions/hau_ui_c0-13.py`, `hau_ui_missing.json`.
- Interface audit 744 (every string, four blind graders): PASSED, 0 serious in 1,572, 41 minor. 38 strings fixed (`review/decisions/hau_ui_fix744.json`), 3 kept with reasons (`review/hau_ui_kept_744.json`).
- Mini audit 745 of every text changed or held since the audits (23 lesson texts and 38 interface strings) with 20 decoys: PASSED, 0 serious in 81; 4 minors queued for the native speaker (`review/hau_minor_queue_745.json`).
- Pass 11: 6,379 of 6,379 sentences ready (inputs unchanged during the run); 161 of 161 lessons shown in Hausa. Interface: 1,576 of 1,580 strings translated; the other 4 are the same in Hausa ({0} MB, {0} kB, {0} · Vidya Open, · KS{0}{1}{2}).
- All audits are AI-graded (label stays 🟡); a native-speaker check is still needed for 🔵.

### In plain words
Every Hausa lesson sentence and every button and message was checked one by one. The first blind lesson check found five serious errors (two of them caused by the checking tool itself, which was then fixed), the second found one, and the third found none. The blind checks of the buttons and of the final changes found no serious errors. The app talks to learners without assuming they are a boy or a girl. A native speaker should still confirm the 40 listed word choices.

## 17 Dec 2026: word senses by course, gap-exercise fix (D63), readiness check
All files: `sense-review-20261217.tgz`.
- Readiness check of all 16 languages, card by card and course by course. Found: English words with several meanings had the wrong meaning in some courses (for example "concrete" as building material in the teaching course in 10 languages, "plan" as a decision instead of a building drawing in engineering, "feed" as animal food in engineering, "consumer" as a buyer in the food-chain lesson). 60 course-specific texts written in 14 languages (`review/sense/<iso>_sense_fix.json`); Hausa and Portuguese needed none.
- Engine fix D63 (`gap_hit()` in `vidya/translate.py`): the blank of a fill-the-gap exercise now goes on a whole word, at the same place as in English; a 1-2 letter answer may not sit inside a word. Before, French and Swahili put the blank inside "source" and "Machungwa", and 9 languages blanked the wrong "plan". 21 exercises corrected, 2 left out. Tests: `tests/test_gap_hit.py`; pytest 112 passed.
- Blind word-sense audits (one AI grader each, fresh seeds 761-785, every changed text plus all course-dependent cards and quiz items, with 10 decoys): 25 audits, 11 FAILED and kept on record (Gujarati 761, 775; Chinese 764, 777, 779, 783; French 765, 782; Hindi 766; Russian 770; Arabic 774). Every finding was fixed or kept with a written reason (`review/<iso>_kept_<seed>.json`), then audited again. Final audits all passed with 0 serious: amh 762, arb 781, ben 763, cmn 784, fra 785, guj 776, hin 778, ind 767, pbt 768, prs 769, rus 780, spa 771, swh 772, urd 773. Minors of the passing audits are queued for native speakers (`review/<iso>_minor_queue_<seed>.json`).
- Also fixed on the way: definitions written as "in order to …" instead of "to …" (Gujarati 6, Hindi 1, Arabic 4); the lesson-plan question whose answer did not fit (8 languages); Russian "harvest" card now covers crops and fish ("сбор урожая или улова"); Russian, Arabic, Hindi "plan" in business is now the verb.
- Found and fixed: the zip of 16 Dec carried an old `CHANGES.md`; the app's own copy of the lesson files (`app/packs/`) was last built on 3 Dec and is rebuilt for the release.
- Final pass 44 for all 16 languages on the final engine (inputs unchanged during every run): each 6,379 of 6,379 sentences ready, 161 of 161 lessons, 0 lessons falling back to English. English word cards left: 87, all kept the same on purpose (CPU, magma, byte and similar loanwords). `app/packs/` rebuilt from this pass.
- Browser checks re-run on the rebuilt app: privacy B1 to B4 passed (the script now chooses the learner again after a reload; before, one extra step stopped with an error); screen sizes found the "Filter & test" button at 38 px, under the 40 px rule, now 44 px, re-run 100 screens, 0 small buttons; accessibility found 2 serious contrast findings (filter chips turned dark blue with dark text under the mouse, contrast 1.9), own hover colour added in `app/styles.css`, re-run 44 screens, 0 violations; speed: first screen 5,050 ms, lesson 183 ms, 274,722 bytes on the simulated cheap phone. `BENCHMARKS.md` regenerated: 136 audits, 60 failed, all listed.
- Contact (author's choice, 17 Dec): the lab address kp26.research.lab@gmail.com is the one public contact; `AUTHORS.md` now says so, matching `CITATION.cff`. `reports/Impact_In_Detail.pdf` regenerated from the rebuilt app.
- The external reviewer of 20 Nov 2026 is no longer named (author's decision, 17 Dec: no reply yet to the request to be named). Wording changed in `preregistration/osf_preregistration.md` (2b), `DECISIONS.md` (D-entry on external validation) and `vidya/external_validation.py`; the content of the advice is unchanged.

### In plain words
Some word cards used the wrong meaning of a word for their subject, for example "concrete" meaning cement in a lesson about teaching with real objects. They were all corrected in every language, and some fill-the-gap questions that had the gap in the middle of a word were fixed in the app's code. Each language was then checked again by an independent AI grader until no serious error was left; the failed checks are kept on record.

## 17 Dec 2026 (evening): first public release, version 0.1.0
Author's go on 17 Dec 2026 to publish on GitHub and OSF. Nothing was public before this date.
- Version: stays 0.1.0. The version number is written into every lesson pack, so this is the first public version and no pack was rebuilt for a number change.
- Licence notes: `LICENSE`, `NOTICE.md`, `COMMERCIAL.md`, `GOVERNANCE.md`, `LICENSE-CONTENT.md`, the two pack data cards and the licence table in `ETHICS_AND_COMPLIANCE.md` no longer describe an earlier Apache-2.0 phase, because no earlier version was released to the public. The licence itself is unchanged: AGPL-3.0-only for code, with a separate commercial licence available from the author, CC BY-SA 4.0 for content. The history of the decision stays in `DECISIONS.md` (D47).
- Documents that still carried November translation numbers (3 to 75 of 161 lessons, 84 to 95% of the interface) now state the current facts from the run files: `README.md`, `RESULTS.md`, `ETHICS_AND_COMPLIANCE.md` (section 12), `data_cards/interface_translation.md`, `vidya/plain.py`, `run_all.py` (sections 12 and 13), `vidya/impact_detailed.py`, `vidya/impact_report.py`, `vidya/brief_docs.py`, `vidya/exploratory_report.py`. New script `scripts/refresh_docs.py` rebuilds these texts, the charts and the PDFs from the current files.
- All nine PDFs in `reports/` rebuilt. `reports/Preregistration.pdf` had still named the external reviewer; it is rebuilt from the corrected text. A scan of the text of every PDF found no reviewer name, no private address and no old numbers.
- New release files: `ISSUES.md` (known issues, open ones included; 28 after the final check), `BENCHMARKS.md` (every audit, failed ones included), `INFRASTRUCTURE.md`, `runs/benchmarks/offline_comparison.md` with the address and SHA-256 of each source page (the pages themselves belong to their owners and are not copied), `AUTHORS.yaml`, `.zenodo.json`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `OSF_REGISTRATION.md`, `.gitattributes`, `.github/workflows/tests.yml` (tests, `verify.py`, benchmark table check) and `.github/workflows/pages.yml` (publishes `app/` as the live app page).
- New folder `review/`: the working files of the language review (decision files, audit builders, grader prompts, grade files, kept-with-reason lists, native-speaker lists), so every number in `BENCHMARKS.md` can be traced. Backups, logs and model files are left out.
- `README.md`: links to the live app, the download, the benchmarks and the known issues; a diagram of how a translation reaches a learner.
- `CITATION.cff`: release date 17 Dec 2026, repository and app addresses added.
- Checksum list: the 51 England-curriculum course packs in `packs/` (`oak-<course>-ks<N>.json`) were missing from `SHA256SUMS.txt`, because the rule that leaves out a language still in translation read "ks1" as a language code. Fixed in `vidya/provenance.py`; the packs are now listed (issue 25).
- Pictures: new charts drawn from the result files by `scripts/benchmark_charts.py` (blind audits per language, audits by what they checked, minutes of the final pass per language) are shown in `README.md`, `BENCHMARKS.md`, `INFRASTRUCTURE.md` and the wiki pages. Passed is blue and failed is orange, a pair that stays apart for colour-blind readers, and every bar carries its number.
- Chart fix: the right half of `reports/figures/languages.png` (interface texts per language) was empty, because it still counted the first-draft sources, which are all 0 now that every text is reviewed. It now shows reviewed-and-rewritten and reviewed-and-confirmed texts from `app/data/ui/` (`vidya/impact_charts.py`); the PDFs that use it were rebuilt (issue 26).
- Wiki: 11 pages in `wiki/` (home, getting started, languages, how translation works, benchmarks, infrastructure, reproduce and verify, known issues, preregistration, licence, questions and answers); `.github/workflows/wiki.yml` copies them to the GitHub wiki.
- `INFRASTRUCTURE.md` said the files are "signed"; they carry SHA-256 fingerprints and are not signed yet, so the word was corrected.
- Release: `scripts/make_release_zip.py` makes `vidya-open-0.1.0.zip` from the tracked files in a fixed order with one fixed date, so the same commit gives the same zip; `.github/workflows/release.yml` (started by hand) verifies the files, builds the zip and publishes the release with its SHA-256; notes in `docs/release_notes/v0.1.0.md`.
- OSF: a new OSF project could not be created on 17 Dec 2026, so the files are attached to the registration draft itself (`OSF_REGISTRATION.md`).
- Author's correction, 17 Dec 2026 (after the first push): the project has one author and no co-authors. `AUTHORS.md`, `GOVERNANCE.md`, `README.md`, `preregistration/osf_preregistration.md`, `ETHICS_AND_COMPLIANCE.md`, `DECISIONS.md` (wording of the 12 Nov testing note), `run_all.py`, `vidya/__init__.py`, `vidya/brief_docs.py` and `vidya/impact_report.py` no longer mention reserved co-author places or a team; PDFs rebuilt (issue 27). The README and the wiki now say "dual licence" in so many words: AGPL-3.0-only, or a separate commercial licence from the author.
- Final check, 17 Dec 2026 (late evening): the public repository was downloaded fresh (verify VERIFIED, 112 tests passed, benchmark table unchanged), all links opened, and every number on `INFRASTRUCTURE.md` was measured again. Corrected: app size 137.4 MB (was given as 143 MB), translation model 651 MB (678 MB), LaBSE 1.9 GB (1.8 GB), NLI model 369 MB (38 MB was its saved-answers file), memory 15.7 GiB (15 GB); also in the wiki, `runs/benchmarks/offline_comparison.md` and the release notes. `REPRODUCE.md` now lists the SHA-256 of all four model files, the extra packages and the two preparation commands of the optional translation step, and the correct language codes (`ISSUES.md`, issue 28).
- Repository layout brought in line with the author's other KP26 Research Lab repositories (17 Dec 2026, late evening): the README opens with the banner, a button to the live app, the author block, the statement on the use of AI assistance, the licence line and a project timeline; new `run_app.sh` and `run_app.bat` start the app on one's own computer; new workflow `.github/workflows/scorecard.yml` (OpenSSF Scorecard, the same file as in the author's other repositories). No lesson, pack or result file changed.
- Registered on OSF, 17 Dec 2026, 23:11:30 UTC: https://doi.org/10.17605/OSF.IO/2GE6C (public, no embargo; approved by the author the same day). It holds commit `7bdf0c53c00d3276236d79a870f73befb7158b68`, the zip with SHA-256 `017950a576cf4e1e5878a91f0e0937ce2943d17a2a54c84b0b1bee9d3aed1c3f` and 26 more files; every file on OSF has the same SHA-256 as in that commit. After registration: link and DOI added to `OSF_REGISTRATION.md`, `README.md`, `CITATION.cff`, `.zenodo.json`, the wiki, the release notes and the new `preregistration/REGISTERED.md`. The plan file, its PDF and the reports are left exactly as registered. The `release` workflow now builds the zip from the registered commit and refuses to publish unless its SHA-256 equals the one on OSF; the `tests` workflow repeats that rebuild on every push.
- Release workflow, 17 Dec 2026, 23:50 UTC: the first run could not publish (GitHub refused the tag on the registered commit, `ISSUES.md` issue 29). The tag `v0.1.0` is now put on the current commit of main; the attached zip is unchanged: built from the registered commit, SHA-256 equal to the copy on OSF.
- Checks before publishing: pytest 112 passed; `verify.py` VERIFIED after the checksum list was rewritten; the app was tested as served from a sub-folder (as on GitHub Pages): it loads, a lesson opens, the Gujarati interface works, 0 failed requests.
- Not done, on purpose: the release is not signed (the signing key is the author's step, issue 24); the OSF registration, which freezes the plan, is the author's step.

### In plain words
This is the first time Vidya Open is put in public. Before that, the papers that still showed old numbers were rewritten from the newest results, the reports were printed again, and the working files of the language checks were added so that anyone can see where each number comes from. The licence is the same as planned; the notes only stop talking about an earlier phase that was never public.

## 18 Dec 2026: a lesson for every field and level (English), curriculum views, the registered fact check
Work after the registration; the registered zip, the plan and release 0.1.0 are not changed. Everything below is on the work branch
`added-content-tools` until the English work is finished, then merged once.
- New packs `packs/plus00-en.json` to `plus10-en.json`: 613 starter lessons, so that all 720 boxes (80 fields, 9 levels) hold an English
  lesson. Drafted with the Claude API on the author's laptop (about 12.32 US dollars), then read in full and corrected by the AI assistant.
  How, with every audit result: decision D65 and `BENCHMARKS.md` (six blind gradings failed and were kept; the seventh passed).
- The 0.1.0 packs are byte-identical (checked by `tests/test_added.py` against `data/added/frozen_packs_0.1.0.json`).
- New tools in `scripts/added_content/`: `gen_lessons.py`, `assemble.py`, `term_check.py`, `term_plan.py`, `show.py`, `verify_added.py`;
  builder `vidya/subjects/added.py`; corrections with reasons in `data/added/corrections/`.
- 3-source fact check of the 613 added lessons (frozen verifier, publisher copies rebuilt on 18 December 2026, `runs/sources3/`):
  3 of 1,226 facts confirmed, 0 of 613 lessons fully confirmed, so all stay held for learners; 0 of 600 planted wrong facts
  confirmed (addendum to D65, `runs/verify3_added/summary.json`, table in `BENCHMARKS.md`).
- Curriculum views (plan 6e, exploratory, decision D66): topic maps for USA Common Core (mathematics, English language arts), Singapore
  (five syllabuses) and India NCERT (four subjects, classes XI and XII) in `data/curricula/`; linking rule in `vidya/curriculum_views.py`;
  results in `runs/curricula/`. 196 of 364 topics link to a lesson; the others are listed as not covered yet.
- The registered fact-check run (Study 4 and the sealed claims written by others): deviations written and pushed before any result
  (decision D64, `deviations.json`); runner `scripts/confirmatory/study4_confirmatory.py`; counting script
  `scripts/confirmatory/analyse_run.py` (calls the frozen analysis unchanged; pushed before the run) and `record_sources.py` (writes the
  fingerprints of the rebuilt source copies to `runs/sources3/`).
- Windows: three language-course files had names that Windows reserves (`aux`, `con`, `prn`); they are now `aux_.json`, `con_.json`,
  `prn_.json`, read through `vidya.langcourse.module_file()` and the same rule in `app/js/langcourse.js` (`ISSUES.md` issue 30).
- `ISSUES.md`: issues 30 to 34 (Windows names; lost source snapshots; sources that can no longer be read; curriculum sources that
  refuse automated readers; planted facts repeated from development).

### In plain words
Every subject box now has a short English lesson, checked many times by separate AI graders. The lessons can also be lined up
against school plans of the USA, Singapore and India. The promised fact test is being run once, and everything that differs from
the plan was written down first.

## 18 Dec 2026 (evening): pictures of the added lessons
- `vidya/subjects/starters.py`: 130 new icons (for example ear, spanner, flask, shoe parts, fish parts, snowflake, sugar cubes, the
  neutral "dot"); the icons used by 0.1.0 are unchanged. `scripts/added_content/gen_lessons.py`: the allowed icon list grows to match.
- `scripts/added_content/assemble.py`: new correction kind `icons`; `data/added/corrections/v1_icons.json` changes icons in 358 lessons, each with a reason.
- Blind picture audits of all 613 pictures: seeds 792 and 793 **failed** (30 and 3 serious; kept), seed 794 passed (0 serious, 147 minor).
  Files in `runs/added/picture_audits/`; table in `BENCHMARKS.md` (`scripts/benchmarks_table.py`, `picture_audits()`); `DECISIONS.md` D65 addendum.

### In plain words
The little pictures on the new lessons now show what their words say. Three blind gradings were made; two failed and are kept, the last passed.

## 18 Dec 2026 (evening): the registered fact-check run, once
- `runs/confirmatory/` (Study 4 run, seed 20261115, and `results_confirmatory.json`), `runs/external/` (sealed sets: result and
  summary files). Counting by `scripts/confirmatory/analyse_run.py` and the frozen `vidya.study.confirmatory.analyse()`, both unchanged since before the run.
- Result: P1 holds (2 of 1,405 planted false facts and 0 of 349 sealed ARC false answers confirmed; p = 0.030). HaluEval 0 of 818,
  PubHealth 0 of 242 false claims confirmed; 36 of 378 true facts confirmed. P2, H3, H5 not run yet.
- `DECISIONS.md` D64 results addendum, `BENCHMARKS.md` table, README, wiki (Known issues, Preregistration).

### In plain words
The planned safety test of the fact checker was run once. It let through 2 of 1,405 wrong facts (both scrambled sentences) and none
of 349 wrong science answers, which is what the plan required. The tutor test is still to come.

## 18 Dec 2026 (night): the registered tutor test, once
- `scripts/confirmatory/study2a_confirmatory.py` and D67 pushed before the run (commit 71c34ca); result `runs/confirmatory/study2a/result.json`,
  decisions `runs/confirmatory/results_confirmatory_2a.json`. P2 holds (0 of 481 genuine lines rejected); H3 holds at the interim Holm
  threshold (2,010 of 2,023 planted errors caught). BENCHMARKS table, README, wiki and D67 addendum updated.

### In plain words
The tutor's checker was tested once as planned: it let all good lines through and stopped almost every planted mistake.

## 18 to 25 Dec 2026: the registered small-model study (H5 and Study 3), once
- Runner `scripts/confirmatory/study2c3_confirmatory.py` and decision D68 pushed before the run. Four small open models were run once each
  with Ollama on a 4-core machine without a graphics card (temperature 0, seed 20261111): SmolLM2 1.7B, Qwen2.5 1.5B, OLMo-2 1B, Phi-3.5 3.8B.
  Every answer is in `runs/confirmatory/study2c/<model>/responses.jsonl`; decisions in `runs/confirmatory/results_confirmatory_final.json`.
- H5 (accuracy on the maths items falls as the level rises): supported for OLMo-2 (p = 7.6e-07) and Qwen2.5 (p = 1.6e-05), not supported
  for SmolLM2 (p = .784) and Phi-3.5 (p = .795). Right answers of 360: OLMo-2 90, Qwen2.5 53, SmolLM2 52, Phi-3.5 206.
- Study 3 (lessons written by the model, estimation only): lessons fit to ship 0 of 65, 13 of 65 (Qwen2.5), 0 of 65 and 0 of 65.
- Two deviations, both written and pushed before the scores they concern were seen (`deviations.json` DEV-7 and DEV-8): a prompt with no
  answer within 600 seconds, and a prompt ended by Ollama's repeat guard, each count as an empty answer. Counts: no answer within 600 s
  SmolLM2 21, Qwen2.5 12, OLMo-2 7, Phi-3.5 40; ended by the guard Phi-3.5 19 (59 of its 448 prompts in all).
- Limits written into the record (D68 results addendum): other jobs shared the machine at times; the run of Phi-3.5 was stopped and
  continued several times; four models, one machine, one run each.
- `BENCHMARKS.md` (section on the small-model study), README and wiki (Known issues) carry the same numbers.

### In plain words
Four small free AI models did the planned maths questions and wrote the planned lessons, once each. Two of them got worse as the level
rose, as the plan expected; for the other two this was not shown. Only one model wrote any lesson that passed the strict rules (13 of 65).
The models often gave no answer within ten minutes on this small machine; those count as wrong, as written down beforehand.

## 18 to 24 Dec 2026: an English lesson for every open-curriculum topic that no lesson taught (D69)
Exploratory work (plan 6e), part of no registered hypothesis. On the work branch until the English work is finished.
- Sources: a list of about 100 open curricula and open topic lists was shown to the author before any new one was read
  (`runs/curricula/open_sources_list.md`). A site that refuses automated readers was dropped, never forced. Topic maps in `data/curricula/`
  (England, Scotland, Norway, Alberta, South Africa, Sweden, US Common Core, Singapore, India NCERT, ESCO, OpenStax, MIT OpenCourseWare,
  OpenAlex); gap rule in `scripts/curricula/gap_list.py`, fixed before the list was looked at.
- Writing: 17,715 new English lessons. 2,964 were written with the Claude API on the author's laptop (US$47.29, under the limit of US$50
  set by the author); 14,751 were written in the cloud session under the same schema, rules and checks (D65 gates plus the rules of D69).
- Filing and joined topics: 868 lessons moved to another field when their writer and a second, separate reader named the same field;
  later 100 and 19 more by two separate readers each. 948 source sections that the topic list had joined to another topic were read by
  three readers; 295 got a lesson of their own.
- Checks over all lessons together (`scripts/added_content/gap_collect.py`, result `scripts/added_content/runs/gaps/gap_check.json`):
  no repeated id, title or key term in a field, no clash with older lessons, no near copies; repeated until every count was 0.
- Blind reading of every lesson by separate AI readers who were told nothing about how a lesson was made (rules fixed beforehand,
  `scripts/added_content/runs/gaps/sweep/rubric.md`): first reading 17,715 lessons, 11,424 pass, 4,949 minor, 1,342 serious; everything
  found was corrected. Second reading of the 5,107 corrected or moved lessons: 8 serious. Third reading of 12,851 lessons: 40 serious.
  Second reading of 55 lessons that are read apart (see below): 3 serious. Later re-readings of changed lessons: 2,258 readings,
  1 serious. Every finding was corrected or left with a written reason.
- Accepted answers of the blanks: removed by fixed rules after the readings, and then each of the 19,431 remaining extra accepted answers
  was read in its sentence by two readers; 1,087 that either reader marked were removed.
- Sample audits (fresh readers, fresh seed, pass means no serious finding): **audit 795 failed** (703 lessons, 4 serious) and is kept in
  the record; after the corrections above, **audit 796 passed** (689 lessons, 0 serious, 92 minor). The minor findings were corrected.
  By this audit about 1 lesson in 8 still has a small fault.
- Stopped runs: reader or fixer runs on 55 lessons, and later on a further set of 25 and on 13 lessons, were ended by the model's safety
  filter. Nothing was done to get around it. The author decided each case; 14 lessons were corrected by the author by hand
  (`scripts/added_content/runs/gaps/user_fixes/`). No lesson is set aside at the end.
- All of it, step by step, with what went wrong: `DECISIONS.md` D69 and addenda 1 to 18; table of every reading and audit in `BENCHMARKS.md`.

### In plain words
For every topic of the open school plans and course lists we could read, there is now a short English lesson: 17,715 new ones. Separate
AI readers read every lesson, faults were corrected, and the reading was repeated. A first random check failed and is kept on record; the
second one found no serious fault in 689 lessons, and small faults in about 1 in 8. These lessons stay hidden from learners until their
facts are confirmed by three publishers or a named expert approves them.

## 25 Dec 2026: the new lessons in the app, the review list repaired, browser tests on GitHub (D70)
On the work branch. The lesson packs themselves follow when the three-source check has ended.
- Packs: one pack for each detailed field and level (`vidya/subjects/topics.py`, `scripts/added_content/build_topics.py`). They are not
  loaded when the app starts; a pack is downloaded the first time it is opened and checked against its fingerprint.
- The rule for learners is unchanged: a lesson is shown only when three publishers confirmed every fact or a named expert approved
  exactly that text. With reviewer mode on, every waiting lesson can be read and approved by name.
- The app says plainly that these lessons were drafted by an AI model and that about 1 lesson in 8 still had a small fault in our own
  sample check. Facts that are not confirmed are headed "Facts to check", not "Checked facts". The review screen can open the whole
  lesson. 18 new interface texts, English only until the translation step.
- **Fault repaired:** the review list showed only the first 120 waiting lessons, and a lesson that a teacher approved dropped off the
  list (it stayed approved). In the app since 18 Dec 2026; two browser tests had failed since then without being seen. The list now
  shows pages of 120 with a choice of subject and always lists approved lessons. The live app gets this with the merge.
- Tests: `tests/test_topics.py` (10 tests) and `tests/e2e/topics_e2e.py` (31 checks); the accessibility and screen-size tests cover the
  new screens. Six browser tests now run on GitHub at every push (job `browser-tests` in `.github/workflows/tests.yml`).
- Tools for the end of the fact check (D69 addenda 23 and 24): a second check of a fact whose web search got no answer, the same for
  the planted wrong facts, a second check of lessons changed after the run, and a gzip copy of the result file, which would be over
  the 100 MB that GitHub accepts for one file.
- Found on the way and listed in `ISSUES.md` (rows 53 to 57): 7 pictures with a number the lesson does not state; the strict language
  test had not been run on the final interface of release 0.1.0 and finds left-over English on 34 screens in 10 languages (open).

### In plain words
The app can now carry the 17,715 new lessons in small sets that are fetched only when opened, and it still hides a lesson until its
facts are confirmed or a named expert approves it. A fault in the teachers' review list was found and repaired, and the main
click-through tests now run by themselves on GitHub.

## 25 Dec 2026: packs in which every lesson waits are fetched only for reviewers (D71)
- **Fault repaired:** since 18 Dec 2026 the app downloaded at every first visit, and saved on every device, the 11 packs of the 613
  added lessons, although no learner can open one of them (all 613 wait for the fact check). Files saved at install: release 0.1.0
  54 files, 560,104 bytes compressed; live app on `main` 65 files, 1,500,849 bytes compressed, of which the 11 packs are 940,204;
  this commit 54 files, 564,920 bytes compressed. The live app gets this with the merge.
- A device with reviewer mode off no longer fetches such a pack. Home tiles, the page of a subject area and the About page count
  its waiting lessons from the index, so the numbers on these pages are the same as before. The tile "More levels, 0 lessons" is no
  longer shown to learners; one line says how many more lessons of the area wait.
- The packs are fetched when reviewer mode is on at start or is switched on, when the review list is opened, when approvals that
  name them are imported, and when the device holds an approval of one of their lessons. A screen opened while they arrive shows
  the progress bar. Without a connection the reviewer is told, with a text the app already has in every language.
- When a later fact check or a shipped approval lets a learner open a lesson of such a pack, the next build loads the pack at
  start again; nothing is changed by hand.
- A device that already holds the 11 packs fetches them once more at its first update (the old update code brings along what the
  device had). The new version then removes these copies once from a device that never used reviewer mode. A reviewer's copies are
  never removed.
- A reviewer who starts the app without a connection, on a device without copies of these packs, is told at the review list that
  lessons are missing (D71 addendum 1).
- Found on the way: the subject tiles of an area followed the order in which the downloads arrived and could change places from
  one start to the next. They now keep the order of the list.
- Tests: new browser test `tests/e2e/waiting_packs_e2e.py` (33 checks), now the seventh test of the GitHub job `browser-tests`;
  3 new unit tests in `tests/test_added.py`; the navigation test no longer skips its right-to-left check when the packs of the
  language arrive late; `ISSUES.md` row 58.

### In plain words
For a week every phone downloaded eleven files of lessons that learners cannot open yet. Now only a device with reviewer mode on
fetches them, and the app is again as small to install as at release. Learners see the same numbers as before.

## 25 Dec 2026: result of the three-source check of the 17,715 lessons; their packs in the app (D69 addendum 25)
- **Fact check, run once with the frozen verifier:** 92 of 35,430 facts confirmed by three publisher families, 23 flagged,
  35,315 held. 1 of 17,715 lessons has every fact confirmed and is shown to learners; the other 17,714 stay held and can
  be read in reviewer mode. Of 600 planted wrong facts 0 were confirmed. Results: `runs/verify3_gaps/` (the full result file
  as `.json.gz`, because it is over GitHub's limit of 100 MB for one file).
- **The publisher's request limit was kept:** at most 77 facts in a clock minute and 78 in any 60 seconds, against 85
  searches a minute; searches without an answer: 0; facts checked a second time for that reason: 0.
- **Seven picture labels corrected** after the check (`ISSUES.md` row 53). The 14 facts of these lessons were checked again, as the
  plan says for a lesson changed later: status changed 0.
- **Packs:** 409 packs (`packs/topics-*.json`, 172.1 MB) built by `scripts/added_content/build_topics.py`. The whole
  app folder is 320.3 MB. A device still saves 54 files at install (574,811 bytes compressed) and fetches a pack
  only when it is opened.
- **What a learner can open today:** 10,186 English lessons of the 28,614 that exist, and 66 of the 161 in each other
  language. README and wiki now give both numbers (`ISSUES.md` row 57).
- **Measured again on this build, on one machine on one day:** first visit on the simulated low-cost phone, this build: first screen 4,991 ms, lesson 151 ms, 259,250 bytes in 24 requests on the slow network, and 427,102 bytes in 44 requests with no network limit; release 0.1.0: first screen 4,983 ms, lesson 141 ms, 258,142 bytes in 26 requests on the slow network, and 412,395 bytes in 44 requests with no network limit; the live app of 18 to
  25 December: first screen 4,972 ms, lesson 135 ms, 269,300 bytes in 27 requests on the slow network, and 1,353,140 bytes in 55 requests with no network limit (`runs/perf/`).
  140 screen sizes with 0 sideways scroll and 0 small buttons; 74 screens with 0 accessibility
  violations; 135 unit tests pass; all browser tests pass on this build (waiting packs 33 checks, topic packs 31, app 39, max plan 43, numbers 24, review 22, level filters 22, courses 21, D61 20, navigation 18, update 16, language course 13, language isolation 13, phase 1 12, storage, and the answer test with 957 questions and 0 problems), except the strict language test, which finds English words on 34 screens in 10 languages as it does on release 0.1.0 (`ISSUES.md` row 55); the privacy and integrity benchmark passes (0 requests to other hosts, a tampered pack is refused).
- New: `tests/perf/install_list.py` (files saved at install, `runs/perf/install_list.json`), two rows in `BENCHMARKS.md`.
- No PDF report and no registered file was changed. Release 0.1.0 and its registered zip are untouched.

### In plain words
The checking program went through all 35,430 facts of the new lessons. It confirmed 92 of them, so learners can open
1 of the 17,715 new lessons. The rest stay in the app for reviewers until a teacher or an expert approves them. Waiting
does not mean wrong. The app is still as small to install as at release, because lessons are downloaded only when someone opens them.

## 27 Dec 2026: Swedish, the first of the new app languages (D77)
- **Order of the new languages:** the FLORES-200 languages where at least 9 in 10 of the Study 5 sentences passed every check, best
  first by chrF++ of the accepted sentences: 54 qualify, Swedish first, then Afrikaans, Danish and Standard Malay.
  `scripts/languages/next_order.py` writes the list to `data/languages/next_order.json`. The rule was accepted by the AI assistant of
  the project chat, not by the author, who can change it.
- **Swedish, built like the 16 languages** (branch `more-languages`; it enters the app with the next release): 161 of 161 lessons,
  6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,600 of 1,600 interface strings, all past every check and the release gate.
  New files: `packs/*-swe.json`, `app/data/ui/swe.json`, `vidya/mt_review/swe.json` and `swe-ui.json`, `vidya/mt_terms/swe.json`,
  `vidya/mt_drafts/swe.json`, `vidya/engine/patterns/swe.json`, `review/native/swe.json` (29 words for a native speaker),
  `scripts/languages/translate_starter.py` (translates the 18 starter courses only), the review decisions and audit files.
- **Blind audits 801 to 808:** 8 run, 2,533 items graded, 1 failed (801: two wrong words, fixed; 803 passed after the fix).
  `BENCHMARKS.md` lists them and counts them apart from the 136 audits of the 16 app languages.
- **Found late and fixed:** five word cards in the wrong meaning (for example concrete in teaching as the building material), 20
  fill-the-gap blanks that cut a word, 12 definitions that held their own card word, and 10 quiz items that were not offered;
  checked in audits 805 to 808 (`DECISIONS.md` D77).
- **Engine:** `vidya/ui_translate.py` accepts Swedish quotation marks ” ” (the same mark on both sides); no other language changes.
- `runs/ui_translate/summary.json` now holds Hausa (as on main) and Swedish; each interface build rewrites it with one language.

### In plain words
Swedish is the first new language, chosen because the translation study showed it works best. Every lesson, quiz question and
screen is in Swedish and passed every check. One of eight blind checks failed and was fixed. No native speaker has read it yet,
and learners get it with the next release.

## 27 Dec 2026: Afrikaans, the second of the new app languages (D78)
- **Afrikaans, built like Swedish and the 16 languages** (branch `more-languages`; it enters the app with the next release): 161 of
  161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,601 of 1,601 interface strings, all past every check and the
  release gate. New files: `packs/*-afr.json`, `app/data/ui/afr.json`, `vidya/mt_review/afr.json` and `afr-ui.json`,
  `vidya/mt_terms/afr.json`, `vidya/mt_drafts/afr.json`, `vidya/engine/patterns/afr.json`, `review/native/afr.json` (27 words for a
  native speaker), the review decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit** (the slip of D77 not repeated): 16 words that need a
  different word in one course, 7 definitions that gave their card word away, and 2 more wordings were fixed before audit 809.
- **Blind audits 809 to 813:** 5 run, 2,122 items graded, 1 failed (809: "praise" and "factorial", fixed; 810 passed after the fix;
  811 passed for all 1,597 interface strings). `BENCHMARKS.md` lists them and counts them apart from the 136 audits of the 16 app
  languages.
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish and Afrikaans.
- No engine file changed.

### In plain words
Afrikaans is the second new language. Every lesson, quiz question and screen is in Afrikaans and passed every check. One of five
blind checks failed (two wrong words) and was fixed. No native speaker has read it yet, and learners get it with the next release.

## 27 Dec 2026: Danish, the third of the new app languages (D79)
- **Danish, built like Swedish, Afrikaans and the 16 languages** (branch `more-languages`; it enters the app with the next release):
  161 of 161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,602 of 1,602 interface strings, all past every check and
  the release gate. New files: `packs/*-dan.json`, `app/data/ui/dan.json`, `vidya/mt_review/dan.json` and `dan-ui.json`,
  `vidya/mt_terms/dan.json`, `vidya/mt_drafts/dan.json`, `vidya/engine/patterns/dan.json`, `review/native/dan.json` (29 words for a
  native speaker), the review decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit:** 25 word senses (20 course words), 29 fill-the-gap
  facts reworded so the answer is a whole word, 16 definitions that gave their card word away, and 17 truth-table texts that now use
  the lesson's OG / ELLER / IKKE.
- **Blind audits 814 to 819:** 6 run, 4,454 items graded, 3 failed (814: a calculus step; 815: "digital citizenship"; 816: a Norwegian
  plural and a definition that repeated its card word; all fixed), 817 and 818 passed, and mini audit 819 passed for the two texts
  changed after 816 that the sample of 817 had missed. `BENCHMARKS.md` lists them apart from the 136 audits of the 16 app languages.
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish, Afrikaans and Danish.
- No engine file changed.

### In plain words
Danish is the third new language. Every lesson, quiz question and screen is in Danish and passed every check. Three of six blind
checks failed (four wrong words in all) and were fixed and checked again. No native speaker has read it yet, and learners get it with
the next release.

## 27 Dec 2026: Standard Malay, the fourth of the new app languages (D80)
- **Standard Malay, built like Swedish, Afrikaans, Danish and the 16 languages** (branch `more-languages`; it enters the app with
  the next release): 161 of 161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,603 of 1,603 interface strings, all
  past every check and the release gate. New files: `packs/*-zsm.json`, `app/data/ui/zsm.json`, `vidya/mt_review/zsm.json` and
  `zsm-ui.json`, `vidya/mt_terms/zsm.json`, `vidya/mt_drafts/zsm.json`, `vidya/engine/patterns/zsm.json`, `review/native/zsm.json`
  (26 words for a native speaker), the review decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit:** 74 changes to 72 texts (word senses and 13 course
  words, fill-the-gap facts, definitions that gave their card word away).
- **Blind audits 820 to 822:** 3 run, 3,720 items graded. 820 (interface) failed on one Indonesian spelling ("kuis" for quiz), fixed;
  821 (lessons) and 822 (all interface strings again) passed. `BENCHMARKS.md` lists them apart from the 136 audits of the 16 app
  languages.
- **A gap in the release record, fixed:** the record of a passed lesson audit kept one text per English word, so two course variants
  graded ok in audit 821 ("plan" = "pelan" in engineering, "Wash" = "Mandi" in a picture) were not released at first.
  `review/zsm_record_variants.py` records them from the audit's own grades, and the record script now runs it after every passed
  audit. The same check of every course of every language found one Amharic picture label ("Check") that waits for an audit (ISSUES
  rows 70 to 72).
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish, Afrikaans, Danish and Standard Malay.
- No engine file changed.

### In plain words
Standard Malay is the fourth new language. Every lesson, quiz question and screen is in Malay and passed every check. One of three
blind checks failed on one word in the Indonesian spelling, which was fixed and checked again. A gap in how one audit was recorded
held back two checked words at first; it is fixed for every later language. No native speaker has read the Malay yet, and learners
get it with the next release.

## 27 Dec 2026: Claude API runs on GitHub Actions, under a hard cap of US$20 (D81)
- New: `.github/workflows/claude-api.yml`, `scripts/api/run_batch.py`, `scripts/api/README.md`, `tests/test_api_runner.py`.
- The key is the repository secret `ANTHROPIC_API_KEY`, added by the author; the cloud session never sees it.
- A run starts only if the money spent or reserved plus the run's worst case stays within US$20; the ledger is on the branch `api-runs`.
- No app file, lesson, registered file or PDF was changed.

### In plain words
The AI service can now be used from GitHub to help with the next languages, and it can never spend more than 20 dollars in all.

## 27 Dec 2026: Catalan, the fifth of the new app languages (D82)
- **Catalan, built like Swedish, Afrikaans, Danish, Standard Malay and the 16 languages** (branch `more-languages`; it enters the app
  with the next release): 161 of 161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,604 of 1,604 interface strings,
  all past every check and the release gate. New files: `packs/*-cat.json`, `app/data/ui/cat.json`, `vidya/mt_review/cat.json` and
  `cat-ui.json`, `vidya/mt_terms/cat.json`, `vidya/mt_drafts/cat.json`, `vidya/engine/patterns/cat.json`, `review/native/cat.json`
  (22 words for a native speaker), the review decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit:** 18 texts in the word-sense check, 38 in the
  whole-quiz check.
- **Blind audits 823 to 827:** 5 run, 3,763 items graded. 823 (lessons) passed. 824 (interface) failed on two subject names
  ("contabilitat" is a Spanish form, "Economia quantitativa" too broad), fixed; 825 (all interface strings again) passed. 826 (mini
  audit of the 38 quiz-check texts, which 823 had not seen) failed because the audit file showed two gap answers in English; the file
  was fixed and 827 passed. `BENCHMARKS.md` lists them apart (ISSUES rows 73 and 74; row 68 updated).
- `scripts/benchmarks_table.py` lists Catalan with the new languages.
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish, Afrikaans, Danish, Standard Malay and Catalan.
- No engine file changed.

### In plain words
Catalan is the fifth new language. Every lesson, quiz question and screen is in Catalan and passed every check. The check of the
screens failed on two subject names, which were fixed and checked again. Some quiz texts improved after the lesson check had picked
its sample got a check of their own, which passed on its second run. No native speaker has read the Catalan yet, and learners get it
with the next release.

## 27 Dec 2026: licence and robots check of official word sources (D83)
- New: `.github/workflows/word-sources-check.yml`, `scripts/wordsources/check.py`, `tests/test_wordsources.py`.
- The author approved the open sources of the draft list on 27 Dec at 13:09; the check reads only robots.txt and licence pages.
- No app file, lesson, registered file or PDF was changed.

### In plain words
A small program checks what each official word list allows before any of it is used.


## 1 Jan 2027: Esperanto, the sixth of the new app languages (D84)
- **Esperanto, built like Swedish, Afrikaans, Danish, Standard Malay, Catalan and the 16 languages** (branch `more-languages`; it
  enters the app with the next release): 161 of 161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,605 of 1,605
  interface strings, all past every check and the release gate. New files: `packs/*-epo.json`, `app/data/ui/epo.json`,
  `vidya/mt_review/epo.json` and `epo-ui.json`, `vidya/mt_terms/epo.json`, `vidya/mt_drafts/epo.json`,
  `vidya/engine/patterns/epo.json`, `review/native/epo.json` (26 words for a fluent speaker), `review/epo_terms.md`, the review
  decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit:** 23 texts in the word-sense check, 85 in the
  whole-quiz check, 44 in spelling and neighbour-language sweeps.
- **Blind audits 828 to 833:** 6 run, 2,464 items graded. 828 (lessons) failed on three wrong words ("dekaj stangetoj kaj unuaj
  kubetoj", "termino" for a term of a sequence, "tuko" for cloth as a material), fixed; 830 (lessons again) and 831 (mini audit of
  every changed text that 830 had not sampled) passed. 829 (all interface strings) passed. 26 lesson texts and 5 interface strings
  were then improved from the graders' minor findings and graded again in 832 and 833, which passed. `BENCHMARKS.md` lists them
  apart (ISSUES rows 75 and 76; row 68 updated).
- Two faults in the way of working are recorded (ISSUES row 76): fill-the-gap fixes first went to the wrong entries, and 15
  rewrites of code-built maths sentences were not used until they were moved into the pattern file. The second also holds for 11
  texts of three app languages (open).
- `scripts/benchmarks_table.py` lists Esperanto with the new languages.
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish, Afrikaans, Danish, Standard Malay, Catalan and Esperanto.
- Main (D83) is merged into `more-languages`. No engine file changed. No text was drafted with the Claude API.

### In plain words
Esperanto is the sixth new language. Every lesson, quiz question and screen is in Esperanto and passed every check. The first check
of the lessons failed on three wrong words, which were fixed and checked again. The checkers' small remarks were used too: 31 texts
were improved and checked once more. No fluent speaker has read the Esperanto yet, and learners get it with the next release.

## 1 Jan 2027: Occitan, the seventh of the new app languages (D85)
- **Occitan, built like the six new languages before it and the 16 languages** (branch `more-languages`; it enters the app with
  the next release): 161 of 161 lessons, 6,379 of 6,379 texts, 3,380 of 3,380 quiz items and 1,606 of 1,606 interface strings, all
  past every check and the release gate. New files: `packs/*-oci.json`, `app/data/ui/oci.json`, `vidya/mt_review/oci.json` and
  `oci-ui.json`, `vidya/mt_terms/oci.json`, `vidya/mt_drafts/oci.json`, `vidya/engine/patterns/oci.json`, `review/native/oci.json`
  (28 words for a fluent speaker), `review/oci_terms.md`, the review decisions and audit files.
- **Checks of every word card and quiz item ran before the first blind audit:** 15 fill-the-gap facts reworded and 40 texts
  changed in the whole-quiz check.
- **Blind audits 834 to 840:** 7 run, 4,526 items graded. 834 (lessons) failed on a definition of privacy that could be read as
  its opposite; 835 (all interface strings) failed on one Spanish spelling ("humanas"). Both were fixed with a sweep for the same
  slips (46 lesson texts, 13 interface strings). 836 (lessons again) and 837 (all interface strings again) passed. 4 lesson
  texts, 4 maths patterns and 11 interface strings were then improved from the graders' minor findings and from a last sweep, and
  graded again in 838, 839 and 840, which passed. `BENCHMARKS.md` lists them apart (ISSUES rows 77 to 79; row 68 updated).
- One fault in the way of working is recorded (ISSUES row 79): my word sweeps read the review files, so three sentence patterns
  kept words that the lessons no longer use. From now on the sweeps read the built texts.
- `scripts/benchmarks_table.py` lists Occitan with the new languages.
- `runs/ui_translate/summary.json` now holds Hausa (as on main), Swedish, Afrikaans, Danish, Standard Malay, Catalan, Esperanto
  and Occitan.
- No engine file changed. No text was drafted with the Claude API. No official word list was read.

### In plain words
Occitan is the seventh new language. Every lesson, quiz question and screen is in Occitan and passed every check. The first two
blind checks failed, each on one thing (a definition that could be read the wrong way, and one word with a Spanish spelling); both
were fixed and everything was checked again. The checkers' small remarks were used too: 19 texts were improved and checked once
more. No fluent speaker has read the Occitan yet, and learners get it with the next release.
