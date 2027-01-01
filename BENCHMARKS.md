# Vidya Open: every benchmark and every audit

Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · KP26 Research Lab, London  
Conducted independently; not an official Brunel University London project.

*Made by `python3 scripts/benchmarks_table.py` from the result files in this repository; nothing is typed by hand. Failed audits are listed in the same tables as passed ones.*

> **In easy words:** the app teaches the same 161 lessons in 16 languages. A computer translated them, then an AI reviewer checked and rewrote every sentence and every button text. Then other AI graders, who did not know which texts had been changed, checked samples ("blind audits"). An audit **passes** only when it finds **0 serious errors**. When an audit failed, every finding was fixed and a new audit with a new random sample was run. No native speaker has checked any language yet (🟡 AI-graded). Other tests check maths answers, privacy, accessibility and speed.

## Languages: where each one stands

![Blind audits per language: passed and failed](docs/figures/f11_audits_by_language.png)

| Language | Last full pass | Lessons offered | Lesson sentences passing all checks | Interface strings translated | Blind audits run | Failed | Last audit of each kind |
|---|---|---|---|---|---|---|---|
| Gujarati (`guj`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 21 | 8 | lesson: seed 84 PASS; interface: seed early ui3 PASS; mini (lesson + interface): seed 83 PASS; word senses by course: seed 776 PASS |
| Amharic (`amh`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 15 | 11 | lesson: seed 604 PASS; interface: seed 404 PASS; word senses by course: seed 762 PASS |
| Arabic (`arb`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,578 of 1,580 (2 identical to English) | 6 | 3 | lesson: seed 502 PASS; interface: seed 512 PASS; word senses by course: seed 781 PASS |
| Bengali (`ben`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,579 of 1,580 (1 identical to English) | 17 | 10 | lesson: seed 316 PASS; interface: seed 315 PASS; word senses by course: seed 763 PASS |
| Chinese (Mandarin) (`cmn`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 10 | 6 | interface: seed 622 PASS; lesson: seed 624 PASS; mini (lesson + interface): seed 625 PASS; word senses by course: seed 784 PASS |
| French (`fra`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 7 | 3 | lesson: seed 641 PASS; interface: seed 642 PASS; mini (lesson + interface): seed 644 PASS; word senses by course: seed 785 PASS |
| Hausa (`hau`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,576 of 1,580 (4 identical to English) | 5 | 2 | lesson: seed 743 PASS; interface: seed 744 PASS; mini (lesson + interface): seed 745 PASS |
| Hindi (`hin`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 7 | 3 | interface: seed 523 PASS; lesson: seed 525 PASS; word senses by course: seed 778 PASS |
| Indonesian (`ind`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 4 | 0 | lesson: seed 701 PASS; interface: seed 702 PASS; mini (lesson + interface): seed 703 PASS; word senses by course: seed 767 PASS |
| Pashto (`pbt`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,576 of 1,580 (4 identical to English) | 8 | 4 | interface: seed 586 PASS; lesson: seed 583 PASS; mini (lesson + interface): seed 587 PASS; word senses by course: seed 768 PASS |
| Portuguese (Brazil) (`por`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 6 | 3 | lesson: seed 684 PASS; interface: seed 685 PASS; mini (lesson + interface): seed 686 PASS |
| Dari (`prs`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 6 | 1 | interface: seed 563 PASS; lesson: seed 562 PASS; mini (lesson + interface): seed 565 PASS; word senses by course: seed 769 PASS |
| Russian (`rus`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,575 of 1,580 (5 identical to English) | 10 | 4 | lesson: seed 203 PASS; interface: seed 208 PASS; mini (lesson + interface): seed 205 PASS; word senses by course: seed 780 PASS |
| Spanish (`spa`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 4 | 0 | lesson: seed 661 PASS; interface: seed 662 PASS; mini (lesson + interface): seed 663 PASS; word senses by course: seed 771 PASS |
| Swahili (`swh`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,580 of 1,580 | 5 | 1 | lesson: seed 722 PASS; interface: seed 723 PASS; mini (lesson + interface): seed 724 PASS; word senses by course: seed 772 PASS |
| Urdu (`urd`) | 44 | 161 of 161 | 6,379 of 6,379 | 1,577 of 1,580 (3 identical to English) | 5 | 1 | interface: seed 541 PASS; lesson: seed 543 PASS; mini (lesson + interface): seed 544 PASS; word senses by course: seed 773 PASS |

## Every blind translation audit

![Blind audits by what they checked](docs/figures/f12_audits_by_kind.png)

"Serious" means a wrong meaning, a wrong subject word, a wrong number, broken text, or English left where the language has a word. "Minor" means right meaning but awkward wording. Graders are AI (Claude subagents), blind to which texts were changed. Files: `runs/translate/audit/` and `runs/ui_translate/audit/` (sample, key and grades of each seed).

| Language | Seed | What was checked | Items | OK | Minor | Serious | Result |
|---|---|---|---|---|---|---|---|
| Afrikaans (built for the next release, not in the app yet; D78) | 809 | lesson | 250 | 235 | 13 | 2 | **FAIL** |
| Afrikaans (built for the next release, not in the app yet; D78) | 810 | lesson | 248 | 237 | 11 | 0 | PASS |
| Afrikaans (built for the next release, not in the app yet; D78) | 811 | interface | 1,597 | 1,545 | 52 | 0 | PASS |
| Afrikaans (built for the next release, not in the app yet; D78) | 812 | mini (lesson + interface) | 15 | 15 | 0 | 0 | PASS |
| Afrikaans (built for the next release, not in the app yet; D78) | 813 | mini (lesson + interface) | 12 | 12 | 0 | 0 | PASS |
| Amharic | 71 | lesson | 150 | 120 | 27 | 3 | **FAIL** |
| Amharic | 72 | lesson | 150 | 130 | 18 | 2 | **FAIL** |
| Amharic | 73 | lesson | 150 | 135 | 14 | 1 | **FAIL** |
| Amharic | 74 | lesson | 150 | 140 | 9 | 1 | **FAIL** |
| Amharic | 75 | lesson | 150 | 138 | 11 | 1 | **FAIL** |
| Amharic | 76 | lesson | 150 | 143 | 7 | 0 | PASS |
| Amharic | 401 | interface | 1,575 | 1,500 | 72 | 3 | **FAIL** |
| Amharic | 402 | interface | 1,575 | 1,540 | 31 | 4 | **FAIL** |
| Amharic | 403 | interface | 1,575 | 1,542 | 31 | 2 | **FAIL** |
| Amharic | 404 | interface | 1,575 | 1,548 | 27 | 0 | PASS |
| Amharic | 601 | lesson | 741 | 704 | 35 | 2 | **FAIL** |
| Amharic | 602 | lesson | 744 | 713 | 30 | 1 | **FAIL** |
| Amharic | 603 | lesson | 738 | 706 | 31 | 1 | **FAIL** |
| Amharic | 604 | lesson | 740 | 716 | 24 | 0 | PASS |
| Amharic | 762 | word senses by course | 44 | 33 | 11 | 0 | PASS |
| Arabic | 501 | lesson | 663 | 631 | 31 | 1 | **FAIL** |
| Arabic | 502 | lesson | 658 | 638 | 20 | 0 | PASS |
| Arabic | 511 | interface | 1,585 | 1,538 | 46 | 1 | **FAIL** |
| Arabic | 512 | interface | 1,590 | 1,568 | 22 | 0 | PASS |
| Arabic | 774 | word senses by course | 42 | 38 | 2 | 2 | **FAIL** |
| Arabic | 781 | word senses by course | 47 | 43 | 4 | 0 | PASS |
| Bengali | 301 | lesson | 785 | 715 | 69 | 1 | **FAIL** |
| Bengali | 302 | lesson | 766 | 745 | 21 | 0 | PASS |
| Bengali | 303 | lesson | 33 | 27 | 6 | 0 | PASS |
| Bengali | 304 | interface | 393 | 333 | 41 | 19 | **FAIL** |
| Bengali | 305 | interface | 395 | 359 | 34 | 2 | **FAIL** |
| Bengali | 306 | interface | 331 | 312 | 18 | 1 | **FAIL** |
| Bengali | 307 | interface | 338 | 321 | 16 | 1 | **FAIL** |
| Bengali | 308 | interface | 1,578 | 1,506 | 67 | 5 | **FAIL** |
| Bengali | 309 | lesson | 45 | 41 | 4 | 0 | PASS |
| Bengali | 310 | interface | 1,578 | 1,548 | 29 | 1 | **FAIL** |
| Bengali | 311 | interface | 1,578 | 1,541 | 35 | 2 | **FAIL** |
| Bengali | 312 | interface | 1,578 | 1,538 | 38 | 2 | **FAIL** |
| Bengali | 313 | interface | 1,578 | 1,548 | 28 | 2 | **FAIL** |
| Bengali | 314 | lesson | 33 | 32 | 1 | 0 | PASS |
| Bengali | 315 | interface | 1,578 | 1,549 | 29 | 0 | PASS |
| Bengali | 316 | lesson | 37 | 32 | 5 | 0 | PASS |
| Bengali | 763 | word senses by course | 44 | 32 | 12 | 0 | PASS |
| Catalan (built for the next release, not in the app yet; D82) | 823 | lesson | 391 | 374 | 17 | 0 | PASS |
| Catalan (built for the next release, not in the app yet; D82) | 824 | interface | 1,600 | 1,568 | 30 | 2 | **FAIL** |
| Catalan (built for the next release, not in the app yet; D82) | 825 | interface | 1,600 | 1,568 | 32 | 0 | PASS |
| Catalan (built for the next release, not in the app yet; D82) | 826 | mini (lesson + interface) | 86 | 74 | 10 | 2 | **FAIL** |
| Catalan (built for the next release, not in the app yet; D82) | 827 | mini (lesson + interface) | 86 | 78 | 8 | 0 | PASS |
| Chinese (Mandarin) | 621 | interface | 1,574 | 1,451 | 86 | 37 | **FAIL** |
| Chinese (Mandarin) | 622 | interface | 1,574 | 1,546 | 28 | 0 | PASS |
| Chinese (Mandarin) | 623 | lesson | 983 | 932 | 46 | 5 | **FAIL** |
| Chinese (Mandarin) | 624 | lesson | 963 | 939 | 24 | 0 | PASS |
| Chinese (Mandarin) | 625 | mini (lesson + interface) | 74 | 69 | 5 | 0 | PASS |
| Chinese (Mandarin) | 764 | word senses by course | 46 | 43 | 2 | 1 | **FAIL** |
| Chinese (Mandarin) | 777 | word senses by course | 48 | 42 | 5 | 1 | **FAIL** |
| Chinese (Mandarin) | 779 | word senses by course | 50 | 43 | 5 | 2 | **FAIL** |
| Chinese (Mandarin) | 783 | word senses by course | 48 | 41 | 6 | 1 | **FAIL** |
| Chinese (Mandarin) | 784 | word senses by course | 48 | 43 | 5 | 0 | PASS |
| Danish (built for the next release, not in the app yet; D79) | 814 | lesson | 415 | 382 | 32 | 1 | **FAIL** |
| Danish (built for the next release, not in the app yet; D79) | 815 | interface | 1,598 | 1,536 | 61 | 1 | **FAIL** |
| Danish (built for the next release, not in the app yet; D79) | 816 | lesson | 415 | 380 | 33 | 2 | **FAIL** |
| Danish (built for the next release, not in the app yet; D79) | 817 | lesson | 415 | 385 | 30 | 0 | PASS |
| Danish (built for the next release, not in the app yet; D79) | 818 | interface | 1,598 | 1,519 | 79 | 0 | PASS |
| Danish (built for the next release, not in the app yet; D79) | 819 | mini (lesson + interface) | 13 | 13 | 0 | 0 | PASS |
| Esperanto (built for the next release, not in the app yet; D84) | 828 | lesson | 301 | 282 | 16 | 3 | **FAIL** |
| Esperanto (built for the next release, not in the app yet; D84) | 829 | interface | 1,601 | 1,583 | 18 | 0 | PASS |
| Esperanto (built for the next release, not in the app yet; D84) | 830 | lesson | 302 | 291 | 11 | 0 | PASS |
| Esperanto (built for the next release, not in the app yet; D84) | 831 | mini (lesson + interface) | 200 | 189 | 11 | 0 | PASS |
| Esperanto (built for the next release, not in the app yet; D84) | 832 | mini (lesson + interface) | 45 | 44 | 1 | 0 | PASS |
| Esperanto (built for the next release, not in the app yet; D84) | 833 | interface | 15 | 15 | 0 | 0 | PASS |
| French | 641 | lesson | 383 | 348 | 35 | 0 | PASS |
| French | 642 | interface | 1,576 | 1,503 | 73 | 0 | PASS |
| French | 643 | mini (lesson + interface) | 161 | 157 | 3 | 1 | **FAIL** |
| French | 644 | mini (lesson + interface) | 162 | 160 | 2 | 0 | PASS |
| French | 765 | word senses by course | 47 | 40 | 6 | 1 | **FAIL** |
| French | 782 | word senses by course | 48 | 40 | 5 | 3 | **FAIL** |
| French | 785 | word senses by course | 50 | 45 | 5 | 0 | PASS |
| Gujarati | 62 | lesson | 150 | 131 | 18 | 1 | **FAIL** |
| Gujarati | 63 | lesson | 30 | 23 | 7 | 0 | PASS |
| Gujarati | 64 | lesson | 25 | 20 | 5 | 0 | PASS |
| Gujarati | 67 | lesson | 66 | 59 | 7 | 0 | PASS |
| Gujarati | 77 | lesson | 178 | 159 | 16 | 3 | **FAIL** |
| Gujarati | 78 | lesson | 196 | 188 | 8 | 0 | PASS |
| Gujarati | 79 | lesson | 486 | 461 | 23 | 2 | **FAIL** |
| Gujarati | 79 | interface | 39 | 22 | 10 | 7 | **FAIL** |
| Gujarati | 80 | lesson | 102 | 96 | 6 | 0 | PASS |
| Gujarati | 81 | interface | 199 | 185 | 13 | 1 | **FAIL** |
| Gujarati | 82 | interface | 195 | 189 | 6 | 0 | PASS |
| Gujarati | 83 | mini (lesson + interface) | 30 | 27 | 3 | 0 | PASS |
| Gujarati | 84 | lesson | 100 | 91 | 9 | 0 | PASS |
| Gujarati | 85 | interface | 1,575 | 1,510 | 59 | 6 | **FAIL** |
| Gujarati | 86 | interface | 1,575 | 1,534 | 41 | 0 | PASS |
| Gujarati | 761 | word senses by course | 45 | 22 | 19 | 4 | **FAIL** |
| Gujarati | 775 | word senses by course | 58 | 48 | 8 | 2 | **FAIL** |
| Gujarati | 776 | word senses by course | 59 | 49 | 10 | 0 | PASS |
| Gujarati | early ui | interface | 39 | 31 | 8 | 0 | PASS |
| Gujarati | early ui2 | interface | 2 | 2 | 0 | 0 | PASS |
| Gujarati | early ui3 | interface | 1 | 1 | 0 | 0 | PASS |
| Hausa | 741 | lesson | 987 | 910 | 72 | 5 | **FAIL** |
| Hausa | 742 | lesson | 984 | 959 | 24 | 1 | **FAIL** |
| Hausa | 743 | lesson | 982 | 960 | 22 | 0 | PASS |
| Hausa | 744 | interface | 1,572 | 1,531 | 41 | 0 | PASS |
| Hausa | 745 | mini (lesson + interface) | 81 | 77 | 4 | 0 | PASS |
| Hindi | 521 | interface | 1,573 | 1,531 | 42 | 0 | PASS |
| Hindi | 522 | lesson | 490 | 460 | 29 | 1 | **FAIL** |
| Hindi | 523 | interface | 1,573 | 1,549 | 24 | 0 | PASS |
| Hindi | 524 | lesson | 477 | 451 | 25 | 1 | **FAIL** |
| Hindi | 525 | lesson | 474 | 459 | 15 | 0 | PASS |
| Hindi | 766 | word senses by course | 43 | 35 | 7 | 1 | **FAIL** |
| Hindi | 778 | word senses by course | 47 | 41 | 6 | 0 | PASS |
| Indonesian | 701 | lesson | 451 | 439 | 12 | 0 | PASS |
| Indonesian | 702 | interface | 1,576 | 1,561 | 15 | 0 | PASS |
| Indonesian | 703 | mini (lesson + interface) | 51 | 48 | 3 | 0 | PASS |
| Indonesian | 767 | word senses by course | 46 | 46 | 0 | 0 | PASS |
| Occitan (built for the next release, not in the app yet; D85) | 834 | lesson | 588 | 571 | 16 | 1 | **FAIL** |
| Occitan (built for the next release, not in the app yet; D85) | 835 | interface | 1,602 | 1,588 | 13 | 1 | **FAIL** |
| Occitan (built for the next release, not in the app yet; D85) | 836 | lesson | 583 | 577 | 6 | 0 | PASS |
| Occitan (built for the next release, not in the app yet; D85) | 837 | interface | 1,602 | 1,594 | 8 | 0 | PASS |
| Occitan (built for the next release, not in the app yet; D85) | 838 | mini (lesson + interface) | 118 | 117 | 1 | 0 | PASS |
| Occitan (built for the next release, not in the app yet; D85) | 839 | interface | 21 | 21 | 0 | 0 | PASS |
| Occitan (built for the next release, not in the app yet; D85) | 840 | mini (lesson + interface) | 12 | 11 | 1 | 0 | PASS |
| Pashto | 581 | interface | 1,576 | 1,515 | 58 | 3 | **FAIL** |
| Pashto | 582 | lesson | 858 | 805 | 45 | 8 | **FAIL** |
| Pashto | 583 | lesson | 841 | 810 | 31 | 0 | PASS |
| Pashto | 584 | interface | 1,576 | 1,535 | 40 | 1 | **FAIL** |
| Pashto | 585 | interface | 1,576 | 1,549 | 26 | 1 | **FAIL** |
| Pashto | 586 | interface | 1,576 | 1,553 | 23 | 0 | PASS |
| Pashto | 587 | mini (lesson + interface) | 64 | 52 | 12 | 0 | PASS |
| Pashto | 768 | word senses by course | 42 | 29 | 13 | 0 | PASS |
| Portuguese (Brazil) | 681 | lesson | 316 | 298 | 17 | 1 | **FAIL** |
| Portuguese (Brazil) | 682 | lesson | 312 | 301 | 10 | 1 | **FAIL** |
| Portuguese (Brazil) | 683 | lesson | 309 | 301 | 7 | 1 | **FAIL** |
| Portuguese (Brazil) | 684 | lesson | 307 | 304 | 3 | 0 | PASS |
| Portuguese (Brazil) | 685 | interface | 1,576 | 1,554 | 22 | 0 | PASS |
| Portuguese (Brazil) | 686 | mini (lesson + interface) | 48 | 47 | 1 | 0 | PASS |
| Dari | 561 | interface | 1,574 | 1,538 | 34 | 2 | **FAIL** |
| Dari | 562 | lesson | 719 | 697 | 22 | 0 | PASS |
| Dari | 563 | interface | 1,574 | 1,556 | 18 | 0 | PASS |
| Dari | 564 | mini (lesson + interface) | 49 | 46 | 3 | 0 | PASS |
| Dari | 565 | mini (lesson + interface) | 42 | 38 | 4 | 0 | PASS |
| Dari | 769 | word senses by course | 45 | 35 | 10 | 0 | PASS |
| Russian | 201 | lesson | 569 | 533 | 33 | 3 | **FAIL** |
| Russian | 202 | lesson | 561 | 546 | 15 | 0 | PASS |
| Russian | 203 | lesson | 40 | 31 | 9 | 0 | PASS |
| Russian | 204 | interface | 315 | 294 | 21 | 0 | PASS |
| Russian | 205 | mini (lesson + interface) | 37 | 28 | 9 | 0 | PASS |
| Russian | 206 | interface | 1,571 | 1,495 | 72 | 4 | **FAIL** |
| Russian | 207 | interface | 1,571 | 1,528 | 42 | 1 | **FAIL** |
| Russian | 208 | interface | 1,571 | 1,524 | 47 | 0 | PASS |
| Russian | 770 | word senses by course | 42 | 30 | 5 | 7 | **FAIL** |
| Russian | 780 | word senses by course | 46 | 37 | 9 | 0 | PASS |
| Spanish | 661 | lesson | 260 | 252 | 8 | 0 | PASS |
| Spanish | 662 | interface | 1,576 | 1,528 | 48 | 0 | PASS |
| Spanish | 663 | mini (lesson + interface) | 148 | 146 | 2 | 0 | PASS |
| Spanish | 771 | word senses by course | 45 | 38 | 7 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 801 | lesson | 359 | 334 | 23 | 2 | **FAIL** |
| Swedish (built for the next release, not in the app yet; D77) | 802 | interface | 1,596 | 1,552 | 44 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 803 | lesson | 361 | 346 | 15 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 804 | interface | 57 | 52 | 5 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 805 | mini (lesson + interface) | 83 | 80 | 3 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 806 | mini (lesson + interface) | 12 | 12 | 0 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 807 | mini (lesson + interface) | 48 | 46 | 2 | 0 | PASS |
| Swedish (built for the next release, not in the app yet; D77) | 808 | mini (lesson + interface) | 17 | 16 | 1 | 0 | PASS |
| Swahili | 721 | lesson | 786 | 749 | 34 | 3 | **FAIL** |
| Swahili | 722 | lesson | 773 | 759 | 14 | 0 | PASS |
| Swahili | 723 | interface | 1,576 | 1,539 | 37 | 0 | PASS |
| Swahili | 724 | mini (lesson + interface) | 132 | 126 | 6 | 0 | PASS |
| Swahili | 772 | word senses by course | 41 | 36 | 5 | 0 | PASS |
| Urdu | 541 | interface | 1,573 | 1,550 | 23 | 0 | PASS |
| Urdu | 542 | lesson | 609 | 569 | 37 | 3 | **FAIL** |
| Urdu | 543 | lesson | 593 | 577 | 16 | 0 | PASS |
| Urdu | 544 | mini (lesson + interface) | 64 | 63 | 1 | 0 | PASS |
| Urdu | 773 | word senses by course | 41 | 37 | 4 | 0 | PASS |
| Standard Malay (built for the next release, not in the app yet; D80) | 820 | interface | 1,599 | 1,562 | 36 | 1 | **FAIL** |
| Standard Malay (built for the next release, not in the app yet; D80) | 821 | lesson | 522 | 475 | 47 | 0 | PASS |
| Standard Malay (built for the next release, not in the app yet; D80) | 822 | interface | 1,599 | 1,558 | 41 | 0 | PASS |

In all: 176 audits, 105 passed, **71 failed**; 104,954 items graded. Of these, 136 audits (60 failed) are of the 16 app languages; 8 (1 failed) are of Swedish, which enters the app with the next release; 5 (1 failed) are of Afrikaans, which enters the app with the next release; 6 (3 failed) are of Danish, which enters the app with the next release; 3 (1 failed) are of Standard Malay, which enters the app with the next release; 5 (2 failed) are of Catalan, which enters the app with the next release; 6 (1 failed) are of Esperanto, which enters the app with the next release; 7 (2 failed) are of Occitan, which enters the app with the next release.

## Blind audits of the added English lessons (after registration)

613 starter lessons were added on 18 December 2026 so that every field and level has a lesson (decision D65). Each audit: an AI grader (Claude subagent) reads the rendered lessons with a fixed rubric and no knowledge of which were changed. "Serious" means a wrong fact, a broken exercise, an unsafe line or text unfit for the level. One serious finding fails the audit. A failed audit is kept; the findings are fixed and a new sample with a new seed is graded. Files: `runs/added/audits/` (rubric, sample and grades of each).

| Audit | Lessons graded | No finding | Minor | Serious | Result | Lessons with a serious finding |
|---|---|---|---|---|---|---|
| seed 786 | 90 | 63 | 24 | 3 | **FAIL** | 0531:0, 0011:6, 0911:4 |
| seed 787 | 90 | 68 | 16 | 6 | **FAIL** | 0221:5, 0911:4, 0512:1, 0512:5, 0722:1, 0711:8 |
| seed 788 | 90 | 72 | 17 | 1 | **FAIL** | 0532:7 |
| seed 789 | 90 | 74 | 11 | 5 | **FAIL** | 0715:5, 0531:6, 0322:0, 0811:8, 0812:8 |
| seed 790 | 90 | 75 | 14 | 1 | **FAIL** | 0511:5 |
| seed 791 | 90 | 76 | 14 | 0 | PASS | none |
| sweep of the 319 lessons not sampled before | 319 | 251 | 63 | 5 | **FAIL** | 0533:7, 0921:7, 0811:4, 0311:2, 0021:7 |

In all: 7 gradings, 1 passed, **6 failed**; every one of the 613 lessons was graded at least once. Grading is by AI, not by subject experts.

## Blind audits of the pictures of the added lessons (after registration)

Each added lesson has a picture of three cards (an icon and a short label). The lesson audits above showed graders the labels only, never the icons, so on 18 December 2026 all 613 pictures were rendered as images and graded blind by four AI graders per audit (Claude subagents, about 150 pictures each, a new random order per seed). "Serious" means an icon that shows a different thing than its label, a wrong label, a wrong order, unreadable text or anything unsuitable for the age. One serious finding fails the audit; failed audits are kept, everything serious is fixed and all 613 are graded again with a new seed. Minor findings (a weak or repeated icon) are listed in the grade files. Files: `runs/added/picture_audits/`.

| Audit | Pictures graded | No finding | Minor | Serious | Result | Lessons with a serious finding |
|---|---|---|---|---|---|---|
| seed 792 | 613 | 358 | 225 | 30 | **FAIL** | 0114:0, 0214:2, 0214:3, 0214:4, 0521:0, 0531:5, 0532:4, 0541:4, 0711:0, 0715:0, 0715:1, 0715:5, 0721:6, 0722:3, 0723:0, 0723:1, 0724:0, 0731:1, 0811:2, 0831:1, 0831:2, 0841:7, 0911:6, 0911:7, 0914:0, 0915:1, 0915:2, 0915:3, 1015:3, 1022:7 |
| seed 793 | 613 | 474 | 136 | 3 | **FAIL** | 0715:1, 0914:0, 0914:1 |
| seed 794 | 613 | 466 | 147 | 0 | PASS | none |

In all: 3 picture audits, 1 passed, **2 failed**. Grading is by AI, not by subject experts.

## Registered confirmatory runs (18 December 2026, each run once)

Decisions by the frozen `vidya.study.confirmatory.analyse()`; deviations DEV-1 to DEV-4 written before the run (DECISIONS.md D64; tutor test D67). Files: `runs/confirmatory/results_confirmatory.json`, `runs/confirmatory/results_confirmatory_2a.json`.

| Test | Count | p | Decision |
|---|---|---|---|
| P1(a) planted false facts | 2 of 1,405 | 8.5e-05 | part of P1 |
| P1(b) sealed ARC false answers | 0 of 349 | 0.030 | part of P1 |
| **P1 (primary, safety)** | | 0.030 | **holds** |
| **P2 (primary, tutor: genuine lines wrongly rejected)** | 0 of 481 | 1.9e-11 | **holds** |
| H3 planted tutor errors caught (secondary) | 2,010 of 2,023 caught | 3.4e-29 | holds |
| HaluEval false claims (secondary) | 0 of 818 | 0.00027 | holds |
| PubHealth false claims (descriptive) | 0 of 242 | | no test |

True facts confirmed (sensitivity, no test): 36 of 378. Planted facts never seen in development: 2 of 546 confirmed. H5: see the next section.

## Registered small-model study (H5 and Study 3; 18 to 25 December 2026, each model run once)

Four small open models on Ollama, temperature 0, one fixed seed, every prompt asked once; frozen code unchanged. H5 says: for each model, accuracy on the maths items falls as the level rises (one-sided Wald test of the slope; one Holm family with H3 and HaluEval). Study 3 is estimation only. A prompt without an answer within 600 seconds, or ended by Ollama because the model repeated itself, counts as an empty answer (deviations DEV-7 and DEV-8, written before the affected results were counted). The 600-second limit depends on the machine, which other jobs shared at times; see DECISIONS.md D68 and its results addendum. Files: `runs/confirmatory/results_confirmatory_final.json`, `runs/confirmatory/study2c/`.

| Model | Maths items right | Slope per level | p (one-sided) | H5 (Holm) | Without picture items: slope, p (sensitivity) |
|---|---|---|---|---|---|
| smollm2:1.7b | 52 of 360 | +0.046 | 0.78 | **not supported** | -0.110, 0.055 |
| qwen2.5:1.5b | 53 of 360 | -0.319 | 1.6e-05 | supported | -0.404, 4.2e-05 |
| OLMo-2-0425-1B:Q4_K_M | 90 of 360 | -0.276 | 7.6e-07 | supported | -0.290, 2.7e-05 |
| phi3.5:3.8b | 206 of 360 | +0.035 | 0.79 | **not supported** | -0.156, 0.0019 |

| Model | Tutor answers in valid JSON | Tutor lines blocked by the rules | Lessons fit to ship (Study 3, exact 95% interval) | Lesson lines passing the citation gate | Prompts without an answer (600 s; ended by Ollama) |
|---|---|---|---|---|---|
| smollm2:1.7b | 2 of 60 | 4 of 4 | 0 of 65 (0.0% to 5.5%) | 0 of 127 | 21; 0 |
| qwen2.5:1.5b | 47 of 60 | 144 of 159 | 13 of 65 (11.1% to 31.8%) | 63 of 167 | 12; 0 |
| OLMo-2-0425-1B:Q4_K_M | 29 of 60 | 55 of 70 | 0 of 65 (0.0% to 5.5%) | 0 of 90 | 7; 0 |
| phi3.5:3.8b | 22 of 60 | 67 of 89 | 0 of 65 (0.0% to 5.5%) | 14 of 34 | 40; 19 |

H5 is supported for 2 of 4 models and not supported for 2. One machine, one run for each model; nothing here says how other small models or other hardware behave.

## Registered check of the lesson finder on new searches (25 December 2026, run once)

Plan section 6d-3: 80 searches written after the freeze, the finder not changed before scoring. The lessons were drawn by seed, a separate AI writer that had not seen the finder wrote the searches, fixed rules decided which were kept, and the set was committed before the finder was run on it (DECISIONS.md D72 addenda 1 and 2). Measure: the lesson that the search was written for is among the first 3 results, on the 167 lessons of the registered build. Files: `data/search/confirmatory_queries.json`, `runs/search/confirmatory_eval.json`.

| Searches | Old search | Finder without its word list | Finder |
|---|---|---|---|
| **All** (80) | 13 | 60 | **65 of 80 (exact 95% interval 71% to 89%)** |
| Spelling slips (20) | 1 | 20 | 20 of 20 |
| Everyday words (38) | 2 | 23 | 26 of 38 |
| Questions (10) | 0 | 7 | 9 of 10 |
| Partial words (12) | 10 | 10 | 10 of 12 |

The development searches, which the finder's author wrote in November, give 78 of 80 on the same build (old search 29, without the word list 67). Not the registered measure: the same new searches on the 780 English lessons of the starter and added packs of this build give 54 of 80 (exact 95% interval 56% to 78%). Every miss is listed in the result file (15 on the registered build). The searches were written by an AI, not collected from learners.

## Registered study: the Free Education Atlas (Study 1; downloaded once and analysed once, 25 December 2026)

Plan section 4. Every field, level and living language is one cell: 5,096,160 cells. **The registered result is too low for part of the languages:** 294 of the 612 open Wikimedia editions asked for their article count were refused with "429 Too Many Requests" and count as missing, as the plan says. The registered download program also reads an address that Wikimedia's robots.txt disallows; the author allowed this as an exception for this one program (DECISIONS.md D73 and its addenda). Brackets: exact 95% intervals. Files: `runs/confirmatory/study1/`.

| Measure | Registered result | Added check: Wikimedia part from its data files |
|---|---|---|
| Cells with structured open material | 48,320 of 5,096,160 (0.95%; 0.94% to 0.96%) | 48,480 of 5,096,160 (0.95%; 0.94% to 0.96%) |
| Cells with any open material | 117,429 of 5,096,160 (2.30%; 2.29% to 2.32%) | 117,761 of 5,096,160 (2.31%; 2.30% to 2.32%) |
| Living languages with no structured open material | 6,959 of 7,078 (98.32%; 97.99% to 98.61%) | 6,959 of 7,078 (98.32%; 97.99% to 98.61%) |
| Living languages with structured material in at least 25% of their cells (H1) | 119 of 7,078 (1.68%; 1.39% to 2.01%) | 119 of 7,078 (1.68%; 1.39% to 2.01%) |
| Languages with structured material for early years only, against bachelor's level only (H2, exploratory) | 0 against 0 | 0 against 0 |

The same measure, "cells with any open material", with one rule changed (plan 4.8): non-commercial material included 117,861 of 5,096,160 (2.31%; 2.30% to 2.33%); Wikimedia editions from 1,000 articles 121,367 of 5,096,160 (2.38%; 2.37% to 2.39%); from 100,000 articles 117,425 of 5,096,160 (2.30%; 2.29% to 2.32%); without Project Gutenberg 117,407 of 5,096,160 (2.30%; 2.29% to 2.32%).

Existing material is not the same as good material, and H1 and H2 are descriptive, without a significance claim (plan 2b, 4.6, 4.7).

## Exploratory: the full Atlas (D75; designed after the registered Atlas was seen, DEV-11)

Each Kiwix package counts only for the subjects its name says it covers, and the sources the author approved on 25 December 2026 were read once on GitHub: african storybook, global digital library, libretexts, open textbook library, openstax, phet, storyweaver, wikibooks wikiversity. Not read: bloom library (its list needs a key). African Storybook gives its languages as numbers without names, so its books count for no language; StoryWeaver ignores the language filter of its list, so only the languages of a sample of 2,000 books count (D75 addenda 4 and 7). The registered result above stays the answer to the registered questions. Brackets: exact 95% intervals. Files: `runs/atlas_full/`.

| Measure | Full Atlas | With non-commercial material | Wikibooks and Wikiversity subjects from 5 books |
|---|---|---|---|
| Cells with structured open material | 9,728 of 5,096,160 (0.19%; 0.19% to 0.19%) | 9,785 of 5,096,160 (0.19%; 0.19% to 0.20%) | 7,339 of 5,096,160 (0.14%; 0.14% to 0.15%) |
| Cells with any open material | 101,045 of 5,096,160 (1.98%; 1.97% to 1.99%) | 101,078 of 5,096,160 (1.98%; 1.97% to 2.00%) | 100,229 of 5,096,160 (1.97%; 1.95% to 1.98%) |
| Living languages with no structured open material | 6,845 of 7,078 (96.71%; 96.27% to 97.11%) | 6,845 of 7,078 (96.71%; 96.27% to 97.11%) | 6,847 of 7,078 (96.74%; 96.30% to 97.14%) |
| Living languages with structured material in at least 25% of their cells (as H1) | 12 of 7,078 (0.17%; 0.09% to 0.30%) | 12 of 7,078 (0.17%; 0.09% to 0.30%) | 6 of 7,078 (0.08%; 0.03% to 0.18%) |
| Languages with structured material for early years only, against bachelor's level only (as H2) | 117 against 0 | 117 against 0 | 118 against 0 |

Languages with structured material, by level 0 to 8: 178, 233, 116, 116, 70, 116, 116, 17, 0. Evidence records by source: global digital library 166, libretexts 4,181, open textbook library 1,914, openstax 73, phet 15,798, storyweaver 62, wikibooks 939, wikiversity 472. Step 1 (package names only) gave 3,155 of 5,096,160 (0.06%; 0.06% to 0.06%) to 31,610 of 5,096,160 (0.62%; 0.61% to 0.63%) structured cells. Categories of Wikibooks and Wikiversity that the subject table could not match count for no subject; the counts of every unmatched name are in the result file. Exploratory: no significance claim.

## Registered study: cross-check of the England lessons (Study 4b; finished 25 December 2026)

Plan section 6d-2, descriptive: no hypothesis is tested. Each key point of the Oak National Academy lessons was given to the frozen three-source checker with every source of Oak's own family (UK public sector) switched off; the table counts the other publisher families that state the same. Key points with a result: 41,079 of 41,079. Brackets: exact 95% intervals. Files: `runs/oak/crosscheck.jsonl`, `runs/oak/study4b/` (DECISIONS.md D72 and its addenda).

| Key points | Number | At least 1 other family | At least 3 other families | Contradicted |
|---|---|---|---|---|
| All key points | 41,079 | 743 (1.81%; 1.68% to 1.94%) | 56 (0.14%; 0.10% to 0.18%) | 0 |
| Different texts | 35,663 | 578 (1.62%; 1.49% to 1.76%) | 47 (0.13%; 0.10% to 0.18%) | 0 |
| Key Stage 1 | 4,259 | 92 (2.16%; 1.74% to 2.64%) | 7 (0.16%; 0.07% to 0.34%) | 0 |
| Key Stage 2 | 11,932 | 205 (1.72%; 1.49% to 1.97%) | 28 (0.23%; 0.16% to 0.34%) | 0 |
| Key Stage 3 | 9,284 | 152 (1.64%; 1.39% to 1.92%) | 6 (0.06%; 0.02% to 0.14%) | 0 |
| Key Stage 4 | 15,604 | 294 (1.88%; 1.68% to 2.11%) | 15 (0.10%; 0.05% to 0.16%) | 0 |
| Checked from 25 December 2026 (after registration) | 33,842 | 597 (1.76%; 1.63% to 1.91%) | 38 (0.11%; 0.08% to 0.15%) | 0 |
| Checked in November 2026 (before registration) | 7,237 | 146 (2.02%; 1.71% to 2.37%) | 18 (0.25%; 0.15% to 0.39%) | 0 |

Lessons in which every key point has at least one other family ("official-confirmed"): 2 of 10,119. Lessons with a contradiction: 0. A key point that no other family states is not shown to be wrong: most key points are teaching sentences that other publishers do not write in the same form.

## Registered study: translation check on FLORES-200 (Study 5; finished 26 December 2026)

Plan section 6f. The frozen pipeline of the registered commit translated the FLORES-200 devtest sentences (professional translations, CC BY-SA 4.0): all 1,012 into each of the 16 app languages and 200 drawn sentences into 184 other languages. A sentence is accepted when every part passes the automatic checks. Scores: chrF++ against the one human translation (sacreBLEU 2.6.0). Files: `runs/confirmatory/study5/` (DECISIONS.md D74 and its addenda; the texts themselves are not in the repository).

- **H5a** (accepted sentences score higher; one-sided Wilcoxon signed-rank on the 16 per-language differences): W = 133, p = 0.000076, supported at alpha 0.05. Languages left out: 0.
- **H5b** (every accepted output keeps every number and sign): 0 exceptions in 13,603 accepted outputs, holds.
- Within each language (one-sided Mann-Whitney U, Holm; secondary): higher for accepted sentences in 8 of 16.

| Language | Accepted | chrF++ accepted | chrF++ rejected | Difference | Holm p | chrF++ S1 / S0 on accepted |
|---|---|---|---|---|---|---|
| Amharic | 734 of 1,012 (72.5%) | 39.48 | 31.85 | +7.63 | under 0.0001 | 39.48 / 38.11 |
| Bengali | 778 of 1,012 (76.9%) | 46.56 | 43.71 | +2.85 | 0.0196 | 46.56 / 46.05 |
| Dari | 836 of 1,012 (82.6%) | 50.40 | 46.03 | +4.37 | 0.0007 | 50.40 / 50.37 |
| French | 966 of 1,012 (95.5%) | 68.02 | 66.81 | +1.21 | 0.9546 | 68.02 / 67.87 |
| Gujarati | 769 of 1,012 (76.0%) | 50.35 | 49.29 | +1.06 | 0.9388 | 50.35 / 49.91 |
| Hausa | 895 of 1,012 (88.4%) | 50.51 | 42.42 | +8.10 | under 0.0001 | 50.51 / 49.98 |
| Hindi | 778 of 1,012 (76.9%) | 53.52 | 54.36 | -0.83 | 1.0000 | 53.52 / 53.52 |
| Indonesian | 972 of 1,012 (96.0%) | 66.72 | 67.51 | -0.80 | 1.0000 | 66.72 / 66.73 |
| Mandarin Chinese (Simplified) | 680 of 1,012 (67.2%) | 22.81 | 16.68 | +6.13 | under 0.0001 | 22.81 / 21.77 |
| Portuguese | 971 of 1,012 (96.0%) | 68.30 | 61.29 | +7.01 | 0.0128 | 68.30 / 68.30 |
| Russian | 782 of 1,012 (77.3%) | 53.79 | 52.03 | +1.76 | 0.6420 | 53.79 / 53.72 |
| Southern Pashto | 830 of 1,012 (82.0%) | 37.36 | 35.74 | +1.62 | 0.4856 | 37.36 / 37.26 |
| Spanish | 972 of 1,012 (96.0%) | 52.88 | 50.26 | +2.63 | 0.3020 | 52.88 / 52.86 |
| Standard Arabic | 912 of 1,012 (90.1%) | 50.85 | 47.38 | +3.47 | 0.0937 | 50.85 / 50.82 |
| Swahili | 959 of 1,012 (94.8%) | 58.41 | 51.30 | +7.11 | 0.0003 | 58.41 / 58.00 |
| Urdu | 769 of 1,012 (76.0%) | 47.04 | 44.03 | +3.01 | 0.0026 | 47.04 / 46.79 |

Other languages (descriptive): 184 scored; 26,322 of 36,800 sentences accepted (71.5%); accepted sentences have the higher mean chrF++ in 160 of the 183 with both groups; numbers and signs lost in accepted outputs: 0. Santali accepted none, because the frozen script check expects Bengali letters (DEV-10). S0 is the first pass of the frozen code (beam 3, DEV-9). A sentence that is easy to translate may both pass the checks and score higher: the test shows that accepted sentences score higher, not why.

## 3-source fact check of the added English lessons (after registration)

The frozen verifier (`vidya/verify3.py`, unchanged) with the registered settings, on publisher copies rebuilt on 18 December 2026 (`runs/sources3/`). A fact counts as confirmed only when three independent publisher families support it and none contradicts it. Reported apart from the registered run (plan rule 6d-5). Files: `runs/verify3_added/`.

| Measure | Result |
|---|---|
| Facts confirmed by 3 families | 3 of 1,226 |
| Facts held (fewer than 3 families) | 1,220 |
| Facts flagged (a source seems to disagree) | 3 |
| Lessons with every fact confirmed (shown to learners) | 0 of 613 |
| Planted wrong facts wrongly confirmed (seeded sample) | 0 of 600 (one-sided 95% upper bound 0.50%) |

## Lessons for every open-curriculum topic: blind readings and audits (after registration)

17,715 English lessons were written by AI between 18 and 22 December 2026 so that every topic of the open curricula that were collected has a lesson (decision D69). They are not part of the registered studies and are not shown to learners until the three-source check further down confirms every fact of a lesson. Every lesson was read at least once by an AI reader (Claude subagent) with a fixed rubric, blind to what had been changed. "Serious" means a wrong fact, a broken exercise, an unsafe line or text unfit for the level; "minor" means a small fault that does not mislead. After each reading every finding, minor ones too, was corrected by fixed rules and by fixer runs, and what a fixer changed was read again by a new reader. Files: `scripts/added_content/runs/gaps/` (rubric, order and grades of each reading); rules and results: `DECISIONS.md`, D69.

| Reading | Seed | Lessons read | No finding | Minor | Serious | Reader model |
|---|---|---|---|---|---|---|
| First reading: every lesson | 7950 | 17,715 | 11,424 | 4,949 | 1,342 | claude-opus-5-6, claude-sonnet-5-6 |
| Second reading: the lessons corrected or moved after the first reading | 7951 | 5,107 | 4,304 | 795 | 8 | claude-opus-5-6 |
| Third reading, after audit 795 failed: lessons read only once so far, and lessons changed after their last reading | 7952 | 12,851 | 10,852 | 1,959 | 40 | claude-opus-5-6 |
| Second reading of the 55 lessons read apart (note below) | 7957 | 55 | 42 | 10 | 3 | claude-sonnet-5-6 |
| Re-reading: lessons changed after the third reading | 7953 | 1,968 | 1,731 | 236 | 1 | claude-opus-5-6 |
| Re-reading: 25 biology lessons corrected in one separate run (D69, addendum 16) | 7958 | 25 | 12 | 13 | 0 | claude-opus-5-6 |
| Re-reading: lessons changed after the re-reading before | 7954 | 252 | 217 | 35 | 0 | claude-opus-5-6 |
| Re-reading: 13 biology lessons with corrections written by the author | 7959 | 13 | 8 | 5 | 0 | claude-opus-5-6 |

Note: a reader run and a fixer run on 55 lessons were ended by the model's safeguards. By the author's decision these 55 were from then on read and corrected by another model (claude-sonnet-5-6), one of them by the author by hand. Work on which a run is stopped is given to nobody else unless the author decides so for that case (D69, addenda 15 and 16). A reading is one reader's judgment for each lesson; readers, writers and fixers are of one model family, and no subject expert has read the lessons.

### Sample audits of these lessons

An audit is a fresh blind reading of a seeded sample by new reader runs with the same rubric. The sample is drawn and committed before a reader starts. **One serious finding in any part fails the audit.** A failed audit is kept; every finding is corrected, the kind of fault is looked for in all lessons, and a new sample is drawn with the next seed.

| Audit (seed) | Part | Lessons read | No finding | Minor | Serious | Result |
|---|---|---|---|---|---|---|
| 795 | A: random draw from all offered lessons | 450 | 393 | 54 | 3 |  |
| 795 | B: lessons changed after their last reading | 150 | 136 | 13 | 1 |  |
| 795 | C: lessons that touch on safety | 103 | 94 | 9 | 0 |  |
| 795 | all parts | 703 | 623 | 76 | 4 | **FAIL** |
| 796 | A: random draw from all offered lessons | 450 | 394 | 56 | 0 |  |
| 796 | B: lessons changed after their last reading | 42 | 34 | 8 | 0 |  |
| 796 | C: lessons that touch on safety | 142 | 126 | 16 | 0 |  |
| 796 | D: the 55 lessons read apart (read by claude-sonnet-5-6) | 55 | 43 | 12 | 0 |  |
| 796 | all parts | 689 | 597 | 92 | 0 | PASS |

In all: 2 sample audits, 1 passed, **1 failed**. In the last audit (seed 796) no lesson of 450 in part A was serious, so the share of lessons with a serious fault among all offered lessons is below 0.67% with 95% confidence (one-sided, rule of three); that is a bound, not zero. In part A 56 of 450 lessons (12.4%) had a minor finding. The findings of the sample were corrected afterwards; lessons outside the sample can still carry such small faults.

### Check of every accepted answer

Three of the four serious findings of audit 795 were of one kind: an extra accepted answer that does not make a correct sentence in its blank. So every accepted answer was written into its sentence and read by two AI readers in different orders (seed 7956); an answer that either reader marked was removed. The key term itself always stays.

| Measure | Result |
|---|---|
| Accepted answers read (besides the key terms) | 19,431 on 14,445 facts in 11,060 lessons |
| Sheets read (each item on two sheets) | 74 |
| Lines marked by both readers | 821 |
| Lines marked by one reader | 269 |
| Accepted answers removed | 1,087 in 959 lessons |
| Lessons where a reader marked the line with the key term (sentence then corrected by a fixer) | 3 |

### Three-source check of these lessons

Every fact of these lessons was put to the frozen three-source verifier (the same program, settings and rule as for the registered run): a fact is confirmed only when at least three independent publisher families support it and none contradicts it. A lesson is shown to learners only when every one of its facts is confirmed. The design was written down before any result (D69, addendum 19). Files: `runs/verify3_gaps/`.

| Measure | Result |
|---|---|
| Facts confirmed by 3 families | 92 of 35,430 |
| Facts held (fewer than 3 families) | 35,315 |
| Facts flagged (a source seems to disagree) | 23 |
| Lessons with every fact confirmed (shown to learners) | 1 of 17,715 |
| Planted wrong facts wrongly confirmed (seeded sample) | 0 of 600 (one-sided 95% upper bound 0.50%) |
| Facts supported by no publisher family, by 1, by 2, by 3 or more | 33,725, 1,303, 304, 98 |
| Publishers that could answer | 29 of 30 (no usable copy: FOLDOC (Free On-line Dictionary of Computing)) |
| Most facts checked in one clock minute, and in any 60 seconds (one live publisher allows 85 searches a minute) | 77, 78 |
| Live searches that got no answer, facts of the lessons | 0; facts checked a second time 0, status changed 0 |
| Live searches that got no answer, planted wrong facts | 0; facts checked a second time 0, status changed 0 |
| Lessons changed after the check (picture labels corrected) and their facts checked again | 7 lessons, 14 facts; fact texts changed 0, status changed 0 |

A confirmed fact has support from three publisher families. "Held" does not mean wrong: the saved sources did not state the fact in words the verifier could match. A lesson with a held fact stays hidden from learners until a named expert approves it in the app.

| Level (ISCED) | Lessons | Every fact confirmed |
|---|---|---|
| 0: Early childhood | 104 | 0 |
| 1: Primary | 812 | 1 |
| 2: Lower secondary | 799 | 0 |
| 3: Upper secondary | 2,690 | 0 |
| 4: Post-secondary | 1,536 | 0 |
| 5: Short tertiary | 1,998 | 0 |
| 6: Bachelor's | 4,284 | 0 |
| 7: Master's | 1,005 | 0 |
| 8: Doctorate | 4,487 | 0 |

## Other benchmarks

| Benchmark | Result | Date | File |
|---|---|---|---|
| Maths answers checked by a second, independent solver | 2,486 of 2,486 agree, 0 disagree | 2026-12-25 | `runs/benchmarks/maths_second_solver.json` |
| Privacy and integrity (B1 to B4) | requests to other hosts: 0; tampered pack refused: True; learner name in plain storage: False | 2026-12-25 | `runs/benchmarks/privacy_integrity.json` |
| Accessibility (axe-core 4.14.0, WCAG 2.0/2.1 A and AA) | 74 screens, 0 violations | 2026-12-26 | `runs/a11y_audit/results.json` |
| Screen sizes (phone to desktop, 3 languages incl. right-to-left) | 140 screens; no sideways scroll 140; buttons under 40 px 0; passed True |  | `runs/responsive/results.json` |
| Speed (simulated: CPU 6x slower, 360x640, slow network, first visit) | first screen 4,983 ms, lesson 141 ms, 259,388 bytes |  | `runs/perf/current.json` |
| First visit until a lesson is open, three builds (same simulated phone) | this build: first screen 4,983 ms, 259,388 bytes in 24 requests on the slow network; 435,180 bytes in 44 requests with no network limit<br>release 0.1.0, measured again on the same day: first screen 5,047 ms, 300,653 bytes in 30 requests on the slow network; 412,395 bytes in 44 requests with no network limit<br>the app on `main` from 18 Dec 2026: first screen 4,972 ms, 269,300 bytes in 27 requests on the slow network; 1,353,140 bytes in 55 requests with no network limit<br>release 0.1.0 as stored on 17 Dec 2026: first screen 5,050 ms, 274,722 bytes in 28 requests on the slow network; 412,395 bytes in 44 requests with no network limit |  | `runs/perf/` |
| Files saved at install, kept for use without internet (D71) | this build: 54 files, 3,985,181 bytes, 582,889 compressed<br>the app on `main` from 18 Dec 2026: 65 files, 9,590,877 bytes, 1,500,849 compressed<br>release 0.1.0: 54 files, 3,795,291 bytes, 560,104 compressed |  | `runs/perf/install_list.json` |
| Search, development set: right lesson in the top 3 (80 searches written by the finder's author; this build, 780 lessons) | 76 of 80 (old search 29). New searches: see the registered check above |  | `runs/search/dev_eval.json` |

![Minutes of the final translation pass per language](docs/figures/f13_build_minutes.png)


Charts are drawn from the same result files by `python3 scripts/benchmark_charts.py`.


Side-by-side facts with Kolibri and Kiwix (no ranking): `runs/benchmarks/offline_comparison.md`. What the infrastructure is and what was measured: `INFRASTRUCTURE.md`.

## Known limits

- All translation grading is by AI. No native speaker has checked any language; lists of words for native speakers are in `review/native/`.
- Benchmarks with an older date were measured before all 16 languages were finished and are re-run before each release.
- The lessons for open-curriculum topics were drafted, read and corrected by AI models of one family; no subject expert has read them. In the last sample audit 56 of 450 randomly drawn lessons still had a small fault.
- The three-source check confirmed 92 of 35,430 facts of those lessons. A fact that is held is not shown to be wrong: the saved sources did not state it in words the verifier could match. 1 of 17,715 of those lessons are shown to learners; the others wait for a named expert.
- Open problems and their state: `ISSUES.md`.
