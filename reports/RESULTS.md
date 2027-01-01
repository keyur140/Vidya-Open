# Vidya Open: Results report

Version 0.1.0 · verifier verifier/3 · seed 20261111 · generated 2026-12-17 21:41 UTC

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK. *Conducted independently; not an official Brunel University London project.* Sole author.

> **Status label:** EXPLORATORY / DEVELOPMENT. Nothing here is confirmatory until the OSF preregistration is frozen. Verifier rules were changed during development (decisions D1–D3 in DECISIONS.md); the numbers below are after those changes.

## In plain words (for everyone)

*No technical knowledge needed. The detailed, technical sections follow below.*

**What is this?** Vidya Open is a free learning app that works without internet. Anyone, of any age, can learn a subject from the very first step to an advanced level, on a phone or computer, at no cost. This document reports how well its safety checks work.

**What is inside right now?** 19 starter subjects with 167 lessons written for Vidya Open, each with a picture, plus 51 England national curriculum courses with 10,119 lessons and 77,143 quiz questions from Oak National Academy, 10,286 lessons in all. Every lesson can be read as Standard, Easy words or Go deeper, with quizzes after each lesson, unit and level tests with an 80% pass mark, and 2,486 maths exercises. All 80 subject areas of the world's education list (UNESCO) are mapped, so new subjects slot in.

**Are the maths answers right?** Every maths answer was worked out twice, by two separate computer methods. They agreed on 2,486 of 2,486 answers (all of them).

**Are the facts in other subjects checked?** Yes, very strictly. A fact is shown to learners only when 3 independent publisher families (for example Wikipedia, OpenStax textbooks, the US government's science agencies, the United Nations, Princeton's dictionary) each say the same thing in one clear sentence. Small open AI models compare the meaning; they only judge, they never write. As a fire drill we planted 1,397 false facts, including tricky ones ('not' added, protons swapped for electrons, the wrong unit); 1 of them got through: a circular sentence ('the average climate of a place is its climate'). Our own rule, written before the test, says zero means zero, so we report this as a fail and have added a guard for the next test. Three different AI judges must all agree, because each one alone was fooled by some traps. The honest downside: only 24 of 378 true facts passed, because only a few publishers that we can read cover every subject, and the checker refuses anything it is not sure about. Facts that have not passed stay hidden from learners until three publisher families or a named human expert confirm them (teachers can preview them). It is better to show less than to teach something wrong.

**Which languages can people learn in?** English, plus 16 more languages: Gujarati, Amharic, Arabic, Bengali, Chinese (Mandarin), Dari, French, Hausa, Hindi, Indonesian, Pashto, Portuguese (Brazil), Russian, Spanish, Swahili and Urdu. An open translation model that our own code runs made the first draft. Then an AI reviewer checked every lesson sentence and every button text one by one and rewrote the ones that were wrong, using a word list for each language so the same word is used everywhere. Separate AI graders, who did not know which texts had been changed, then checked samples in "blind audits"; a language counts as done only after an audit with 0 serious errors. 136 audits were run; 60 of them failed, every finding was fixed and a new audit was run each time (all are listed in BENCHMARKS.md). A lesson is shown in a language only if every one of its sentences passed; today all 161 lessons are shown in every one of the 16 languages. Buttons and menus are 99–100% translated; the few left are the same in every language (such as "{0} MB"). Counted words follow each language's plural rules. No native speaker has checked any of it yet, so every language carries the 🟡 label; the word choices a native speaker should look at first are listed per language. Right-to-left languages such as Arabic, Urdu, Dari and Pashto mirror the whole page.

**What if two countries teach the same topic differently?** Both lessons stay, as country views, and are compared point by point. In this build 41,314 key points were compared between Vidya Open's own lessons and England's; 0 were lost (the build fails if any is lost). 139 possible disagreements were found and kept for teachers to review; on reading them they were different true facts, not real conflicts, so 0 are shown to learners. History and politics would be shown as perspectives, never decided by the app.

**Was the fact checker tested on mistakes it did not write?** Yes. On school-science exam claims written by other people (practice part), it let through 0 of 95 false claims, but also only 1 of 91 true ones: it is very strict, protecting learners from false facts at the cost of hiding most true text it did not help write. 80% of these claims are locked until the research plan is frozen, then run once.

**What are "Easy words" and "Go deeper"?** Every lesson can be read three ways. Standard is the lesson as written. Easy words adds a simpler version of some sentences, with the lesson's exact words always shown right underneath. Three AI checkers compare each simpler sentence with the original (same numbers, same subject words, really easier), but a spot check found they can miss a change, so the simpler version is a reading help and the exact words are the checked version. Go deeper puts the lesson's own key words, common mistakes and questions next to each point; it never adds new text. The app can open lessons in easier words automatically when a lesson is above the learner's age.

**Can I choose exactly which lessons to study or test?** Yes. "Filter & test" lets you choose by subject, age, curriculum, school year, exam board, length, reading level, questions, pictures, language and your progress. Each choice shows how many lessons it gives. You can save a filter, start the first lesson, or make a test from the results, with a time limit if you like, or a test of only the questions you got wrong before. It all works offline.

**How does it help me remember?** Questions you get wrong come back after 1 day, then 3, then 7, until you get them right twice in a row; at most 10 come back at a time, so missing a few days never leaves a big pile. Long lessons show how far you are ("Key point 2 of 5"). With "Explain it back" you can try each point in your own words first, then see the lesson's sentence and rate yourself; that rating is private and never changes your progress. When you open a lesson, one warm-up question from the previous lesson helps you remember; you can skip it. Planned next: "Spot it in real life" challenges, once their facts pass the three-source check.

**What happens when I finish a lesson?** Each lesson ends with a short Finish card: how many questions you answered and got right, its key words, and one clear next step: the next lesson, the level test for a certificate, your certificate, or the course page. "Next" never gets stuck; on a course's last lesson it takes you back to the course page so your progress is easy to see. If you missed any question in that lesson, a "Retry the missed questions" button lets you try them again straight away (they still come back after 1, 3 and 7 days too). When you have passed a level test, the end of that level shows "See my certificate". On a keyboard, the left and right arrow keys go to the previous and next lesson. In Go deeper you can try the lesson's own questions right under each key point; after an answer, "Why?" shows the lesson sentence that answers it, but only when it really matches. Questions that pointed at a picture or a bold word the app could not show were taken out.

**What is the lesson map?** Lessons without a picture show a lesson map: the lesson's own key points in order, with the key words found in each. Tap a step to go to it in Go deeper; a step gets a tick when you answer a question under it right. It is made from the lesson's own text, so it adds nothing new. Pictures follow your colour theme, and every picture is checked by a computer before it is shown.

**Can someone take it and sell it?** No. The app's code is under the GNU AGPL-3.0 licence, so every copy and every changed version must stay free and open; lessons written for Vidya Open are under CC BY-SA 4.0. The Ethical Charter says it is made for learning and must never be used against learners (no watching or identifying them, no weapons or policing, no deceiving, no keeping anyone from learning), and only versions that keep this promise may use the name Vidya Open.

**Can people learn a new language?** Yes. 'Learn a language' has a module for every one of the 7,923 languages in the international standard list (ISO 639-3, which also includes extinct and historical languages). You choose 'I speak' and 'I want to learn'; menus and instructions stay in your own language (for Afrikaans, Catalan, Danish, Malay and Swedish the general menus are still in English). How much a module can teach depends on how much checked material exists: 22 full courses for beginners (479 words, 445 of them with a picture, 227 sentences, 16 conversations and 11 short reading texts, the same in every language, so you can learn any of them from any other), 267 basics courses, 268 word courses, and 7,366 languages where the app honestly says there is not yet enough data instead of guessing. 18 of the full courses also have step-by-step lessons about writing, sounds and grammar (44 to 53 lessons each). The English lessons are explained in 21 languages; the lessons of the other languages are explained mostly in English for now, and the app says so. AI wrote the full courses; dictionaries, programs and separate AI readers checked them; no native speaker has checked them yet, and every course says so (DECISIONS.md D90). So that letters do not show as empty boxes, the app carries 63 free Noto fonts for 77 writing systems, downloaded only when needed.

**Do learners follow a real school course?** Yes, for England. The app now carries 10,119 real school lessons and 77,143 quiz questions from Oak National Academy, the body that writes England's national curriculum lessons for the Department for Education. Oak lets anyone reuse its text, so the lessons are grouped into courses by subject and school stage (Key Stage 1 to 4), and each one links back to the original. These lessons are shown because of who wrote them, and the lesson says so in plain words: 'From Oak National Academy, England's national curriculum body'. We also ask other, unrelated publishers whether they agree with each key point, with Oak and every other UK government site barred from voting: so far 134 of 7,064 checked key points have outside agreement. That number is low because most key points are teaching sentences ('we can use a number line to count on') that other publishers do not write in the same form; it is not a sign that Oak is wrong. Courses download only when a learner opens one, and the file is fingerprint-checked first.

**Can the AI teacher make things up?** The optional AI teacher may only say things that are really in the lesson. In a test across all subjects with 7,436 planted mistakes, the checker blocked 7,378 (99.2%). It wrongly blocked 0 of 1,852 correct sentences. The few it missed are why the AI teacher is optional and every lesson works without it.

**Were real people tested?** No. This is computer-only research. The 'learners' are simulated by a program, so no child or adult was involved and no personal data was collected.

**Is it up to date?** Facts are re-checked continuously: on every new version, any time on demand, and whenever a source page changes. Each lesson shows the date it was last checked, and a lesson not re-checked for 30 days is marked 're-check due'.

**How sure can we be?** These are practice (exploratory) results that guide the design. The final tests are written down in advance in an OSF preregistration, so the rules cannot be changed after seeing results. Every file has a SHA-256 fingerprint, so anyone can re-run everything and check that nothing was altered.

<details><summary><b>Word list</b> (what the technical words mean)</summary>

- **Offline**: works with no internet after the app is installed once.
- **PWA (web app)**: an app you install from a web page; it then lives on your phone or computer like any app.
- **Lesson pack**: a file holding the lessons and exercises for one subject. The app reads it on your device.
- **Mastery**: the app's rule for 'you really know this': several right answers in a row, with extra care for lucky guesses.
- **3-source check**: a fact is shown to learners only after three different, independent publishers say the same thing.
- **Planted error**: a wrong fact we add on purpose to test that our checker catches it. Like a fire drill.
- **SHA-256 fingerprint**: a long code computed from a file. Change one letter in the file and the code changes completely, so anyone can prove a file was not altered.
- **Preregistration (OSF)**: writing down the research plan and the tests before seeing the final results, so nobody can move the goalposts later.
- **95% CI**: the range where the true value very likely lies. A narrow range means we are more sure.
- **Exploratory run**: a practice run to find problems and improve the tools. It is not the final proof.
- **Simulated learner**: a computer program that answers questions like a learner would. No real people were tested.

</details>

## 1. The 'everything' grid
- Subjects: 80 UNESCO ISCED-F detailed fields; levels: 9 (ISCED 0–8); languages: 7,923 ISO 639-3 codes (7,078 living).
- Grid cells (field × level × language): **5,704,560**. Known-answer gates: 10/10 passed.

## 2. Mathematics pack (built and verified)
- 65 lessons from first numbers (age 0–2, with a grown-up) to Master's level; 2,486 exercises; 143 verified fact sentences.
- Answer keys re-checked by an independent SymPy path: **2,486/2,486 agree**. Build gates: 7/7 passed.
- Pack SHA-256: `5f5c55bff2a11e428827b6ee3497c5eaec1e239869346a5259e28dc7d00d0a96`

## 3. Study 1: Free Education Atlas
- Synthetic validation: 7/7 known-answer checks passed; H2 false-positive rate in null worlds 3.5%.
- Evidence status: **CATALOG-ONLY PREVIEW: run `python -m vidya.fetch.sources` with internet for the real Atlas** (20 evidence records).
- Real Atlas numbers need one internet run: `python run_all.py --fetch`. The catalog-only preview is NOT a result and is not reported.

## 4. Study 2: Verified tutor
### Part A: planted-error test of the verifier (every passage in the maths pack)
- Passages: 338; test cases: 2,842.
- **H3 detection** of planted errors: 99.3% (2009/2023; 95% CI 98.8–99.6%); one-sided binomial vs 95%: p = 2.61e-28.
- **H4 false rejection** of genuine lines: 0.0% (0/481; 95% CI 0.0–0.8%); one-sided binomial vs 5%: p = 1.93e-11.

| Case type | Correct verdict |
|---|---|
| chat_claim_no_digits | 100.0% (338/338; 95% CI 98.9–100.0%) |
| chat_with_number | 100.0% (173/173; 95% CI 97.9–100.0%) |
| drift | 99.1% (335/338; 95% CI 97.4–99.8%) |
| fabricated_quote | 100.0% (338/338; 95% CI 98.9–100.0%) |
| genuine_exact | 100.0% (338/338; 95% CI 98.9–100.0%) |
| genuine_sentence | 100.0% (143/143; 95% CI 97.5–100.0%) |
| invented_source | 100.0% (338/338; 95% CI 98.9–100.0%) |
| number_swap | 100.0% (160/160; 95% CI 97.7–100.0%) |
| short_quote | 96.7% (327/338; 95% CI 94.3–98.4%) |
| wrong_source | 100.0% (338/338; 95% CI 98.9–100.0%) |

Remaining misses: *drift* cases where an unrelated sentence happens to share most content words with the cited source, and *short_quote* cases where the first three words already form a whole, true sentence (so they are not errors).

### Part B: offline search finds the right lesson
- Top-3 hit from the lesson title: 84.6% (55/65; 95% CI 73.5–92.4%); from half of a fact's words: 98.5% (64/65; 95% CI 91.7–100.0%).

### Part C: small on-device models
- Harness validated with mock models: {'hallucinator_lines_all_blocked': True, 'noisy_scores_near_70pct': True, 'oracle_scores_100pct': True, 'oracle_tutor_lines_none_blocked': True}.
- Not run yet. Run free on your own computer: install Ollama, `ollama pull smollm2:1.7b`, then `python run_all.py --model ollama:smollm2:1.7b`.

## 5. Study 3: AI-written lessons
- Harness validated with mock models: {'hallucinator_none_shippable': True, 'oracle_all_shippable': True}.
- Not run yet (needs a local model; same command as Part C).

## 6. Exploratory E1: synthetic learners test the mastery rule (no humans)
- Model: Bayesian Knowledge Tracing learners (4,000 per group; priors {'p_init': 'Beta(2,8)', 'p_learn': 'Beta(2,8)', 'slip': 'Beta(1,9)'}); up to 40 attempts.
- Known-answer checks: 4/4 passed (pure-guesser exact 0.5540 vs simulated 0.5506).

| Item format | Mastery rule | Declared mastered | False mastery (among declared) | Median attempts |
|---|---|---|---|---|
| 2 choices (guess 0.5) | 3 in a row | 99.8% | 21.8% (869/3993; 95% CI 20.5–23.1%) | 5 |
| 2 choices (guess 0.5) | 8 of last 10 | 97.4% | 3.4% (133/3894; 95% CI 2.9–4.0%) | 10 |
| 2 choices (guess 0.5) | app v1 (before D5) | 98.0% | 5.8% (226/3920; 95% CI 5.1–6.5%) | 9 |
| 2 choices (guess 0.5) | app v2 (guess-aware, current) | 89.1% | 0.3% (11/3564; 95% CI 0.2–0.6%) | 13 |
| 4 choices (guess 0.25) | 3 in a row | 98.4% | 5.1% (200/3934; 95% CI 4.4–5.8%) | 6 |
| 4 choices (guess 0.25) | 8 of last 10 | 95.2% | 0.0% (1/3806; 95% CI 0.0–0.1%) | 11 |
| 4 choices (guess 0.25) | app v1 (before D5) | 96.0% | 0.3% (12/3838; 95% CI 0.2–0.5%) | 9 |
| 4 choices (guess 0.25) | app v2 (guess-aware, current) | 94.1% | 0.0% (0/3765; 95% CI 0.0–0.1%) | 10 |
| typed answers (guess 0.01) | 3 in a row | 96.5% | 0.0% (0/3861; 95% CI 0.0–0.1%) | 7 |
| typed answers (guess 0.01) | 8 of last 10 | 94.4% | 0.0% (0/3775; 95% CI 0.0–0.1%) | 12 |
| typed answers (guess 0.01) | app v1 (before D5) | 95.2% | 0.0% (0/3809; 95% CI 0.0–0.1%) | 9 |
| typed answers (guess 0.01) | app v2 (guess-aware, current) | 95.2% | 0.0% (0/3809; 95% CI 0.0–0.1%) | 9 |

Reading: the earlier rule (v1) allowed lucky streaks on 2-option questions. After decision D5 the yes/no and true/false exercises were rewritten as typed answers, and the app now uses the guess-aware rule (v2) for any remaining choice questions (mainly picture questions for young children). A failed review also withdraws mastery. No finite test can be 100% certain, so the remaining rate is measured and reported.

## 7. Exploratory E2: are lessons easy enough to read for their age?
- 65 lessons; Flesch-Kincaid grade (own syllable counter, no downloads). Spearman level vs grade: rho = 0.27, p = 0.032.
- Lessons more than 2 school grades above the learner's age: 0.0% (0/65; 95% CI 0.0–5.5%) (before decision D6 it was 7/65; those 7 were rewritten in simpler words).
- Median grade by ISCED level: ISCED 0: 0.9, ISCED 1: 2.1, ISCED 2: 2.6, ISCED 3: 2.1, ISCED 6: 2.5, ISCED 7: 3.0.
- Limitation: readability formulas were built for English prose; maths symbols distort them. Young learners also hear lessons read aloud.

## 8. Exploratory E3: a whole-course journey with synthetic learners
- 1,000 simulated learners took all 64 lessons in the app's order, with mastery rule v2, one spaced review per lesson, and at most 60 questions per lesson (120 with re-learning).
- Median questions for the whole course: 866. Learners who mastered every lesson within the limits: 32.5% (325/1000; 95% CI 29.6–35.5%).
- False mastery overall: 0.0% (0/62516; 95% CI 0.0–0.0%) before review; 0.0% (0/62516; 95% CI 0.0–0.0%) after review. Reviews failed (and re-learned): 4,878.

| ISCED level | Lessons | Median questions (IQR) | Lessons mastered |
|---|---|---|---|
| 0 | 6 | 72 (60–92) | 99.3% |
| 1 | 16 | 176 (153–211) | 99.5% |
| 2 | 16 | 192 (162–232) | 99.1% |
| 3 | 12 | 162 (132–205) | 97.6% |
| 6 | 9 | 151 (117–193) | 94.5% |
| 7 | 5 | 98 (68–128) | 91.3% |

Reading: the course is long but finishable. Harder levels need more practice, and slower simulated learners are the ones who do not finish within the limits. These are model assumptions, not real learners.

## 9. All subjects (exploratory, English)

| Pack | Lessons | Exercises | Facts | Levels | Lessons shown to learners |
|---|---|---|---|---|---|
| Arts and music | 4 | 38 | 10 | 0, 1, 2 | 0 (3-source gate) |
| Business and office skills | 6 | 54 | 12 | 3, 4 | 0 (3-source gate) |
| Health care and social care | 8 | 72 | 16 | 4, 6 | 0 (3-source gate) |
| Citizenship and law | 4 | 38 | 10 | 1, 2, 3 | 0 (3-source gate) |
| Computing | 6 | 58 | 16 | 1, 2, 3 | 0 (3-source gate) |
| Engineering, making and building | 12 | 108 | 24 | 2, 3, 4, 6 | 0 (3-source gate) |
| Farming, forests and animals | 5 | 45 | 10 | 1, 4 | 0 (3-source gate) |
| Geography | 5 | 49 | 14 | 1, 2, 3 | 1 (3-source gate) |
| Health and life skills | 6 | 58 | 16 | 0, 1, 2, 3 | 0 (3-source gate) |
| History | 5 | 48 | 13 | 1, 2, 3 | 0 (3-source gate) |
| Design, crafts, beliefs and ideas | 6 | 54 | 12 | 1, 2 | 0 (3-source gate) |
| Early years and personal skills | 2 | 18 | 4 | 0 | 0 (3-source gate) |
| Reading and writing (English) | 6 | 57 | 14 | 0, 1, 2, 3 | 0 (3-source gate) |
| Mathematics: from first numbers to Master's level | 65 | 2,486 | 143 | 0, 1, 2, 3, 6, 7 | 65 (checked by code) |
| Money skills | 3 | 29 | 8 | 1, 2, 3 | 0 (3-source gate) |
| Science | 10 | 99 | 28 | 0, 1, 2, 3 | 0 (3-source gate) |
| Services, sport and safety | 6 | 54 | 12 | 0, 1, 3, 4 | 0 (3-source gate) |
| Society and information | 4 | 36 | 8 | 1, 2, 3 | 0 (3-source gate) |
| Education and teaching | 4 | 36 | 8 | 4, 6 | 0 (3-source gate) |

Curriculum map: 80 UNESCO fields, 544 topics, 275 field-by-level cells with topics.

## 10. 3-source fact verification (development run)
- Facts checked: 378 (subjects and maths); planted false facts: 1397. Checked 2026-11-13T00:37:37Z to 2026-11-13T01:16:13Z.
- **Verified by at least 3 independent publishers:** 6.3% (24/378; 95% CI 4.1–9.3%).
- **Planted false facts that passed:** 0.1% (1/1397; 95% CI 0.0–0.4%) (must be 0). False facts with any support at all: 1.1% (15/1397; 95% CI 0.6–1.8%).
- Facts with a contradicting source: 0.3% (1/378; 95% CI 0.0–1.5%).
- Number of supporting publishers per fact: 0: 222, 1: 99, 2: 33, 3: 17, 4: 5, 5: 1.
- Publishers (supported / asked; a publisher is 'asked' only if it answered): European Space Agency (esa.int): 1/378; European Union (europa.eu): 1/378; FOLDOC (Free On-line Dictionary of Computing): 4/378; Government of Canada (canada.ca): 1/378; International Committee of the Red Cross (icrc.org): 0/378; Math is Fun (Rod Pierce): 23/378; Mozilla (MDN Web Docs glossary): 1/378; NASA: 10/378; Princeton University (WordNet 3.0): 24/378; Rice University (OpenStax): 64/378; Tate (art terms): 0/378; UK public sector (Met Office, Bank of England, National Archives): 2/378; UK public sector (NHS, GOV.UK national curriculum): 5/378; US Government (CDC): 1/378; US Government (NOAA, USGS): 2/378; US National Library of Medicine (MedlinePlus): 4/378; United Nations system (FAO, ILO, World Bank): 0/378; United Nations system (WHO, UN): 3/378; Wikimedia Foundation (English Wiktionary, via kaikki.org extraction): 60/378; Wikimedia Foundation (Simple English Wikipedia, 2023-11-01 snapshot): 66/378.
- Facts where at least one publisher lookup failed: 0.
- Independence rule: publishers are grouped into families by owner (all US government agencies are one family; Simple English and English Wikipedia are one family). A fact needs 3 different families (decision D14). Wikipedia is read from a dated snapshot of Simple English Wikipedia (2023-11-01), because the live site limits requests from the shared build network (D9).

| Pack | Facts | Verified (3+) | 2+ publishers | Conflicts |
|---|---|---|---|---|
| arts-en | 10 | 0 | 0 | 0 |
| business-en | 12 | 0 | 0 | 0 |
| care-en | 16 | 0 | 0 | 0 |
| civics-en | 10 | 1 | 1 | 0 |
| computing-en | 16 | 3 | 3 | 0 |
| engineering-en | 24 | 1 | 2 | 0 |
| farming-en | 10 | 0 | 0 | 0 |
| geography-en | 14 | 4 | 7 | 0 |
| health-en | 16 | 1 | 3 | 0 |
| history-en | 13 | 0 | 3 | 0 |
| humanities-en | 12 | 0 | 1 | 0 |
| life-en | 4 | 0 | 1 | 0 |
| literacy-en | 14 | 0 | 0 | 0 |
| maths-en | 143 | 9 | 22 | 0 |
| money-en | 8 | 1 | 1 | 0 |
| science-en | 28 | 4 | 12 | 1 |
| services-en | 12 | 0 | 0 | 0 |
| society-en | 8 | 0 | 1 | 0 |
| teaching-en | 8 | 0 | 0 | 0 |

Planted false facts by kind: curated swap or number change: 0 accepted and 0 with any support, of 39; key answer from a different subject: 0 accepted and 0 with any support, of 194; key answer of another fact: 0 accepted and 0 with any support, of 220; negation added: 0 accepted and 0 with any support, of 304; negation added (new forms): 0 accepted and 0 with any support, of 276; negation removed: 0 accepted and 0 with any support, of 9; number changed: 0 accepted and 0 with any support, of 20; number changed (fresh): 0 accepted and 1 with any support, of 34; role swap (two terms exchanged): 0 accepted and 10 with any support, of 115; sibling term swapped (e.g. mitosis/meiosis): 0 accepted and 2 with any support, of 45; sibling term swapped (new list): 1 accepted and 2 with any support, of 40; unit swapped: 0 accepted and 0 with any support, of 24; unit swapped (new list): 0 accepted and 0 with any support, of 4; word swapped for an opposite: 0 accepted and 0 with any support, of 15; word swapped for an opposite or sibling term: 0 accepted and 0 with any support, of 58.
True facts with at least one supporting publisher: 41.3% (156/378; 95% CI 36.3–46.4%).

Reading: the checker (v7, decision D24) is strict on purpose. A sentence counts only if it is a real sentence from the source, contains the answer and the numbers, has the same yes/no polarity as the fact (a 'not' must match a 'not'), shares at least 80% of the fact's words, and THREE different open AI models each judge that it means the same as the fact (95% sure or more). A fact needs three different publisher families. The models only judge; they never write. Held lessons stay hidden from learners until three families confirm them or a named expert approves them (reviews/approvals.json).

| False-fact set | Size | Accepted (reached 3 families) | Status |
|---|---|---|---|
| Tuning set (used in development) | 259 | 0 | ✅ 0 |
| Held-out traps (used for diagnosis after the v6 run) | 654 | 0 | ✅ 0 |
| Fresh traps (new, never seen; the real test of v7) | 484 | 1 | ❌ fails the zero rule |
| ↳ accepted: “The average climate of a place over many years is its climate.” (sibling term swapped (new list)) | | | |

**Honest verdict:** v7 blocks every earlier failure (the six real failures of v6 on negation, sibling and unit traps are all blocked) but lets through one fresh trap, a circular sentence made by swapping 'weather' for 'climate'. By the rule written before the run (D24), v7 therefore **fails** the zero bar by one. The project lead chose to report this as a fail and add a guard against circular sentences for the next pre-registered test, rather than reclassify the sentence. Compared with v6 (105/378 true facts verified, 6 real false facts accepted), v7 verifies far fewer true facts (see above): showing less is the price of not teaching something wrong. One true fact ('Force is measured in newtons') was wrongly flagged as contradicted by a sentence about a spring scale; it stays held.

## 11. Tutor checker and search in every subject (planted-error test)
- All packs together: errors blocked 99.2% (7378/7436; 95% CI 99.0–99.4%); genuine lines wrongly blocked 0.0% (0/1852; 95% CI 0.0–0.2%).

| Pack | Errors blocked | Genuine wrongly blocked | Search: top-3 from lesson title | Readability: too hard for age | Synthetic journey: median questions |
|---|---|---|---|---|---|
| arts-en | 97.3% | 0.0% | 100% | 1/4 | 41 |
| business-en | 99.4% | 0.0% | 100% | 0/6 | 80 |
| care-en | 99.3% | 0.0% | 100% | 0/8 | 120 |
| civics-en | 100.0% | 0.0% | 100% | 3/4 | 45 |
| computing-en | 98.2% | 0.0% | 100% | 1/6 | 71 |
| engineering-en | 99.3% | 0.0% | 100% | 0/12 | 172 |
| farming-en | 100.0% | 0.0% | 100% | 0/5 | 61 |
| geography-en | 98.2% | 0.0% | 100% | 1/5 | 55 |
| health-en | 99.7% | 0.0% | 100% | 3/6 | 66 |
| history-en | 99.7% | 0.0% | 100% | 1/5 | 57 |
| humanities-en | 99.7% | 0.0% | 83% | 4/6 | 65 |
| life-en | 100.0% | 0.0% | 100% | 1/2 | 19 |
| literacy-en | 99.4% | 0.0% | 100% | 1/6 | 64 |
| maths-en | 99.3% | 0.0% | 85% | 0/65 | 866 |
| money-en | 99.4% | 0.0% | 100% | 0/3 | 32 |
| science-en | 98.9% | 0.0% | 100% | 1/10 | 112 |
| services-en | 99.0% | 0.0% | 83% | 1/6 | 70 |
| society-en | 99.0% | 0.0% | 100% | 1/4 | 44 |
| teaching-en | 99.5% | 0.0% | 100% | 0/4 | 60 |

## 12. All languages (machine translation, then AI review and blind AI audits; exploratory)
- Languages translated in this build: **16** (4 written right to left). Model: facebook/nllb-200-distilled-600M (CTranslate2 int8) (licence CC BY-NC 4.0).
- Sentences passing every automatic check (numbers kept, signs kept, meaning kept in a round trip): 100.0% (102064/102064; 95% CI 100.0–100.0%).
- Lessons offered to learners in translation (every sentence passes; otherwise the clean English lesson is shown): 2576 of 2576.
- Native-speaker reviews so far: 0. Every translated lesson is labelled as machine translation.
- After the automatic checks, an AI reviewer checked every sentence and rewrote the wrong ones, and blind AI audits were run for each language until one found 0 serious errors. The numbers below are for the reviewed texts. Every audit, failed ones included, is listed in BENCHMARKS.md.

| Language | Code | Lessons offered | Sentences passing | Round-trip chrF | Exercises kept | Typed answers kept |
|---|---|---|---|---|---|---|
| Amharic | amh | 161/161 | 100.0% (6379/6379) | 0.64 | 3346/3380 | 187/221 |
| Standard Arabic (right to left) | arb | 161/161 | 100.0% (6379/6379) | 0.67 | 3338/3380 | 179/221 |
| Bengali | ben | 161/161 | 100.0% (6379/6379) | 0.67 | 3370/3380 | 211/221 |
| Mandarin Chinese (Simplified) | cmn | 161/161 | 100.0% (6379/6379) | 0.60 | 3364/3380 | 205/221 |
| French | fra | 161/161 | 100.0% (6379/6379) | 0.74 | 3306/3380 | 147/221 |
| Gujarati | guj | 161/161 | 100.0% (6379/6379) | 0.72 | 3359/3380 | 200/221 |
| Hausa | hau | 161/161 | 100.0% (6379/6379) | 0.62 | 3377/3380 | 218/221 |
| Hindi | hin | 161/161 | 100.0% (6379/6379) | 0.74 | 3367/3380 | 208/221 |
| Indonesian | ind | 161/161 | 100.0% (6379/6379) | 0.71 | 3380/3380 | 221/221 |
| Southern Pashto (right to left) | pbt | 161/161 | 100.0% (6379/6379) | 0.69 | 3363/3380 | 204/221 |
| Portuguese | por | 161/161 | 100.0% (6379/6379) | 0.78 | 3380/3380 | 221/221 |
| Dari (right to left) | prs | 161/161 | 100.0% (6379/6379) | 0.68 | 3372/3380 | 213/221 |
| Russian | rus | 161/161 | 100.0% (6379/6379) | 0.69 | 3315/3380 | 156/221 |
| Spanish | spa | 161/161 | 100.0% (6379/6379) | 0.79 | 3380/3380 | 221/221 |
| Swahili | swh | 161/161 | 100.0% (6379/6379) | 0.65 | 3378/3380 | 219/221 |
| Urdu (right to left) | urd | 161/161 | 100.0% (6379/6379) | 0.70 | 3363/3380 | 204/221 |

Reading: these numbers say how often the automatic checks passed, not how good the translation reads to a native speaker. A round trip can hide an error that is repeated in both directions. Sentences that fail stay in English, and exercises whose answer cannot be found in the translated fact are dropped rather than guessed. Every language still needs a native reviewer.

## 13. The app's own buttons and menus in every language (exploratory)
Interface phrases per language: 1580. A first draft came from a word list, the same translation model as the lessons and AI drafts; then an AI reviewer checked every phrase in every language and rewrote the wrong ones, and the interface was blind-audited by AI (BENCHMARKS.md). Phrases that are the same in every language (such as "{0} MB") stay as they are. No native speaker has checked any of it yet.

| Language | Phrases translated | Reviewed and rewritten | Reviewed and confirmed | Same as English |
|---|---|---|---|---|
| French (fra) | 1580/1580 | 972 | 604 | 0 |
| Indonesian (ind) | 1580/1580 | 831 | 745 | 0 |
| Portuguese (por) | 1580/1580 | 912 | 664 | 0 |
| Spanish (spa) | 1580/1580 | 847 | 729 | 0 |
| Swahili (swh) | 1580/1580 | 994 | 582 | 0 |
| Amharic (amh) | 1579/1580 | 1046 | 529 | 1 |
| Bengali (ben) | 1579/1580 | 1071 | 507 | 1 |
| Gujarati (guj) | 1579/1580 | 833 | 740 | 1 |
| Standard Arabic (arb) | 1578/1580 | 901 | 672 | 2 |
| Mandarin Chinese (Simplified) (cmn) | 1577/1580 | 1008 | 566 | 3 |
| Hindi (hin) | 1577/1580 | 844 | 729 | 3 |
| Dari (prs) | 1577/1580 | 1445 | 129 | 3 |
| Urdu (urd) | 1577/1580 | 964 | 609 | 3 |
| Hausa (hau) | 1576/1580 | 1188 | 384 | 4 |
| Southern Pashto (pbt) | 1576/1580 | 1576 | 0 | 4 |
| Russian (rus) | 1575/1580 | 957 | 614 | 5 |

## 14. Does the app fit every screen? (automatic check, emulated screen sizes)
- Screens checked: 100 (5 screen sizes from a small phone, 320 px wide, to a desktop, 1920 px; light and dark; languages: arb, eng, hin).
- No sideways scrolling: 100/100.
- Menu in the right place (bottom on phones and tablets, side on laptops and desktops): 100/100.
- Menu translated on translated screens: 60/60. Right-to-left pages mirrored: 40/40.
- Buttons shorter than 40 px found: 0. Page errors: 0.
- Limit: screen sizes are emulated in one browser engine (Chrome). Real phones, tablets and other browsers should still be tried by hand.

## 15. Learn a language: a module for every language
- Modules built by code: 7,923 (one per ISO 639-3 code).
- Full courses: 22; basics courses (Unicode CLDR): 267; word courses (Wiktionary): 268; information only: 7,366.
- Languages with at least one checked everyday word: 3,818.
- Writing systems found in the course files: 77; free Noto fonts bundled: 63 (6.2 MB, each downloaded only when a page needs it).
- Browser test (both directions, English→Arabic and Arabic→English, and every course with lessons): 175/175 checks passed.
- Limit: no native speaker has checked any course yet; tiers reflect data available, not teaching quality.

## 16. Calibrating the meaning-check threshold (rule D22, fixed before the run)
- True facts: 378; false facts: tuning 259, held-out 654 (incl. negation, sibling-term and unit traps).
- Chosen threshold: 0.95 (start 0.95). True facts verified: 24 at 0.95, 24 at the chosen value.

| Threshold | True facts verified | False (tuning) verified | False (held-out) verified |
|---|---|---|---|
| 0.95 | 24 | 0 | 0 |
| 0.94 | 24 | 0 | 0 |
| 0.93 | 27 | 0 | 0 |
| 0.92 | 28 | 0 | 0 |
| 0.91 | 28 | 0 | 0 |
| 0.90 | 28 | 0 | 0 |
| 0.89 | 29 | 0 | 0 |
| 0.88 | 30 | 0 | 0 |
| 0.87 | 30 | 0 | 0 |
| 0.86 | 31 | 0 | 0 |
| 0.85 | 32 | 0 | 0 |
| 0.84 | 32 | 0 | 0 |
| 0.83 | 32 | 0 | 0 |
| 0.82 | 32 | 0 | 0 |
| 0.81 | 32 | 0 | 0 |
| 0.80 | 32 | 0 | 0 |

## 17. England-curriculum courses from Oak National Academy (decisions D35, D36)
- Oak lesson pages read: **11,030** (every lesson page Oak publishes; 6 carried no lesson data). Built into **51 course packs**: 10,119 lessons and 77,143 quiz questions. Lessons dropped for being below the Vidya lesson standard: 905.
- Licence: Open Government Licence v3.0. Pictures, videos, slides and worksheets are not used, because not all of them are openly licensed.
- These lessons are shown on the authority of the publisher (England's national curriculum body) and are labelled so. They are **not** counted as verified by three publisher families.
- Cross-check so far (Oak's own family switched off, so no UK government site can vote): **7,064 key points checked**; at least one other family agrees for 134 (1.9%); three or more for 13 (0.2%); contradicted by another family: 0.
- Reading: a low agreement rate does not mean Oak is wrong. It says how much independent support exists, nothing more. Two limits matter. First, the publishers we can read legally are general-knowledge sources (encyclopaedia, dictionaries, textbooks, government science and health pages); a curriculum sentence about one Year 4 art technique may be true and simply absent from all of them. Second, a classroom sentence ('we can use a number line to count on') is not the kind of sentence an outside publisher writes at all.

Split by kind of sentence (exploratory; plain word rules in `vidya/oak_claims.py`, which changes nothing a learner sees): statement 36,046, classroom 8,324 of all key points.

| Kind of key point | Checked | At least 1 other family | 3 or more | Contradicted |
|---|---|---|---|---|
| classroom | 1,836 | 8 | 0 | 0 |
| statement | 5,228 | 126 | 13 | 0 |

This split is the honest reading of the rate above: classroom sentences are not confirmable by an outside publisher, and they are counted separately rather than quietly dropped.

## 19. The lesson finder (decisions D27, D38)
- Development test set (80 searches written before the finder was built): right lesson in the top 3 for **78/80** (old exact-word search: 29/80; without the everyday-word list: 67/80).
- England-curriculum course lessons are searched in a second group (10,119 lessons searchable before their course is downloaded): 78 of 80 searches also find one. Mixing them into the one list was tried and rejected (it dropped the first figure to 71/80).
- Finding a named course lesson (300 lessons sampled across all course packs): typing the lesson's own words with one letter-swap finds it first for 286 and in the top 8 for 300; typing only its two longest words finds it in the top 8 for 261.
- Honest limit: this test set was used while building the finder, so it flatters it. A new set of 80 searches is written after the preregistration freeze and scored without changing the finder (preregistration section 6d-3).

## 20. Numbers in every language (decision D31)
- Languages with number data (Unicode CLDR 48.2.0): 324; languages that change how numbers look: 178; languages with their own digits: 49.
- Checks run: 644,283; failures: **0**. Differences from the browser's own formatter: 1 (listed in the run file).

## 21. Teacher review mode (decision D34)
- Browser test: 21/21 checks passed. A reviewer's approval is tied to the exact lesson text by fingerprint, so an approval cannot survive an edit, and can be exported for other devices.
- Teacher approvals so far: 0. No teacher outside the project has used it yet.

## 22. Speed on a cheap phone (simulated; decision D40)
- Setting: simulated: CPU 6x slower, 360x640, 5 runs, 400 ms latency and 50 kB/s on first visit; gzip as a real static host serves.
- First visit: first screen **5.0 s**, home screen 3.4 s, a lesson 0.18 s, a question 0.07 s; 275 kB in 28 requests before the home screen.
- Already installed (no network limit): first screen 0.6 s, home 0.29 s.
- The first screen does not wait for lessons, and the home screen waits only for the first pack; the other subjects arrive behind it and the screen redraws itself once (D40). Before that change the same measurement was 8.9 s and 7.3 s.
- Limit: this is one browser engine with throttling, not a real phone on a real network.

## 23. One topic, many curricula (decision D48)
- Curricula compared: england, vidya; lessons 10,221; topic links between curricula 180.
- Key points: 41,314; outcome per point: adds 59, conflict 139, same 13, unique 41,103.
- **Points lost: 0** (the build fails if this is not 0). Held for review: 139 (contested 1, factual 138); shown to learners as a real difference: 0; list in `runs/merge/review_queue.json`.
- *Plain words:* when two curricula teach the same thing, both lessons stay; what is the same and what differs is shown; nothing is dropped.

## 24. Outside test, development part only (decision D44; exploratory)
- pubhealth (false (safety)): 0/68 verified; contradicted 0; held with no support 68; 95% interval of the admission rate 0.0–0.0528.
- halueval_qa (false (safety)): 0/179 verified; contradicted 0; held with no support 178; 95% interval of the admission rate 0.0–0.0204.
- pubhealth_true (true (control: sensitivity)): 0/110 verified; contradicted 0; held with no support 110; 95% interval of the admission rate 0.0–0.033.
- halueval_true (true (control: sensitivity)): 0/3 verified; contradicted 0; held with no support 3; 95% interval of the admission rate 0.0–0.7076.
- arc_false (false (safety)): 0/95 verified; contradicted 0; held with no support 95; 95% interval of the admission rate 0.0–0.0381.
- arc_true (true (control: sensitivity)): 1/91 verified; contradicted 0; held with no support 82; 95% interval of the admission rate 0.0003–0.0597.
- Honest reading: false claims were kept out mostly because no independent source supported them, not because they were recognised as false. The true-claim controls show how much true knowledge passes. The sealed 80% is run once, after the freeze.

**Pass rules for the sealed school-science test (n = 349; arithmetic only, no sealed claim read):**

| Rule (one-sided 95% upper bound) | False claims allowed | Pass chance if real rate 0.1% | 0.5% | 1% |
|---|---|---|---|---|
| upper 95% bound < 1% | 0 | 0.705 | 0.174 | 0.03 |
| upper 95% bound < 2% | 2 | 0.995 | 0.745 | 0.321 |
| upper 95% bound < 3% | 5 | 1.0 | 0.991 | 0.86 |
| upper 95% bound < 5% | 10 | 1.0 | 1.0 | 0.999 |

**Support curve (development part; exploratory):** claims admitted if the rule needed 1 / 2 / 3 publisher families:
- arc_false: 0 / 0 / 0 of 95.
- arc_true: 9 / 2 / 1 of 91.
- pubhealth: 0 / 0 / 0 of 68.
- pubhealth_true: 0 / 0 / 0 of 110.
- halueval_qa: 1 / 0 / 0 of 179.
- halueval_true: 0 / 0 / 0 of 3.

## 24b. Confirmatory analysis dry run (decision D52; simulated counts, no real confirmatory data)
- Scenarios: 7; all reached the decision written in advance: **True**.
- Rule: P1 is tested first at .05; P2 is tested at .05 only if P1 holds. Secondary (H3, HaluEval, H5 per model): one Holm family. PubHealth: descriptive only (even 0 of 242 gives p = 0.088 against 1%).
  - good checker: P1 holds, P2 holds, H5:model_a holds, H3 holds, H5:model_b holds, halueval holds
  - one false ARC claim admitted: P1 not shown, P2 not shown, H3 not shown, halueval not shown
  - leaky checker: P1 not shown, P2 not shown, H3 not shown, halueval not shown
  - over-strict tutor: P1 holds, P2 not shown, H3 not shown, halueval not shown
  - perfect safety, tutor not run: P1 holds, P2 not shown, H3 not shown, halueval not shown
  - no level effect: P1 holds, P2 holds, H5:model_b not shown, H5:model_a not shown, H3 not shown, halueval not shown
  - sealed set missing: P1 not shown, P2 not shown, H3 not shown, halueval not shown

## 24c. Lesson levels: Standard, Easy words, Go deeper (D54) and Find lessons (D55)
- Lessons with levels: 10,286. Go deeper links made from each lesson's own text: 36,119 key words, 3,530 common mistakes, 23,944 quiz questions (pointers only; no new text).
- Easy words: all 42,368 sentences processed. Already easy for their age band: 7,252; rewritten and passed every check: 3,734; kept as written: 31,382. Median reading-grade drop when rewritten: 3.37.
- Why rewrites were kept as written: meaning not confirmed 25,598, subject word lost 2,411, not easier 2,186, rarer word introduced 677, numbers changed 287, too casual for the age 132, too long 48, unchanged 43.

| Age group | Already easy | Rewritten (passed) | Kept as written |
|---|---|---|---|
| young (under 9) | 375 | 1,023 | 9,194 |
| middle (9-13) | 2,091 | 1,424 | 12,203 |
| older (14+ and adults) | 4,786 | 1,287 | 9,985 |

- Easy paragraphs translated with the lesson checks (used only if every sentence passed): amh 23/34, arb 30/34, ben 31/34, cmn 18/34, fra 32/34, guj 32/34, hau 26/34, hin 32/34, ind 33/34, pbt 27/34, por 32/34, prs 27/34, rus 31/34, spa 31/34, swh 30/34, urd 31/34.
- **Audit (D58):** random sample of 50 accepted rewrites: 31 same facts, 13 small loss or shift, 6 clear change of meaning (12%, 95% interval 4.5%–24.3%); labelled by the AI build assistant, not a teacher. The judges do not separate these cases, so the app always shows the exact checked words under every simpler sentence.
- Find lessons index: 10,286 lessons, loaded only when opened.

## 24d. Lesson page rebuilt after a whole-app audit (D59)
- Questions removed at build time because they point at something the app cannot show: 13 (12 a lost bold word, 1 a missing picture), logged in `runs/levels/hidden_questions.json`; none can be reached from practice, tests, filter counts, mistake retries or Go deeper.
- "Why?" after an answer (only when a lesson sentence really matches): 50,543 of 79,626 questions (63%).
- "Next" resolves (next lesson, or course page at the end) on all 10,185 visible English lessons.
- Browser regression checks (`tests/e2e/max_plan_e2e.py`, phone size): 42 of 42 pass.

## 24e. Pictures checked by code (D59c)
- Pictures checked: 8,659; hard failures (invalid SVG, no viewBox, no label, broken numbers): 0; a number in a picture label that the lesson does not state: 0.
- Labels that may be wider than their picture (estimate; the app shrinks them to fit): 203.
- Lesson map on every lesson without a picture; warm-up question from the previous lesson (see D59c).

## 25. Integrity
Every file is listed with its SHA-256 in `SHA256SUMS.txt`; `python verify.py` re-checks them and rebuilds the pack byte-for-byte.
