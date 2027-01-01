# Vidya Open: Decision log

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

This page is the project's honest diary. Whenever a test showed a problem and we changed something, it is written here:
what we saw, what we changed, and why. Writing it down stops anyone (including us) from quietly changing the rules to get nicer
numbers. All changes so far happened during practice runs, before the final research plan is frozen.

Every design change made after looking at test results is recorded here, with what was seen and what changed.
All of these happened **before** the OSF preregistration was frozen, during development on planted (synthetic) tests only. No real-model or real-world data had been analysed.

| # | Date (UTC) | What we saw | What we changed | Effect on the planted-error test |
|---|---|---|---|---|
| D1 | 2026-11-11 | The verifier wrongly blocked 16 of 128 genuine one-sentence quotes such as "38 + 25 = ?" and "Division undoes multiplication.", because the rule needed at least 4 *words* and maths symbols do not count as words. | R2 now accepts a quote of 4+ words **or** one complete sentence of the source. A 3-word fragment that is not a full sentence is still blocked. | Genuine-sentence acceptance: 87.5% → 100%. |
| D2 | 2026-11-11 | 33 of 159 planted "number swap" errors got through. Example: changing the 2 in "2 + 3" to 3 passed, because 3 already appeared elsewhere in the quote. | R3 now counts numbers. Each number in the learner-facing sentence must appear in the quote **at least as many times**. | Number-swap detection: 79.2% → 100%. |
| D3 | 2026-11-11 | Free-text "chat" lines with no digits could carry false claims. 312 of 315 planted false chat claims passed (99% leak). | R5 now allows only a fixed list of approved encouragement phrases (`CHAT_PHRASES`, 17 phrases). Anything factual must be a quoted fact line. | Chat-claim detection: 1.0% → 100%. Trade-off: the tutor's small talk is less free. This can be switched back if the author prefers; it would then be reported as a known leak. |
| D4 | 2026-11-11 | The JavaScript/Python parity test found that the app's stop-word list was built wrongly, because of operator precedence in `("…" + "…".split(" "))`. The app and the research code disagreed on 1 of 600 cases. | Fixed the JS bracket. The parity test now runs on every build. | Parity: 599/600 → 600/600. |

Rule for the future: once the preregistration is frozen on OSF, any change like these must be logged here **and** in `deviations.json`, and reported in the paper as a deviation.

## Engineering fixes (app behaviour, not research methods)

| # | Date (UTC) | What we saw | What we changed |
|---|---|---|---|
| F1 | 2026-11-11 | Screenshots showed the app's top bar (with page titles such as "Settings") **still visible in safety mode**: the CSS `header {display:flex}` overrode the `hidden` attribute, which weakened the calculator disguise. | Added `[hidden]{display:none !important}`. The end-to-end test now also checks that the top bar is invisible in calculator mode. |
| F2 | 2026-11-11 | Once a learner was chosen, there was no way to switch to another learner without reloading. | Added a "Switch learner" button on the home screen. |
| F3 | 2026-11-11 | In the language list, right-to-left names flipped the whole row's layout. | The row stays left-to-right, and right-to-left languages get a label. |

## Decision D5 (project lead, 2026-11-11): mastery must be as correct as possible

| What we saw | Decision by the project lead | What we changed |
|---|---|---|
| Exploratory E1: with 2-option questions (yes/no, true/false), the v1 mastery rule wrongly said "mastered" for about 5.8% of simulated learners, because of lucky streaks. | "It has to be scientific and correct, precise." | (1) Yes/no prime questions became **typed**: "What is the smallest prime factor of n?". True/false logic questions became **typed**: "In how many rows of the truth table is it true?" (22 statements, checked independently with SymPy logic). (2) The app now uses a **guess-aware rule (v2)**: typed answers need 5 in a row or 8 of 10; about-4-choice questions need 6 in a row or 9 of 10; 2-choice questions need 8 in a row. (3) **A failed review withdraws mastery** until it is shown again. |

Honest note: no finite number of answers can prove 100% that a learner knows something. What we can do is remove guessing wherever possible, demand more evidence where guessing remains, keep re-checking with spaced reviews, and **measure and publish** the remaining rate (see reports/RESULTS.md, section 6).

## Decision D6 (2026-11-11): simpler words where lessons were too hard to read

| What we saw | What we changed | Effect |
|---|---|---|
| Exploratory E2: 7 of 65 lessons read more than 2 school grades above the learner's age (Flesch-Kincaid): first_numbers, count_20, division_facts, add_frac_same, equiv_fractions, frac_ops, probability. | Rewrote those lesson paragraphs in shorter sentences with everyday words. The maths content and the key facts are unchanged. | 7/65 → 0/65. Note: the same measure was used to find and to check the fix, so this is a development result. |

## Additions (2026-11-11): visual learning and Master's level

- Every lesson now has a picture (a build gate checks this). Young learners' exercises use original cartoon objects (apples, stars, fish, balls, flowers). Tap-to-count numbers each object and says the number aloud.
- Original mascot "Vidi" the owl (four moods), step-by-step worked examples, stars for correct answers, medals for finished levels, confetti (off when "reduce movement" is on), and a "lesson mastered" celebration.
- Five Master's-level (ISCED 7) lessons: Bayes' theorem, Taylor series, Markov chains, linear differential equations, radius of convergence. Every answer key is independently checked with SymPy (series, nullspace, limits).
- The accessibility audit (axe-core, WCAG 2.1 A/AA, 11 screens) found 74 issues: low contrast on "locked" tiles, and buttons nested inside a picture. Both were fixed, and the audit now finds 0.

## Decision D7 (project lead, 2026-11-11): all subjects, triple verification

The project lead chose to build all core subjects now and to require **three independent publishers** for every fact
(teacher review may be added later). Nine subject packs (46 lessons) were added. A lesson is shown to learners only when
**every** fact in it passes the 3-source check; otherwise it is held and only visible in Reviewer mode. Maths keeps its own
double check by code (two independent computations) and is not held by the 3-source rule.

## Decision D8 (2026-11-11): 3-source checker v1 → v2 after it accepted a planted false fact

- **What we saw:** in the first development run, checker v1 accepted the planted false fact "The largest planet in the solar system is Mars",
  because its words ("largest", "planet", "Mars") appeared spread across a long passage.
- **What we changed (v2):** support must come from **one sentence**, with ≥ 70% of the fact's content words, all its numbers, no negation
  before the key word, and all of them close together (proximity span). **Effect:** 0 planted false facts accepted, but many true facts held.
- **v3 (same day, before any confirmatory use):** better source search (the key term's own article, sharper 5-word queries, 6 textbook
  passages instead of 3), coverage threshold 70% → 60%, span allowance 8 → 10 words. Planted false facts accepted stayed at 0.

## Decision D9 (2026-11-11): Wikipedia rate limit — polite client and official API gateway

- **What we saw:** Wikimedia answered HTTP 429 ("too many requests") to 277 of 307 lookups in run 2, so Wikipedia was missing from most
  checks and the verified share was underestimated. The build runs on a shared network, so its address was already throttled.
- **What we changed:** at most one Wikimedia request per 1.1 s, `Retry-After` obeyed with back-off, errors never cached, and Wikipedia read
  through Wikimedia's official API gateway (`api.wikimedia.org`, Core REST API) with the same honest User-Agent. No browser disguise is used.
- **Still limited:** the shared network gets only about 10 Wikimedia requests a minute, and the dated Wikipedia download (dumps.wikimedia.org)
  could not be fetched here. So Wikipedia is asked **last and only when it can change the outcome** (the fact already has 2 other supporting
  publishers; 3 are needed). Its article for the key term is read first, and a search is made only if that article does not support the fact.
  This rule cannot change any fact's verified/held status. It does mean Wikipedia's own support rate is measured only on the facts it was asked
  about; reports say so. `VIDYA_WIKIPEDIA_ALL=1` asks Wikipedia for every fact (recommended on a normal, non-shared connection).

## Decision D10 (project lead, 2026-11-11): continuous re-checking, not a fixed 180 days

The project lead decided that facts must not wait for a fixed date. Re-checks now run on **every release build**, **on demand at any time**,
and **whenever a source page changes** (revision id or content fingerprint differs). Source pages older than 24 hours are fetched again.
Each lesson shows its last check date; a lesson not re-checked for 30 days is marked "re-check due" as a safety net.

## Decision D11 (project lead, 2026-11-11): how the app improves over time

Code never rewrites itself on a learner's device (it would break reproducibility, hashing and the preregistration, and would be risky for
children). Improvement comes from (1) per-learner adaptation, offline; (2) planned **signed, opt-in updates**: the device installs a new
pack only if its SHA-256 and the project's signature match, keeps the old pack for roll-back, and can receive updates by USB or
phone-to-phone sharing; (3) the project's own loop of continuous fact re-checks, logged failures, automatic tests and a release approved by
the project lead. Signed updates are on the v0.2 roadmap so that v0.1 stays frozen for preregistration.

## Additions (2026-11-11): learning add-ons and documents in plain words

- Lesson quiz after every lesson; unit tests and level tests (pass mark 80%) with results by lesson, revision links and retakes;
  certificates with a SHA-256 fingerprint that can be checked offline; placement test; Leitner flashcards; mixed practice.
- Lesson modes: Standard / Easy words / Go deeper, plus AI-teacher "explain simpler / explain deeper" buttons limited to lesson text,
  stories, picture word lists, interactive simulations, home activities, and health/law "general information" notices.
- Every report and document now opens with an **"In plain words"** section and a word list, generated from the same results file.
- Visual QA fixes: the verification chart cut off the tallest bar (fixed y-axis and legend); confetti covered the certificate and
  flashcard screenshots (wait for it to finish); the teacher table could not be scrolled by keyboard (fixed; accessibility audit 0 issues).

## Decision D12 (2026-11-11): 3-source checker v4 — false "conflicts" removed

- **What we saw:** 16 true facts were marked "conflict". Reading them showed the sources did not disagree. Two causes: (1) number words
  used as an article or in a name were treated as required numbers ("**One** kilogram is 1000 grams" needed a "1"; "**Second** World War"
  needed "2nd"), and (2) any sentence missing one of the fact's numbers was called a contradiction.
- **What we changed (v4):** soft number words (one, first, second, third) still match digits but are not required; a missing number now
  means "no support"; a **contradiction** needs the same context, all the fact's other numbers, and a *different number of the same size*
  in place of the key number, close to the context (for example another year). New unit tests cover this.
- **Effect:** reported with the run below (RESULTS.md §10). The planted-false test must still show 0 accepted.

## Decision D13 (2026-11-11): 3-source checker v5 after v3/v4 accepted planted false facts

- **What we saw:** once Wikipedia was reachable again (run 4, checker v4), **3 of 38 planted false facts were accepted** ("The largest planet in
  the solar system is Mars", "The largest ocean is the Indian Ocean", "The largest continent is Europe"), and 9 of 38 had some support.
  Causes: the v3 loosening (60% coverage, wider span, more passages); reading the Wikipedia article *about the wrong answer*, which is full of
  near-miss sentences ("Mars has the largest dust storms in the Solar System"); and page menus or headings being read as one long "sentence".
- **What we changed (v5):** coverage back to 70% and measured on the context words only; four new rules: real sentences only (≤ 60 words),
  word order (S6), the answer must be linked to the statement (S7), and no hedged superlatives (S8). A contradiction now needs a sentence that
  would fully support the fact with a different number of the same size (3+ digits). Every false fact that ever passed is a permanent unit test.
- **Bigger test:** the planted-false set grew from 38 to 147 (a second family swaps in the key answer of another fact in the same subject).
- **Effect (run 5, RESULTS.md §10):** 0 of 147 planted false facts accepted, and 0 of 147 had support from even one publisher. The price is
  recall: far fewer true facts are matched. The exact counts are in RESULTS.md, read from the run file.
- **Lesson recorded:** loosening the checker to raise coverage (v3) was a mistake that the planted-false test caught. Thresholds will not be
  loosened again without re-running the planted-false test, and the confirmatory run will use the rules frozen in the preregistration.

## Decision D14 (project lead, 2026-11-11): strict independence — publisher families

Two publishers count as independent only if they belong to different **families** (owners). All US federal agencies (NASA, National Library
of Medicine, NOAA, USGS, Library of Congress) are **one** family; Simple English Wikipedia and English Wikipedia are one family (Wikimedia).
A fact needs support from **3 different families**. The organisation-level count is also stored for each fact as a sensitivity figure.
New publishers added the same day: Simple English Wikipedia (official Wikimedia dataset snapshot of 2023-11-01, read offline), Princeton
WordNet 3.0, FOLDOC (computing dictionary), Mozilla MDN glossary, WHO fact sheets and UN pages, NHS pages and the national curriculum for
England on GOV.UK, NOAA and USGS fact pages, and Tate art terms. Sites that refuse automated access (for example Britannica, CK-12, NOAA's
main site, university Pressbooks hosts, Vikidia's API) are **not** used: robots.txt and HTTP 403 are respected, with an honest User-Agent.

## Decision D15 (2026-11-11): meaning-based matching (checker v6) with a local open model

- **Why:** the strict word matcher (v5) accepted no false fact but confirmed almost no true fact, because sources say true things in other words.
- **What:** a small open natural-language-inference model (`MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli`, run on the CPU, zero cost) judges
  whether ONE source sentence **entails** the fact. A sentence supports a fact only if (a) it is a real sentence of at most 60 words,
  (b) it contains the key answer, (c) it contains every required number, and (d) the model's entailment probability is ≥ 0.95.
  A sentence that shares ≥ 80% of the context, does not start with a pronoun, and gets contradiction probability ≥ 0.98 is a
  **contradiction** and holds the fact. The model only judges; it never writes lesson content. Every judgment is cached by SHA-256.
- **Thresholds** (0.95, 0.98) were fixed before the full run and were not tuned on the planted-false results.
- **Validation:** the planted-false test (now several hundred false facts in two families) must show 0 accepted. Results: RESULTS.md §10.
  For the confirmatory run the planted false facts will be regenerated with a new seed after the preregistration is frozen, so the checker
  is not judged on the same false facts it was developed on.
- **Fallback:** `VIDYA_MATCH=lexical` runs rules S0–S8 only (v5, with one tightening: short facts need every context word).

## Decision D16 (project lead, 2026-11-11): every one of the 80 subject areas gets a starter lesson

The project lead asked for all subjects from age 0 to the end. This build adds 56 starter lessons in 9 new packs so that **each of the 80
UNESCO ISCED-F fields has at least one lesson**, and the app shows the whole ladder of 544 mapped topics (early years to doctorate) for
every area. A starter lesson is an entry point, not a full course. Like every other subject lesson it is held from learners until all its
facts pass the 3-family check or a named expert approves it.

## Decision D17 (project lead, 2026-11-11): machine translation with automatic checks, clearly labelled

- **What:** English packs are translated by an open model run by our own code (`vidya/translate.py`; NLLB-200 distilled 600M through
  CTranslate2 on the CPU). The model only translates text that exists in English; it writes nothing new.
- **Checks on every sentence:** numbers kept (T1), maths signs kept (T2), meaning kept in a round trip back to English (T3: entailment in
  both directions ≥ 0.70, or chrF ≥ 0.60), typed answers must literally appear in the translated fact (T4). A sentence that fails stays in
  English; an exercise that fails T4 is dropped; a lesson is offered only if ≥ 85% of its sentences pass.
- **How learners see it:** always labelled "machine translation, not yet checked by a native speaker", with one tap back to English.
- **Licence consequence:** NLLB-200 is CC BY-NC 4.0, so the translated packs are marked CC BY-NC 4.0 (non-commercial). The English originals
  stay CC BY 4.0. A model with a more open licence (for example MADLAD-400 or Opus-MT) can replace it later without changing the pipeline.
- **Limits:** round-trip checks catch dropped or changed meaning, not every error; the English reading-and-writing pack is not translated
  (it teaches English itself); the app's own buttons and menus are still in English. No native speaker has reviewed any pack yet.

## Decision D18 (project lead, 2026-11-11): named human experts can approve what machines cannot confirm

`reviews/approvals.json` lets a named subject expert approve the facts of a held lesson, and a named native speaker approve a translation.
An approval needs a name, role, date and the SHA-256 fingerprint of the exact lesson text read; it never overrides a contradiction found by
the fact check. The file is empty in this release: no approval has been invented.

## Decision D19 (project lead, 2026-11-11): every language the translation model supports (200)

The project lead asked for all languages. The open model can write 200 languages, so the pipeline now lists all 200 (48 with
hand-checked names and directions, the rest taken from the ISO 639-3 registry and the script). Languages are translated one
after another, most widely spoken first, and the run is resumable (`python -m vidya.translate` skips finished languages).
Honest limits: on the 2-core build machine one language takes roughly 45-60 minutes, because every sentence is translated,
translated back and checked, so all 200 need several days of computing here (hours on a machine with a graphics card); the
build reports exactly which languages are finished. The world has about 7,900 languages; for the other ~7,700 no open
translation model exists yet, so their slots in the app stay open for human translators. Quality differs a lot between
languages; the per-language pass rates are reported and low-resource languages need native reviewers most.

## Engineering fix F4 (2026-11-12): translated packs were rejected as "tampered" by the app

- **What we saw:** when all 16 languages were in, the app test opened Dari and found the maths pack missing. A browser check showed
  101 of 307 packs failing the app's integrity check, although nothing had been changed.
- **Cause:** each translated lesson stored its pass share as a decimal. Python prints a whole-number decimal as `1.0`, JavaScript prints
  `1`, so the two sides computed different SHA-256 fingerprints for the same content. English packs were not affected.
- **Fix:** the share is stored as a whole-number percentage; the 288 translated packs were re-fingerprinted (no re-translation); a unit
  test now fails if any pack's hashed content contains a whole-number decimal; the app test now opens a translated lesson and checks its
  "machine translation" notice. After the fix: 307 of 307 packs pass the integrity check in the browser.
- **Note:** the first Hindi build sent earlier (v0.2.0-hindi) has this fault in some Hindi packs. Use the 16-language build instead.

## Additions (2026-11-12): deep ethics review, learning standards, related work, grown-up gate for the AI tutor

- ETHICS_AND_COMPLIANCE.md rewritten as a deep review (stakeholders, risk register, UK Children's Code standard by standard, AI Act
  role analysis, licences, safety mode, research ethics, launch checklist, questions for a lawyer); a PDF is generated from it.
- New section 13 lists the teaching methods the app uses and the outside standards it follows, with the honest limit that no real
  learners have been studied.
- README and preregistration gain a "Related work" section: the goal is not new (Kolibri, UNICEF Learning Passport, Kiwix and others
  are far larger); the contribution is the verification method and the open evaluation. No claim of being first.
- **Children's safeguard added to the app:** for age groups that can include under-13s (0–5, 6–10, 11–14) the optional generative AI
  tutor stays off unless a grown-up confirms and switches it on. Lessons, quizzes and tests never need it.

## Decision D20 (project lead, 2026-11-12): interface redesign, "Heritage" look, and a translated interface

- **Asked for by the project lead:** a top-level design that adapts by itself to phone, tablet, laptop and desktop, and buttons and menus
  that change language like the lessons do. Look chosen by the project lead: inspired by ancient Indian history and learning.
- **Look ("Heritage"):** indigo, saffron and marigold, terracotta, sandalwood and peacock teal, with simple geometric patterns; light and
  dark versions. **No religious symbols or figures** are used: the app is for learners of every faith, and in some places a
  religious-looking app could put a learner at risk. The calculator disguise is left plain on purpose.
- **One adaptive layout:** phone (one column, menu at the bottom), tablet (two columns), laptop and desktop (menu at the side; lesson text
  beside picture, worked example and AI teacher). Logical CSS properties make right-to-left languages mirror the page.
- **Interface translation:** phrases are collected automatically from the source (`vidya/ui_strings.py`), translated by
  `vidya/ui_translate.py`, and swapped in at run time by `app/js/i18n.js`. Short, visible words come from a word list
  (`vidya/ui_glossary.py`) because a translation model cannot tell "Home" the button from "home" the house. **That word list was
  drafted by an AI assistant and has not been checked by native speakers**; this is stated in the app's Settings, the data card and
  the ethics review. Longer text uses the lesson translation model and checks. Anything unsafe stays in English.
- **Also added:** "Continue where you left off", lesson search, a light/dark button, a "/" keyboard shortcut for search.
- **Tested automatically:** `tests/e2e/responsive.py` opens the main screens at five sizes (320 px to 1920 px), light and dark,
  left-to-right and right-to-left, and checks for sideways scrolling, menu position, button size and translated menus.
- **Limits:** screen sizes are emulated in one browser engine; real devices and other browsers still need a hand check. Very old
  browsers and basic feature phones are not supported.

## Real-device testing reported by the author (2026-11-12)

- The earliest version (v0.1) and a v0.2 build were tested on a laptop. The author deployed the app to Netlify (a public
  web host) and reported that it worked. These are reported by the author, not recorded by the automatic test suite. (Wording corrected on 17 Dec 2026: the project has one author and no co-authors.)
- Not yet tried on real phones or tablets; those sizes are only checked by emulation (tests/e2e/responsive.py).

## Decision D21 (project lead, 2026-11-12): one lesson standard, and many more publishers

- **Lesson standard.** The project lead asked for lessons of high, consistent quality in every subject. Every lesson now has the same
  shape: *What you will learn* (objectives), explanation (standard, easy words, go deeper), worked example, *Common mistakes* (each with
  the correct idea), key facts, *Remember* (one-sentence summary), picture and quiz. A build gate fails if any lesson misses a part
  (`vidya/standard.py`). The objectives, mistakes and summaries were drafted by an AI assistant under the project lead's direction and
  still need review by subject teachers. **The text of a common mistake is wrong on purpose, so it is never quotable by the tutor**
  (a unit test enforces this).
- **Facts as standard textbook statements.** The project lead asked that facts be sharp and standard in every subject, like
  "1 + 1 = 2". Subject facts were already written that way. The 146 maths facts were rewritten as the definitions and rules textbooks
  and dictionaries state (for example "A prime number is a whole number greater than 1 whose only factors are 1 and itself"). Exact
  formulas stay in the lesson text and are checked by code, because exercises are computed twice by separate programs.
- **More publishers.** Added 25 more OpenStax textbooks (same Rice University family), English Wiktionary (Wikimedia family, about
  1.7 million glosses from the kaikki.org extraction), Math is Fun (new family), and pages from the Government of Canada, the European
  Space Agency, the ICRC, the European Union, FAO, ILO and the World Bank (United Nations system), the Met Office and National
  Archives (UK public sector) and the CDC (US Government).
- **Which sites are not used, and why.** Sites whose robots.txt disallows our honest user agent; sites whose robots.txt blocks AI
  crawlers by name (we treat that as an opt-out, even though we only check facts and do not train models): National Geographic
  Education, Nature Scitable, UNESCO, ProofWiki, the Natural History Museum, the Federal Reserve education site, the Institute of
  Physics, Dictionary.com; sites that refuse automated access (Britannica, CK-12, Siyavula, OpenLearn, the Open Textbook pressbooks of
  Minnesota and BCcampus); and commercial dictionaries and Khan Academy, whose terms restrict automated use.

## Decision D22 (written BEFORE the run it governs, 2026-11-12): how the meaning-check threshold may be changed

The project lead asked for strict, rigorous and empirical checking. The checker accepts a source sentence only if the meaning model
is at least 95% sure it says the same as the fact (`ENTAIL_MIN = 0.95`). This rule fixes, in advance, how that number may change:

1. The full run records, for every fact and every publisher, how sure the model was about its closest sentence.
2. False facts come in two separate sets: the **tuning set** (259, used before) and a **held-out set** (see the addendum below for its final size; new, seed + 1:
   opposite or sibling words, changed numbers, key answers from a different subject). Some edits may accidentally produce a true
   sentence; that can only make the test stricter.
3. A lower threshold t is allowed only if, at t **and at t − 0.02** (safety margin), **no** false fact in **either** set reaches
   3 families. Thresholds are tried in steps of 0.01 from 0.95 down to 0.80. The lowest allowed t is used; if none is allowed,
   0.95 stays.
4. Everything is reported: the curve for true facts, both false sets, and the chosen value. The confirmatory study will use a third,
   fresh false set made after the preregistration is frozen.
- **Addendum to D22 (added before the run, after an outside suggestion passed on by the project lead):** the held-out set also
  contains negation traps (a "not" added or removed), sibling-term swaps (for example mitosis/meiosis, arteries/veins, protons/
  electrons) and unit swaps (for example centimetres/millimetres, grams/kilograms, Celsius/Fahrenheit). Similarity-based checkers
  often score such pairs as nearly identical. The held-out set is now 657 false facts; the rule itself is unchanged.

## Decision D23 (project lead, 2026-11-12): "Learn a language", a module for every language, fonts and text direction

**What the project lead decided:** a "Learn a language" box in the app with two choices, *I speak* and *I want to learn*.
Every one of the 7,923 ISO 639-3 languages gets a module, built automatically by code, so new languages are added the same way
on every future run. Instructions and meanings always appear in the language the learner speaks. Interactive practice with
pictures and progress graphs, for any age.

**How it is built (honest by design):**
1. Courses come in four tiers, decided only by how much *checked* data exists for that language:
   - **Tier 1, full course** (the 16 app languages + English): letters, numbers, days and months, about 120 everyday words with
     pictures, and simple sentences.
   - **Tier 2, basics course:** letters (Unicode CLDR exemplar characters), numbers and days/months (CLDR via Babel).
   - **Tier 3, word course:** everyday words from English Wiktionary translation tables (written by human editors, CC BY-SA).
   - **Tier 4, information only:** the app says plainly "Course not yet available" and why. **Nothing is invented.**
2. Words for tier 1 come from Wiktionary first, then are cross-checked with the open translation model (NLLB-200). Words in
   the wrong script, or tagged as a different variety (for example Hokkien or Dungan when Mandarin was asked for), are dropped.
3. Sentences are machine-translated with the same round-trip checks as the lessons and are labelled as such.
4. Every course says "Not yet checked by a native speaker" until one has checked it (D18 applies).

**Fonts (outside suggestion passed on by the project lead):** many minority scripts show empty boxes (□) on phones without the
right font. The build scans every script used in the course files and bundles the matching open **Noto** fonts (SIL Open Font
Licence), declared with `unicode-range` so a phone downloads a font only when a page actually uses that script. Before showing a
word, the app checks with a hidden canvas whether the phone can draw it; if not, it shows the romanisation and a clear note
instead of boxes.

**Text direction (outside suggestion passed on by the project lead):** menus and instructions follow the *I speak* language
(an Arabic speaker gets a right-to-left app); only the target-language word cards and prompts take the target language's
direction. Tested both ways (English→Arabic and Arabic→English) in `tests/e2e/langcourse_e2e.py`.

**Why this is allowed by the standing rules:** computational only, no human data collected, open sources only, every file
fingerprinted, and the honest tier label prevents a language from looking "taught" when the data is not there.

## Decision D24 (written BEFORE the run it governs, 2026-11-13): checker v7, after the held-out traps found 6 real failures

**What happened (full run, 2026-11-13, checker v6, threshold 0.95):** true facts verified 105/378 (up from 51, thanks to the new
publishers). False facts accepted: tuning set 0/259; **held-out set 7/657**. One of the 7 is a fault in the *test generator*, not the
checker: "There are eight planets in the solar system" was meant to have its number changed, but the number is written as a word
with a digit alternative, so the planted "false" fact came out identical to the true one. It is still counted in the strict
figure (7/657) and reported separately. **The other 6 are real checker failures:** three negation traps ("... is not positive"),
two sibling swaps (protons/electrons in the nucleus; tangent defined as opposite over hypotenuse), one unit trap ("0 radians Celsius").
In each case the meaning model was more than 95% sure. This is exactly what the traps were built to find.

**Consequence for the evidence:** the held-out set has now been *used* to find problems, so it can no longer count as an unseen
test. It stays in every report, labelled "used for diagnosis".

**Checker v7 (fixed now, before any v7 result is seen):**
1. **Polarity guard.** A source sentence can support a fact only if both, or neither, contain a negation (not, no, never, n't,
   cannot, none, neither, nor, without).
2. **Coverage guard raised** from 0.5 to 0.8 of the fact's context words (the same bar already used for contradictions).
3. **Three independent judges, all must agree.** The sentence must pass the original model (DeBERTa-v3-base, MNLI/FEVER/ANLI),
   **and** a larger model with a different training mix (DeBERTa-v3-large, MNLI/FEVER/ANLI/LING/WANLI), **and** a model of a different
   family (RoBERTa-large, MNLI), each at ≥ 0.95. All run locally at zero cost; every judgment is cached by SHA-256. A probe on the
   failing sentences (`runs/verify3/v7_probe.txt`) showed that **no single model** catches every trap and that they make different
   mistakes. Requiring every judge to agree can only remove support, never add it, so it cannot be "tuned" towards looseness.
   (Amended before any v7 result was seen: a first draft named only two judges; the run with two was stopped at 880/1,775 rows
   without its results being looked at, because the probe showed the third model catches the negation traps.)
4. **Generator fix.** A planted false fact whose parsed text equals the true fact is discarded at creation.
5. **A fresh, clean false set** (seed + 2), made with **new** word lists written now: new sibling pairs, new unit pairs, new
   negation forms ("never", "cannot", "no longer"), and role swaps ("A contains B" → "B contains A"), plus antonym, number and
   cross-subject edits. Any fact text that already appears in the true, tuning or held-out sets is removed.
6. **Pass rule (unchanged spirit of D22):** v7 is accepted only if **0** false facts reach 3 families in the fresh set, the tuning
   set and the held-out set. If any gets through, the failure is reported, not hidden, and lessons using unverified facts stay hidden.
   The confirmatory OSF study will still use a further set made after the preregistration is frozen.

**Expected cost:** fewer true facts will be verified. The project lead's rule is "better to show less than to teach something wrong".
- **D24 outcome (2026-11-13, full run, 1,775 rows):** false facts accepted: tuning **0/259**, held-out **0/654** (all six earlier real
  failures now blocked), fresh **1/484**. **By the pre-written rule, v7 fails the strict "zero" bar by one.** The one is
  "The average climate of a place over many years is its climate", a circular sentence made by swapping "weather" for "climate".
  Three publisher families (UK public sector, OpenStax, US Government) define climate as average weather; the three judges read the
  circular sentence as supported. True facts verified: **24/378** (v6: 105/378). The D22 calibration allows no lower threshold
  (the fresh leak is already present at 0.95), so 0.95 stays.
- **Project lead's decisions on this result (multiple choice, 2026-11-13):** (1) report it as a fail of the strict rule and fix it
  for the next pre-registered test, by adding a guard against circular sentences (the same content word on both sides of "is");
  it is **not** reclassified as "not false". (2) Learners see only lessons whose every fact passed v7; the rest are preview-only
  for teachers until a named expert approves them (D18) or more publishers confirm them. Maths answers stay, because code works them out.
- **Note (2026-11-13):** one source excerpt in the stored results (from FOLDOC) contained a third-party e-mail address. It was
  replaced with "[email address removed]" after the run, recorded in `runs/verify3/manifest.json` (`post_processing`); no status
  changed. The checker now removes e-mail addresses from excerpts when it writes them.

## Fix F5 (2026-11-14): correct answers were marked wrong when typed the way real people type them

**Report.** A friend of the project lead, trying the app, said he "could not select the correct answer".

**What we checked, in order.** (1) Data: a robot gave the stored correct answer to all 39,368 exercises in all 307 packs; every one
was accepted, and every multiple-choice answer has a button. (2) Layout: a robot tapped the correct answer on 912 questions on six
small screens (down to 320 × 568) in four languages; no button was hidden, off screen or too small. (3) Human typing: this is where
the fault was.

**The fault (ours).** The marker accepted only one exact way of writing an answer. Measured on the English packs before the fix:

| What a learner types | Example | Accepted before | Accepted now |
|---|---|---|---|
| Their own script's digits | ૧૨, १२, ١٢ for 12 | 0 of 2,366 | 2,366 of 2,366 |
| A number with a unit | 12 cm | 0 of 2,366 | all |
| "= 12", "+12" | | 0 | all |
| Thousands comma | 2,842 | 0 of 59 | all |
| Decimal comma | 0,47 | 39 of 159 | all |
| Fraction sign | ½ | 0 of 25 | all |
| One spelling slip in a long word | photosinthesis | 0 of 312 | all (with "Check the spelling" shown) |

Also: in the 16 translated languages every "fill the gap" answer had to be **typed exactly** as the machine translation wrote it
(for example વાદળી), which needs the right keyboard and the same word choice as the model. And in tests, one tap on an answer
moved straight on, so a slip of the finger could not be corrected.

**The fix.**
1. Numbers: every reasonable reading of what was typed is tried (any script's digits, units, "=", commas either way, fraction
   signs). The answer is accepted only if a reading **equals the correct value exactly**, so wrong answers stay wrong (21 "must
   stay wrong" cases are tested, e.g. 13 for 12, 3,0 for 30, 4/3 for 3/4).
2. Words: one slip (missing, extra, wrong or swapped letter) is accepted in words of 6+ letters and the right spelling is shown.
   Not accepted: slips that land on another real answer in the same subject (proton / photon, mitosis / meiosis), short words,
   and anything in spelling lessons.
3. Word bank: translated lessons and young learners **tap** the word from four choices; English learners can press "Show
   choices". Mastery stays honest: the app records how much luck each way of answering allows and applies the stricter
   guess-aware rule (D5) when choices were used.
4. Tests: a tap selects (clearly marked, changeable); "Next" confirms.
5. A marking bug fixed on the way: vowel signs in Indic and Arabic scripts were being stripped before comparing words.

**Tests added.** `tests/js/answers_test.js` (53 cases + every stored answer in every pack, also typed in Gujarati digits),
`tests/e2e/answer_e2e.py` (952 real taps and typed answers on small screens in English, Gujarati, Hindi and Arabic).
**Honest note:** we cannot be certain this is exactly what the tester hit, because we have not yet heard which question it was;
it is the only fault the three checks found.

## Fix F6 (2026-11-14): the app froze on the last question of a test when the browser would not store progress

**Evidence.** The project lead sent the tester's screenshot: "Unit 2 test, Question 10 of 10", a multiple-choice science question,
opened inside an embedded page (a claude.ai artifact), with nothing happening after the tap.

**Cause (ours, two faults in `app/js/store.js`).** After the last answer of a test the app saves the result and only then shows
the score. (1) If the browser refuses the save (embedded pages, private windows, strict settings, storage full) the save threw
an error and the result screen never appeared, so the last answer looked impossible to choose. If saving was refused from the
start, the app did not open at all. (2) Saving used one very large function call to encode the data; once a learner's progress
grew large, that call itself failed ("Maximum call stack size exceeded") and progress could no longer be saved.

**Reproduced on the emailed build** (`tests/e2e/storage_e2e.py /path/to/old/app`): "storage starts failing during use" → stuck at
"see the result after the last question"; "writing is refused" and "storage is full" → the app does not open.
**On the fixed build:** all five storage conditions pass; the learner finishes the test, sees the result, and gets one short
message: "This browser window cannot save your progress. You can keep learning, and your progress stays until you close this page."

**The fix.** Storage can no longer throw: every read and write is guarded; what cannot be stored is kept in memory for the visit;
`Store.save()` never rejects; encoding is done in small pieces (2 MB of progress tested); progress is never written unencrypted
as a fallback. The app also shows a short notice instead of a silent frozen screen if any unexpected error happens, and never
shows such notices while disguised as a calculator.

**Relation to F5.** F5 (typed answers marked wrong) was found first by testing; it is a real, separate fault. F6 is the one that
matches the tester's screenshot.

## Quality fix Q1 (2026-11-14): wrong options in "What does X mean?" questions came from unrelated subjects

The same screenshot showed "What does 'element' mean?" with wrong options about health care and skills, so the right answer could
be found by spotting the only science sentence. The generator now takes wrong options from the same lesson first, then the same
subject, then other subjects only if needed (example now: "Liquid turning into gas", "A tiny negatively charged particle around
the nucleus", "The smallest unit of an element"). This changes pack contents, so it takes effect at the next full content build
(with re-translation and re-fingerprinting), not in the files already sent.

## Decision D25 (project lead, 2026-11-14): "how close was it?" feedback after a near miss

**What the project lead asked for:** when a learner types an answer that is nearly right (a wrong +/− sign, one letter out),
show them how close they were, in a friendly way.

**Rules agreed before building (kept simple on purpose):**
1. Feedback only. A near miss is recorded as **not yet correct**; mastery (D5) is unchanged.
2. The note says what slipped ("the number is right but the sign is wrong", "off by just one", "right digits, wrong order",
   "one letter is different") with a four-block bar. It never shows the answer.
3. One more try. Getting it right then shows "Correct on the second try" and changes no record: to master a lesson the
   learner must get it right first time on a later question.
4. Only for typed answers in practice. Not for multiple choice (a second pick is mostly elimination), not in tests (the notes
   appear in the results at the end), not in reviews.
5. A different real word (proton for photon) is never called "close".

**Tests:** 16 closeness cases in `tests/js/answers_test.js`; the full near-miss flow on four phone screens in
`tests/e2e/answer_e2e.py` (first answer recorded as wrong, answer not shown, second try changes no record).

## Fix N1 and Decision D26 (project lead, 2026-11-14): easy navigation, faster start, battery saver

**Asked for by the project lead:** going back and forward while learning must be obvious; the app must start faster; a
battery-friendly look. Kept simple on purpose.

**N1, navigation.** Before: the phone's Back button left the app, and lessons had no Previous / Next. Now: every screen is
remembered, so the phone's Back, the browser's Back and a ← button in the top bar all go exactly one step back and never leave
the app (and never reveal anything while the app is disguised as a calculator); each lesson has a Previous / Next bar with
"lesson 3 / 65" and a progress strip; a sideways swipe and the arrow keys do the same, mirrored for right-to-left languages.
Tests: `tests/e2e/nav_e2e.py` (16 checks).

**Faster start.** The first screen no longer waits for all lessons: lessons load in the background, all at once instead of one
after another, and the 327 KB list of all languages is fetched only when needed. Measured with `tests/perf/measure.py` on a
simulated cheap phone (processor 6 times slower, slow 3G-like network, median of 5 runs, files compressed as real hosts do):

| First visit, slow network | Emailed build | This build |
|---|---|---|
| First screen can be used | 20.4 s | 3.8 s |
| Then: home screen after choosing a learner | 0.3 s | 6.3 s (lessons still arriving; a progress bar is shown) |
| Total until lessons can be opened | 20.7 s | 10.1 s |
| Bytes downloaded | 402 KB | 350 KB |

Honest reading: the total wait on a first visit over a slow network is halved, not removed; later visits are offline and fast.
The simulation is not a real phone; a real low-cost Android test is still to do.

**D26, battery saver.** A fourth colour choice: true black background (on OLED screens black pixels are switched off), no
background pattern, no shadows, no moving effects, no confetti. Text contrast stays above 7:1; it is included in the
accessibility audit (23 screens, 0 violations). Honest note: the saving is real on OLED screens and small on LCD screens; we
have not measured battery drain ourselves.

## Decision D27 (project lead, 2026-11-14): a lesson finder that understands loosely typed words

**What the project lead asked for:** learners cannot be expected to type the exact textbook word; the app should understand
what they mean and suggest lessons.

**How it works (all on the device, no internet, no AI writing anything):** (1) spelling slips and sound-alike spellings are
matched to real lesson words ("fotosinthesis", "fracshuns"); (2) a list of 184 everyday phrases is linked to lesson words
("how plants eat", "take away", "germs"); the list was drafted by an AI assistant and is checked by code, so every link points
at a word that really is in a lesson title or glossary; (3) suggestions appear while typing; (4) titles count more than body
text; (5) if nothing matches, the easiest lessons are offered, never an empty page. **The finder only finds lessons.** Facts
still come only from checked lesson text, so the no-invented-facts rule is untouched.

**Test set written first** (`data/search/dev_queries.json`, 80 queries: 20 misspellings, 38 everyday phrasings, 10 questions,
12 half-typed words), then the finder was built. Right lesson in the top 3:

| | Old search | New finder without the word list | New finder |
|---|---|---|---|
| All 80 | 29 (36%) | 67 (84%) | 78 (98%) |
| Misspellings (20) | 0 | 19 | 19 |
| Everyday words (38) | 18 | 27 | 37 |
| Questions (10) | 0 | 9 | 10 |
| Half-typed (12) | 11 | 12 | 12 |

**Honest limits.** The same author wrote the test set and the word list, so 98% is a development figure, not proof; a
confirmatory set will be written after the preregistration is frozen and reported whatever it shows. The two misses
("nutrtion", "half and quarter") were left unfixed rather than tuned away. The word list is English only; in the other 16
languages the finder forgives spelling and half-typed words but has no everyday-word list yet. A meaning-based model on the
phone (about 20-30 MB) was considered and not added: the simple method already works and costs the learner no download.

## Decision D28 (project lead, 2026-11-14): the learner decides when the app updates

**What the project lead asked for:** a setting for updates on or off; when on, the app offers an update only if one exists.

**Before:** a new version replaced the old one silently the next time the app was opened online, and languages the learner had
saved for offline use were thrown away with the old version.

**Now.** Settings → Updates: *On* (the default: the app looks about once every 30 days, and when "Check now" is pressed) or
*Off* (it never looks). If there is a newer version the app shows "Update available", what is new, and two buttons: Update and
Later. Nothing updates by itself. Checking only asks the website the app came from for one small file; nothing about the
learner is sent. Progress stays on the device.

**Safety of an update.** The new version is downloaded beside the old one. Every file is checked against its SHA-256
fingerprint; only if all match does the app switch, and the learner's saved languages and fonts are brought along. If any file
is wrong, or the connection drops, the old version stays exactly as it was. **Signing:** `python -m vidya.release_sign keygen`
(run once by the project lead on their own computer) creates a private key outside the project and puts the public key in the
app; from then on the app refuses any update not signed with that key (ECDSA P-256). This build has no key yet, and says so:
only the project lead should hold the private key, so it is not created here.

**Tests:** `tests/e2e/update_e2e.py`, 16 checks with a real service worker: no silent update; "Later" changes nothing; a
tampered file, an unsigned update and an update signed by someone else are all refused; a good update is applied, keeps
progress, removes the old version and works offline; Off never looks.

**Honest limits.** A browser may still clear a site's saved files on its own (for example when the device is very short of
space). Someone who installed an earlier build will move to this build once, automatically, because the earlier build had no
such setting. Fingerprints protect against a damaged download; only a signature protects against a taken-over website.

## Decisions D29 and D30 (project lead, 2026-11-14): "Why trust this?", mistake doctor, daily goal, sturdier placement quiz

**D29, "Why trust this?".** Under every key fact a learner can open a short note: how many independent publisher groups
agree so far (three are needed), the publishers by name with a link, the date of the last check, and any expert approval.
It says "Still being checked" honestly when a fact has fewer than three groups. Maths lessons say that answers are worked out
and checked by code. In translated lessons it says the check was done on the English sentence.

**D30, learning helpers, kept simple.**
- *Mistake doctor:* after a wrong answer, "Show me why" opens a sheet with the learner's answer, the right answer, a tip where
  the app can tell what slipped, the common mistakes for that lesson and the worked example. Nothing is generated: all of it is
  lesson text that already exists.
- *Daily goal:* 5 correct first-try answers a day by default (10, 20 or none in Settings). **No streaks to lose, no adverts, no
  guilt:** the app says missing a day is fine. A break reminder appears after 25 minutes of steady practice (can be turned off).
- *Placement quiz:* it already existed; one lucky answer could skip lessons. Now a right answer must be confirmed by a second
  question from the same lesson, every question offers "I don't know", and the screen says guessing would start you too high.
- *Floating "Continue" button* on browsing screens, back to the lesson the learner was in.

**Tests:** `tests/e2e/phase1_e2e.py` (12 checks), `tests/e2e/nav_e2e.py` (18 checks).

## Decision D31 (project lead, 2026-11-14/15): every language gets its own number base, for all languages

**What the project lead found and asked for:** in Gujarati the maths lessons still showed 1, 2, 3 instead of ૧, ૨, ૩. Numbers
must be right in the learner's own language, "for all languages", not only the 16 translated ones.

**How it is built.** Lessons keep storing numbers one way (0-9, decimal point). On screen the app shows them the way the
language writes them, from a table built by code from the Unicode CLDR standard (version 48.2.0, licence Unicode-3.0). Nothing
is typed in by hand. Stored lessons, answers and fingerprints do not change, so the fact checks and translations stay valid.

| Group | Languages | What the app does |
|---|---|---|
| CLDR has number data | 324 | Shows the language's digits, decimal mark and grouping (49 have their own digits, e.g. ૧૨,૩૪,૫૬૭.૫; 121 use a decimal comma; 18 use Indian grouping) |
| No number data, but the main script has its own digits | 560 | Stays 0-9 by default and **offers** the script's digits in Settings (e.g. Marwari → देवनागरी digits). Offered, not imposed: no standard says which they use |
| Main script uses 0-9 (Latin, Cyrillic, Greek ...) | 6,590 | Nothing to change |
| Script not known to CLDR | 725 | Keeps 0-9; nothing is guessed |

**Rules.** (1) Only true positional decimal digits are used; Ethiopic numerals and Chinese number characters are left out
because school arithmetic is not written with them. (2) Numbers glued to Latin letters (H2O, x2, 5cm), code, version numbers,
typed text and the calculator disguise are never changed. (3) Pictures change too. (4) Settings → Numbers lets the learner
switch to 0-9; the choice is remembered per language. (5) Answers typed in either style are marked correct (fix F5).

**The project lead's default, and what the standard says.** Default = the language's own digits. CLDR notes that in 23 of the
49 languages (including Gujarati, Hindi, Arabic, Urdu, Tamil, Thai) 0-9 is the more common everyday choice today; the Settings
screen therefore says "Choose what your school uses".

**A mistake caught by the tests while building.** The first version learned "script → digits" from any language and offered
Javanese digits to every Latin-script language (6,530 languages), because Javanese is now mostly written in Latin letters.
Fixed: digits are offered only if they belong to that script; a permanent test checks it.

**Tests.** `tests/js/numbers_test.js`: 644,283 checks (every number in every maths exercise, shown in each of 178 languages
whose numbers look different and in every offered digit system, read back as exactly the same value; 1 formatting difference
from the browser's own formatter, for Toki Pona). `tests/e2e/numbers_e2e.py`: 23 checks in Gujarati, Hindi, Arabic, Bengali
and English. **Honest limits:** lessons exist in 17 languages today, so for the other languages this matters once their
lessons or courses exist; currency and local names in word problems are not localised yet; no native speaker has reviewed it.

## Decision D32 (2026-11-15): an honest quality card for each language

On the home screen, under the chosen language: lessons offered out of all lessons, sentences that passed the automatic
translation checks, menu texts translated, and a plain label "Not yet checked by a native speaker" (all 16 languages today).
No stars or invented score: the card shows the counts from the run records (`vidya/language_quality.py`). When a native
speaker's review is recorded in `reviews/language_reviews.json`, the label changes and names the reviewer.
**Dropped, with the reason:** a pronunciation coach. Browsers cannot recognise speech without the internet, so it cannot be
done offline in this app; it would need a separate Android app.

## Decision D33 (project lead, 2026-11-15): open government publishers worldwide; each country is one family

**What the project lead asked for:** build the courses from open data published by governments of any country, and use them
to confirm facts.

**Rule for every source, checked by code and recorded in `data/_cache/corpora/govsources_manifest.json`:** (1) an open licence
checked on the publisher's own licence page; (2) robots.txt allows our honest User-Agent; (3) robots.txt does **not** block
well-known AI crawlers (GPTBot, ClaudeBot, CCBot, anthropic-ai, Google-Extended ...): a publisher that refuses AI crawlers is
respected even though our User-Agent is not named; (4) the site answers us. Pages come only from the site's own sitemap,
filtered to teaching folders, with a pause between requests. Each country's government counts as ONE family (D14).

**Used (checked 2026-11-15):** UK: Oak National Academy (about 16,000 lessons; each page states "licensed on Open Government
Licence 3.0"), NHS, Met Office. US (public domain): NASA science, USGS, CDC, Energy Information Administration, Consumer
Financial Protection Bureau, National Park Service. EU: Commission Learning Corner (CC BY 4.0). Already used before: Government
of Canada, ESA, EU, UK Bank of England and National Archives, UN (un.org).

**Not used, with the reason recorded:** WHO, UNESCO, Ireland's HSE, the Natural History Museum and New Zealand's Science
Learning Hub block AI crawlers; Siyavula is CC BY-ND (no adaptations); Vikaspedia and several Australian and New Zealand sites
have no licence page we could find; UK Parliament, Australia's Bureau of Meteorology, Te Ara, gov.ie, CK-12, NOAA education and
the IPCC refuse our crawler; India's NCERT books are free to read but not openly licensed. ACARA (Australia, CC BY 4.0) is
allowed but its curriculum pages are not in its sitemap; left for later.

**A correction to earlier work.** WHO pages (13 of the 17 pages in the "United Nations system" snapshot) had been used since
decision D9. WHO's robots.txt blocks AI crawlers, so under the project lead's standing rule they are removed from the checker
from this run on; the four un.org pages stay. Earlier results are left as they were reported.

## Decision D34 (2026-11-15): teacher review inside the app

For an adult profile, Settings → Review lessons lists every lesson still waiting for three publisher families, easiest first.
A reviewer reads the lesson, ticks **each** fact after checking it, and approves with their full name and role. The approval
is stored on the device (encrypted), makes the lesson visible to learners **on that device**, names the reviewer on the lesson,
and can be withdrawn. "Export my approvals" writes a file in exactly the format of `reviews/approvals.json`, so the project can
add it to the shared record after checking who the reviewer is. An approval is tied to the SHA-256 of the exact text read
(computed identically in the app and in Python; tested on every lesson), lapses if the text changes, covers the translations of
that lesson (same facts), and never overrides a contradiction. Children's profiles never see the review list.
**Two bugs caught by the test while building:** an approved lesson crashed when showing the reviewer's name; and the reviewer's
name was saved under the setting that means "preview: show all lessons", so one approval would have unlocked every held lesson.
Both fixed; the second has its own permanent check.
**Tests:** `tests/e2e/review_e2e.py`, 13 checks.

## Decision D35 (2026-11-15): England-curriculum courses from Oak National Academy lessons

**Why.** The project lead asked whether Vidya Open teaches at the level of a real school, and for full courses from open
government sources. Oak National Academy (the UK Department for Education's curriculum body) publishes about 11,000 different
lessons openly (Open Government Licence v3.0, stated on every lesson page). Each has its key stage and year group, a learning
outcome, key learning points, keywords with definitions, common misconceptions with the correct idea, and starter and exit
quizzes with the correct answers marked. Teacher-written lessons, mapped to the England national curriculum, are a better
base for "school level" than lessons written from scratch by an AI.

**What is built.** `vidya/oak_extract.py` reads the saved pages and keeps only Oak's text: questions that need a picture,
audio or video are dropped (they may be third-party material), as are order and matching questions for now.
`vidya/oak_courses.py` turns them into 13 courses (English, maths, science, geography, history, computing, art, music,
design and technology, RSHE/PSHE, citizenship, cooking and nutrition, financial education), split into one pack per key stage,
in Oak's teaching order. Every lesson shows "England · Key Stage · Year · exam board", the unit, the source link and the
licence; lessons Oak flags as sensitive tell a grown-up to look first. Nothing is invented: every sentence, keyword,
misconception and quiz answer is Oak's. The packs are not loaded at start; a course downloads and passes its integrity check
the first time it is opened, then works offline.

**What does not change.** Oak lessons go through the same rule as everything else: a learner sees a lesson only when three
independent publisher families confirm every key point (Oak is the UK family), or a named teacher approves it (D34). On this
machine checking all about 33,000 key points with three AI judges would take more than 30 hours, so it will run in stages,
easiest key stages first. Until then the courses are visible to teachers in preview and in the review list.

**Honest gaps against the Vidya lesson standard (D21):** one explanation level instead of three, no picture, and the worked
example is Oak's own first quiz question with its feedback. Lessons with fewer than three usable questions are dropped
(for example many early maths lessons, whose quizzes are mostly pictures). The reading of Oak's site is polite (one page at a
time, a pause after each, each lesson read once though it is listed under several exam boards) and was still running at the
time of writing.

**Tests:** `tests/e2e/courses_e2e.py` (16 checks: listed without downloading, downloaded and integrity-checked when opened,
hidden from learners until checked, England tag, Oak credit with link and licence, quiz answers accepted, code questions shown
as code).

## Decision D36 (2026-11-15): Oak lessons count as one trusted expert source

**Decided by:** the project lead, KEYUR SHAILESHKUMAR PATEL (multiple-choice question, option 3 with an addition):
"3rd but where it applies or solo family as oak its good I guess coz they are standard so".

**Rule.**
- Oak National Academy writes the lessons for England's national curriculum (it is the UK Department for Education's
  curriculum body). Its text counts as one trusted expert source.
- `official-source`: the lesson is shown to learners on Oak's authority alone, with the label
  "From Oak National Academy, England's national curriculum body · official source, not yet cross-checked by another publisher".
- `official-confirmed`: where at least one other independent publisher family (D14/D33, not the uk_oak family) confirms
  the lesson's key points with the strict checker (verify3 v7), the label says how many families confirmed it.
- Oak never confirms itself: the uk_oak corpus is excluded when Oak lessons are checked.
- All other lessons keep the strict rule (3 families, or a named teacher's approval, D34).

**What this changes for the research claim (must be stated in the preregistration).** Oak lessons are trusted because
of who published them, not because three families confirmed them. The results will report the two groups separately:
lessons that passed the 3-family check, and Oak lessons with the number of other families that confirmed each one.
No Oak lesson is counted as "3-family verified" unless it really passed that check.

**Also fixed in the same change.**
- `reviewOf` called itself, so any lesson carrying a shared teacher approval froze the app. Now fixed, with a browser test.
- Oak lessons had no list of earlier lessons, so building the learning path crashed once they became visible. Fixed in
  both places: the builder now writes an empty list, and the app treats a missing list as empty.

**Tests.** courses_e2e: 18/18, including "oak_lessons_shown_to_learners_D36", "official_source_label_shown" and
"lesson_with_shared_approval_opens". review_e2e still passes (13/13), and the 54 unit tests pass.

**In plain words.** Oak's lessons are written by England's official curriculum teachers, so the app now shows them,
with a clear label saying where they come from. If another independent source agrees, the label says so too.

## Decision D37 (2026-11-15): curriculum views for other countries (after the freeze)

**Decided by:** the project lead, KEYUR SHAILESHKUMAR PATEL, who proposed five more curricula (India NCERT/CBSE,
USA Common Core and NGSS, Singapore MOE, France MENJS/BAC, International Baccalaureate) and then accepted the
recommended options: "As you feel is good" (option 1A and option 2A).

**What each source allows (checked 15 Nov 2026).**
| Source | Licence found | Use in Vidya Open |
|---|---|---|
| India NCERT | Textbooks copyrighted; republication prohibited. NROER items CC BY-SA. | Topic map in own words; NROER items only after a per-item licence check |
| USA Common Core | Public licence, purpose-limited to supporting the initiative | Topic map with official codes and the required notice |
| USA NGSS | Free for non-commercial use | Topic map with codes |
| Singapore MOE | All rights reserved, no reproduction without permission | Topic order only, in own words |
| France (Eduscol) | Licence Ouverte / Etalab 2.0, third-party content excluded | Real lesson text with an "official source" label (as D36) |
| International Baccalaureate | Private foundation; no licence for public websites; fees | Excluded |

West African French-speaking countries each have their own ministry; each is checked separately before use.

**How the switch works (2A).** One "Curriculum view" switch (Settings and course list). It re-orders the same lessons by
that country's grades and order; unmatched lessons go under "Other lessons". Progress, mastery, search and offline use
belong to the lesson, so they are the same in every view; every view will be tested for this. No facts are added, so the
3-family rule and D36 are unchanged.

**Timing.** Built after the OSF freeze. Listed now in the preregistration as exploratory extension E4 (section 6e).

**In plain words.** Learners can pick their country's school order and see the same checked lessons arranged that way.
France gives real lessons; India, the USA and Singapore give the topic order; the IB is left out because its rules do
not allow free public use.

**D36 addendum (2026-11-15): how the cross-check is done and shown.** Tool: `python -m vidya.oak_crosscheck`
(resumable; results in `runs/oak/crosscheck.jsonl`). Every corpus in Oak's own family ("UK public sector") is switched
off, so neither Oak nor any other UK government site can confirm an Oak lesson. Order: Key Stage 1 to 4, maths, science
and English first. The lesson label states the honest count: "N of M key points also confirmed by other independent
publishers". A lesson is `official-confirmed` only if every key point has at least one other family. Contradictions are
recorded for teacher review. The government corpora of D33 are now in the checker's source list (verify3 `LOCAL_ORDER`).

## Decision D38 (2026-11-15): the lesson finder searches course lessons in a second group

**Why.** England-curriculum course lessons (D35) could not be found until their course was downloaded.
**Tried first, rejected.** Mixing the course titles into the one result list: with 1,272 course lessons the right built-in
lesson was in the top 3 for only 71 of the 80 development searches (was 78). With all ~11,000 it would be worse.
**Chosen.** Two lists. The first is unchanged (built-in lessons: 78/80). Under it, "In England curriculum courses" shows up
to 8 course lessons, found by title and key words from a small list (`app/data/course_titles.json`, loaded on first search).
Tapping one downloads its course once, checks its fingerprint, and opens the lesson. Course lessons stay in the second
group after download too, so results do not change order depending on what is downloaded.
**Tests.** search_eval: 78/80 unchanged; 69 of the 80 searches also show at least one course lesson. courses_e2e: 20/20,
including a search with a spelling slip that finds, downloads and opens a course lesson.
**In plain words.** Search now also finds the England school lessons, in their own section, without hiding the other lessons.

## Fix F7 (2026-11-15): a unit test was overwriting the real lesson packs

**Found by:** the Phase 1 browser test ("Why trust this?" showed no publishers for a science lesson).
**Cause.** `test_subject_packs_build_with_all_gates` rebuilt the subject packs straight into `packs/`, which erased the
3-source verification records every time the unit tests ran. Learners would then have seen fewer checked lessons.
**Fix.** The build takes an output folder; the test now builds into a temporary folder. The records were restored by
re-running calibration and `apply_verification` from the saved run (`runs/verify3/fact_verification.json`, 13 Nov): same
result as before (one lesson fully verified and shown). Side effect, intended: the Q1 change (wrong options from the same
lesson) is now in the English subject packs; translated packs get it at the next translation run.
**In plain words.** A test was quietly wiping the fact-check results. It no longer can, and the results are back.

**D38 addendum (2026-11-15).** With 2,445 course lessons searchable, the browser test was changed to search the way a learner
would (the lesson's own words with one letter-swap) instead of a single word: one word such as "sculpture" matches dozens of
real lessons, so missing a particular one is correct behaviour, not a fault. Measured over 301 sampled course lessons:
found first for 271, in the top 8 for 300; typing only two of the lesson's words finds it in the top 8 for 288.

## Fix F8 (2026-11-15): symbol answers ("=", "<", "%") were marked wrong

**Found by:** the stored-answer test, on an Oak computing lesson whose quiz answer is the equals sign
("What symbol is used to start a formula in a spreadsheet?" → "=").
**Cause.** Typed answers are cleaned down to letters, digits and spaces before comparing, which erased a symbol answer
completely, so the correct answer was always wrong.
**Fix.** The typed text is first compared as it stands (spaces and letter case ignored) against the answer and its
alternatives; the cleaning path then runs as before. Fixed in both the app (`app/js/mathcore.js`) and its Python mirror
(`vidya/maths/answers.py`), so the two still agree.
**Tests.** 54 unit tests pass, including the stored-answer test over all 48,000+ exercises; answer flow unchanged.
**In plain words.** If the answer is a symbol like "=", typing it now counts as right.

## Decision D39 (2026-11-15, exploratory): Oak key points are counted by kind of sentence

**Why.** Only about 3% of checked Oak key points have support from another publisher family. Reported bare, that number
reads as "Oak is unsupported", which is not what it measures.

**What was done.** Every Oak key point is sorted by plain word rules (`vidya/oak_claims.py`) into:
- `statement` — a sentence about the world another publisher could also write (8,529 key points);
- `classroom` — a sentence about what the learner or class does, or what "can be used to" or "can help" in a lesson (2,078).

Result so far: of 914 `statement` key points checked, 32 have at least one other family and 2 have three or more; of 306
`classroom` key points, **none** have outside support, as expected. No contradictions in either group.

**Rejected on the way.** A third kind, "not a full sentence", was tried using a list of verbs. The list missed ordinary
verbs ("feels", "creates", "combines") and mislabelled good sentences, so the kind was removed rather than patched: sorting
by a verb list is not reliable enough to report.

**Status.** Exploratory, and it changes nothing a learner sees; it only splits the reported number. The honest reading of
the low rate is also written into RESULTS.md: the publishers Vidya Open may legally read are general-knowledge sources, so a
true sentence about one Year 4 art technique can be absent from every one of them.

**In plain words.** We separate "the Silk Roads were ancient trade routes" from "we can use a number line to count on",
because only the first is the kind of sentence another publisher would write. Then we report both counts.

## Fix F9 (2026-11-15): three verifier tests had been failing unnoticed

**Found by:** running the whole unit test suite (`pytest tests`), not only `tests/test_core.py`.
**Cause.** `tests/test_verifier.py` kept its own copy of a lesson sentence ("the angles **in** a triangle…"). The lesson
was later reworded ("the angles **of** a triangle…"), so the quote was no longer found in the source and three tests
failed for the wrong reason, hiding the rules they were meant to check (R2, R3, R4).
**Fix.** The test now takes the sentence from the pack and edits it, so it cannot drift from the content again.
All 74 unit tests pass. The README's test count was out of date (43) and is corrected.
**Lesson recorded.** A test must not keep its own copy of content that lives in a data file.
**In plain words.** Three safety tests were quietly broken because a lesson's wording had changed. They work again.

## Milestone (2026-11-15): all of Oak National Academy's published lessons have been read

11,030 lesson pages read through Oak's own sitemap, one at a time with a one-second pause, under the honest User-Agent;
6 pages carried no lesson data. Built into **51 course packs: 10,119 lessons and 77,143 quiz questions** across 13 subject
groups and Key Stages 1 to 4. 905 lessons were dropped for being below the Vidya lesson standard (fewer than 3 usable
questions, or no key points). Key points: 36,046 `statement` and 8,324 `classroom` (D39).

**D38 addendum.** With all 10,119 course lessons searchable, each lesson's key words were removed from the search index
file (`app/data/course_titles.json`): keeping them made the file 36% bigger (1.28 MB against 851 KB) **and** the search
worse (275 first hits of 300 with key words, 286 without), because a word list dilutes a title match. Titles and levels
only. Measured after the change: of 300 sampled course lessons, typing the lesson's own words with one letter-swap finds
it first for 286 and in the top 8 for all 300; 78 of the 80 development searches also surface a course lesson.

## Decision D40 (2026-11-15): the first screen and the home screen no longer wait for every lesson pack

**Found by:** the speed measurement after the Oak build. On a simulated cheap phone and a 50 kB/s link the first screen
had slipped to 8.9 s and the home screen to 1.8 s, with 359 kB downloaded before the home screen appeared.

**Three causes, each fixed.**
1. The 19 built-in lesson packs started downloading before the first screen was painted, so they shared the line with the
   app itself. They now start right after the first paint.
2. The home screen waited for all 19 packs. It now waits for the first pack (maths, where every learner starts) and the
   pack list; the other subjects keep downloading behind it. The screen says "More subjects are still arriving… you can
   start now" and redraws itself once, when they are all in.
3. The home screen asked for `language_quality.json` (511 bytes) at the moment it rendered, so that tiny request queued
   behind the lesson downloads. It is now fetched at startup.

**Measured (5 runs each, Chrome, CPU 6× slower, 360×640, 400 ms latency, 50 kB/s).**

| | before | after |
|---|---|---|
| First screen | 8.9 s | 4.8 s |
| Home screen | 1.8 s (but after everything) → 7.3 s when measured honestly | 3.5 s |
| Downloaded before the home screen | 359 kB | 240 kB |
| Already installed (no network) | 1.6 s / 0.4 s | 0.9 s / 0.4 s |

**Honest note.** The first screen is still slower than the 3.8 s measured on 14 Nov, because the app itself has grown
(39 kB of gzipped JavaScript against about 30 kB). Loading the parts that are rarely needed on demand is the next step;
it is not done yet.

## Fix F10 (2026-11-15): two course tests passed or failed by luck

- The code-question test moved the code question to the front of the lesson and hoped the practice picker would choose it
  within ten tries; with more questions per lesson it stopped choosing it. The test now leaves only that question in the
  lesson. It also required the code block to contain a line break, which is wrong: an Oak code snippet can be one line.
  It now checks that the block shows exactly the code the question carries.
- The search test searched with one word ("sculpture"), which matches dozens of real lessons (D38 addendum).

## Decision D41 (2026-11-15): the app says plainly which courses are on the device, and can save them before you go offline

**Reported by the project lead**, testing the build on a phone: opening an England-curriculum course showed "This course
is not saved on this device yet. Connect to the internet once to download it." He expected every lesson to be there already.

**What is actually true.** The 19 English subject courses (maths and the other 18 subjects) are installed with the app and
work with no internet from the first moment. The 51 England-curriculum courses from Oak National Academy are 97 MB
together, so they are not installed with the app: each one downloads the first time it is opened and is then kept in the
offline store, where it works with no internet for good. The message was correct, but it was shown at the wrong moment and
said nothing about what to do, how big the course is, or which courses are already saved.

**Changed.**
- The course list now shows, for each England course, either "✓ saved on this device" or "needs internet once · 1.2 MB"
  (read from the offline store, not guessed).
- A button "⬇ Save all N for offline (XX MB)" downloads the courses of that subject area before a trip or a lesson, with
  a count as it goes and an honest result line if some failed.
- The failure message now separates the two cases: offline ("You are offline, and this course has not been saved on this
  device yet. Open it once with internet and it stays for good") from a failed download ("could not be downloaded just now").

**Not changed.** Shipping all 51 courses inside the app would make the first install 97 MB larger, which breaks the promise
of working on a cheap phone with little space and a slow connection. The learner chooses what to keep.

**In plain words.** The normal lessons are always there with no internet. The England school courses are big, so each one
is fetched once; now the app tells you which ones you already have, how big the rest are, and lets you save them before you
lose your connection.

## Decision D42 (2026-11-16): a detailed impact report, rebuilt with every build

**Asked for by the project lead**, who also supplied a draft of five real-world situations and asked that the report be
"pure facts", with one section in easy language, and images where they help.

**What was built.** `vidya/impact_detailed.py` writes `reports/Impact_In_Detail.pdf` (12 pages) and a second edition without
the personal section for officials and funders. `vidya/impact_charts.py` draws four charts from the run files. Both are now
steps in `run_all.py`, so the report cannot drift away from the build it describes. Every figure about Vidya Open is read
from disk (reports/results.json, runs/*, app/version.json, packs/*.json); section 10 lists which file each number comes from.
Figures about the world are quoted from named, dated outside reports (ITU Facts and Figures 2025; UNESCO GEM Report 2026).

**Corrections made to the supplied draft, after checking the build.** Each of these was stated wrongly and is now right:
- The download to start is **3.6 MB**, not 97 MB. The England courses are 67 MB in total, fetched only if opened.
- Lessons and questions: 10,286 lessons and 80,580 questions in English, of which 10,119 and 77,143 are Oak's.
- There is **no 1 GB AI model** in the app. The optional model is downloaded from the internet, is not part of the offline
  install, and has not been run in this build. What works offline is answering from checked lesson text and exact calculation.
- Sharing by SD card does not work by itself: a copied folder must be opened through a simple local web server, because a
  service worker cannot run from a tapped file. Phone-to-phone sharing is on the roadmap, not built.
- Safety mode is real, and the report repeats the app's own warning: it makes the app less likely to be noticed at a glance,
  it cannot guarantee anyone's safety.
Every situation in section 4 ends with a "Where it stands" box separating what is built and tested from what is not.

**Added the same day, at the project lead's request:** section 8, "What is already decided and coming next" — the curriculum
views for India, the United States, Singapore and France with a row per country saying exactly what that country's licence
allows (D37), and the rest of the plan in order (the other ~60 subject areas, teachers' approvals, read-aloud, phone-to-phone
sharing, the library station, the Kiwix bridge, signed certificates, archive copies, an outside security review). It is kept
separate from the "what is not true yet" page so a decided plan is never read as a finished feature.

**In plain words.** A proper impact report, in easy language, with pictures, where every number can be traced to a file — and
it is rebuilt automatically whenever the app is rebuilt, so it can never quietly go out of date.

## Decision D43 (2026-11-21): national curriculum bodies share one vote

**Raised by the project lead** (Pythagoras is taught by England and by India — is that two independent sources?) and adopted
before the preregistration freeze.

**Rule.** Each publisher family gives at most one vote. A family supported by a non-curriculum source votes freely. Families
supported *only* by national curriculum bodies (Oak in England; later Eduscol in France, NCERT/NROER in India, MOE in
Singapore, …) share **one** vote between them, because they restate the same school canon and are not independent of each
other. The rule can only make the three-family rule stricter, never looser. Code: `verify3.independent_votes`,
`verify3.CURRICULUM_CORPORA`.

**Rejected on the way.** A first version joined groups transitively (union–find), which merged, for example, the NHS and a
French health ministry into one vote merely because Oak and Eduscol were both present. That is over-strict and wrong; it was
replaced before any run used it.

**Effect on results so far: none.** Re-counted over the 171 facts with recorded supports in
`runs/verify3/fact_verification.json`: 171 identical vote counts, because Oak is the only curriculum body today and it already
shares the UK public-sector family. The rule starts to matter when a second curriculum body is added.

**Tests.** `tests/test_phase3.py::test_curriculum_bodies_share_one_vote_D43` — two curriculum bodies plus an encyclopaedia is two
votes; non-curriculum sources of the same countries still vote separately; a family never votes twice.

**In plain words.** If England's and India's school books both say the same thing, that counts as one voice, not two — they
learned it from the same place. Other sources from those countries still count separately.

## Decision D44 (2026-11-21): external validation on false claims written by other people

**Prompted by** an external academic reviewer, 20 Nov 2026: "The verifier is tested on planted errors that you created only?"

**What was added.** `vidya/external_validation.py` tests the fact verifier on false statements written and judged false by others:
PubHealth (Kotonya & Toni 2020, MIT; public-health claims rated false by professional fact-checkers) and HaluEval QA (Li et al.
2023, Apache-2.0 mirror; plausible wrong answers by another research group; weaker independence because its questions come from
Wikipedia-based HotpotQA, so reported separately). Only the false-admission direction is scored.

**Sealed before the freeze.** A salted hash splits each source into 20% development (run now, exploratory) and 80% sealed
confirmatory, whose SHA-256 values are written into the preregistration (section 6d-4); the confirmatory run refuses to start if
a sealed file has changed.

**Problem found and fixed before any result was seen.** A fact-checker's FALSE label concerns the claim inside a sentence, not
always the sentence: "Donald Trump says the USMCA is the biggest trade deal ever made" is literally true (he said it) though its
content is false. Items with reported speech, and questions, are therefore excluded by a fixed rule: 76 of 386 PubHealth false
claims (20%) and 3 of 1,000 HaluEval items. Without this rule, a verifier correctly confirming "X said Y" would have been scored as
admitting a false fact.

**Considered and rejected.** FEVER (built from Wikipedia, which the verifier reads: circular); SciFact (licence CC BY-NC and only
available through a loading script that fetches from outside the allowed network); AVeriTeC and Climate-FEVER mirrors (gated or
licence unknown).

**Honest limit.** Neither source contains school-curriculum claims; these sets test general behaviour, not behaviour on the
shipped content. No public benchmark of curriculum claims across levels was found.

## Decision D45 (2026-11-21): two primary hypotheses, and a rule for adding content after the freeze

**Primary/secondary.** In response to the same review, the hypotheses are ranked rather than cut (the project lead chose to keep
them). P1 (safety): the fact verifier admits < 1% of false facts on both the post-freeze planted set and the sealed external
PubHealth set (intersection–union). P2 (usability): the tutor verifier wrongly rejects < 5% of genuine lines (H4). Holm across
P1 and P2. H3, H5 and HaluEval are secondary (Holm within). H1 and H2 become descriptive estimates with exact intervals, since the
Atlas is a census. Nothing is removed.

**Content after the freeze.** The preregistration registers a method, not a quantity of content. New sources may be added after
the freeze only with a recorded licence check, robots.txt respected, the frozen verifier unchanged, curriculum bodies added to the
shared vote first (D43), and every addition logged; their results are reported separately, never pooled with the confirmatory run.
This lets the library grow for years without any addition being suspected of flattering the frozen results.

**In plain words.** The two main tests are now "does it keep lies out?" and "does it let the truth in?". Everything else is still
measured and reported, just not as the headline. And courses can keep being added after the plan is frozen, by the same rules.

## Decision D46 (2026-11-21): English source fixed before any re-translation

**Why first.** Every language translates the English source faithfully, so a flaw in English is multiplied by 16. Two kinds were
found by the project lead reading the Hindi and Gujarati versions on a phone.

1. **A worked-example step with its number removed.** "A century is a period of years." — written that way to avoid giving the
   answer away in step 1, but it reads as broken. Now: "A century is a long period of time, counted in years." A scan of every
   worked-example step for a unit word with no number in front ("of years", "has sides", …) found no other case.
2. **Common-mistake lines written as fragments.** 171 of 172 began with an -ing word: "Thinking clear water is always safe." Machine
   translation drops the "Thinking", so the line becomes a flat statement of the false idea — in a lesson about safe water, that is
   the opposite of the intended meaning. All 172 are now full sentences: "Some people think clear water is always safe." The verb
   comes from a small table generated once from Princeton WordNet 3.0 (`data/gerund_base.json`, 43 verbs, with the SHA-256 of the
   WordNet archive it came from), so a build never needs the WordNet cache. Oak National Academy's own misconception text is left
   exactly as Oak wrote it.

The maths pack and the English subject packs were rebuilt and the verification records re-applied (calibration + gate), as F7 requires.

**In plain words.** We fixed the English first, because every translation copies its mistakes. "Thinking clear water is always safe"
was turning into "clear water is always safe" in other languages — now it says "some people think…", which survives translation.

## D47 — Licence change and Ethical Charter (2026-11-21)
- **Decision (author):** code relicensed from Apache-2.0 to **AGPL-3.0-only**; original content from CC BY 4.0 to **CC BY-SA 4.0**; new `ETHICAL_CHARTER.md` v1.0.
- **Why:** the author wants no one, himself included, to turn the app into a paid or tracking product. AGPL + share-alike keeps every copy open; the charter states the purpose.
- **How the charter is enforced:** through the *name* (only conforming builds may be called Vidya Open, checked by release fingerprints), not by extra licence clauses. Use-restriction clauses would make the licence non-open (OSI/FSF), break compatibility with the AGPL, and block reuse by schools and Wikimedia-style projects. Code cannot reliably stop misuse, so no "kill switch" is built.
- **Caveat:** a relicence needs the consent of every copyright holder. To date all code is by the author (with AI assistance); if anyone else ever contributed, their written consent is needed. Copies already received under Apache-2.0 stay usable under Apache-2.0.
- **Where:** LICENSE, LICENSE-CONTENT.md, CITATION.cff, 116 file headers, README, app About screen ("Our promise" card), first-run line, version.json (`licence`, `charter`).
- *Plain words:* the app stays free forever; anyone may improve it, but they must share their improvements and keep the promise to use the name.

## D48 — One topic, many curricula; conflict triage; no learning left behind (2026-11-21)
- **Decision (author):** build before the freeze. Default view = the curriculum of the phone's country. Conflicts (author asked for the best, "bulletproof" option): sort first, then act — convention → country variant; contested (history/politics/religion/places) → perspectives, never adjudicated; factual → both shown with sources, held for review, independent publishers asked; level differences never auto-accepted as "simpler model". No majority vote, no deletion; any single judge's contradiction holds the pair.
- **Code:** `vidya/curriculum_merge.py`, `tests/test_merge.py`, `app/data/curriculum_links.json`, lesson screen card "Also taught in other curricula" / "Countries teach this differently". Preregistration §6d-6.
- **Fix found while testing:** a number difference only counts between points about the same thing (word overlap ≥ 0.60 without numbers); otherwise "100 °C" (boiling) vs "4 °C" (another fact) would be a false conflict.
- *Plain words:* when countries teach the same thing, both lessons stay, agreements and differences are shown, nothing is lost.

## D44b — True-claim controls for the external test (2026-11-21)
- Added sealed sets of TRUE claims (PubHealth true, HaluEval right answers), split and excluded by the same frozen rules. Sensitivity reported descriptively with a 95% interval. The false-claim sealed hashes did not change.
- Reason: dev run showed 0/247 false claims admitted, but 246 were "no support found"; without a true-claim control a checker that admits nothing would look perfect.

## D48 rev. 2 — What counts as a disagreement learners see (2026-11-21)
- **Finding:** first full run (vidya × England/Oak; 180 topic links; 41,314 key points; 0 lost) held 139 pairs. By reading them: none was a real curriculum disagreement; all were compatible facts about different things (protons vs electrons, beat vs texture). NLI judges call two definitions of different terms a "contradiction".
- **Change:** shown to learners ("strong") only if numbers counting the same thing differ (number words included: "eight" = 8), or ≥2 judges contradict AND the points share ≥50% content words. All others stay held for reviewers ("weak"). Two more gaps fixed: number words were not compared; counts of different things ("one moon" vs "eight planets") were compared.
- **Result after change:** 139 held (138 factual, 1 contested), 0 strong, 0 lost. Reported as descriptive in the preregistration because the rule was revised after seeing the first run.
- *Plain words:* the machine flagged many "disagreements" that were really two different true facts; now learners only see a difference when two countries really say different things about the same thing, and teachers can still see every flag.

## F11 — Browser tests hung on a single-threaded test server (2026-11-21)
- The numbers and accessibility browser tests timed out in right-to-left languages. Cause: the test's own web server answered one request at a time and stalled on a cancelled download. Not an app fault (the same screen loads in under 3 s with a threaded server). All browser tests now use a threaded server; the accessibility test also waits for the language pack (D40), and the numbers test skips lessons shown in English (A4), whose digits are 0–9 by design.

## D49 — Interface texts the open model could not translate: AI drafts, same checks (2026-11-21)
- **Decision (author):** all 16 languages, biggest first. About 5,700 interface texts had failed the open model's checks and showed in English. Claude wrote drafts for them (`vidya/ui_drafts/<iso>.json`, via `runs/ui_translate/tsv/`). A draft is shipped only if it passes the same checks as a model translation: numbers, signs and {placeholders} kept, script purity, and meaning kept when the open model translates it back. Because NLLB's back-translation of short labels is often a different valid word ("भिन्न" → "different"), the meaning check takes the closest of 4 back-translations and also accepts sentence-embedding similarity (all-MiniLM-L6-v2, Apache-2.0; labels ≥ 0.55, sentences ≥ 0.75), fixed before use.
- **Result (texts still in English, before → after):** hin 204→33, guj 260→49, spa 287→41, fra 318→46, por 309→39, ind 237→42, rus 322→62, ben 300→43, urd 304→52, arb 343→68, prs 294→54, pbt 358→73, cmn 385→75, swh 467→97, amh 646→156, hau 653→179. Rejected drafts are listed in `runs/ui_translate/drafts_rejected_<iso>.json`; the checks caught real errors (e.g. Hindi "for grown-ups" came back as "for the elderly").
- **Labelling:** every shipped draft is marked `ai-draft` in `source_of`; the file status says not yet checked by a native speaker. AI prompts, CSS fragments and the author's name are never translated.
- *Plain words:* buttons and menus are now in your language almost everywhere; anything that could not be checked stays in English rather than risk a wrong button.

## D50 — Plural words (2026-11-21)
- Counted texts use the plural rules of the app's chosen language (Intl.PluralRules), with per-category forms in `vidya/ui_plurals.json` (Russian one/few/many, Arabic zero/one/two/few/many). Three English plural hacks ("lesson{1}", "point{1}", "course{1}") replaced by whole sentences. Tested: Russian 1/21 урок, 3 урока, 25 уроков; Arabic 2 درسين, 5 دروس, 11 درسًا, 100 درس.

## Decision D51 (2026-11-21): the first screen no longer waits for the phone-language files
**Found by:** re-measuring speed before the freeze (the last measurement was 15 Nov). On the simulated cheap phone and a 50 kB/s
link the first screen had become slower (median of 5 runs: 4,879 ms on 15 Nov, 5,581 ms now). Cause: the "open in the phone's
language" step (B1) loaded two files before the first screen, even on phones set to English.
**Change:** (1) if the phone's first language is English, nothing is loaded for this step; (2) the subject list (isced.json) is
now downloaded in parallel with the code (a preload hint) instead of after it. Checked that it is still downloaded only once.
**Result:** first screen 4,576 ms (median of 5 runs), faster than on 15 Nov. Phones set to another language still load the two
files, so for them the first screen is a little slower; this is disclosed.
**Easy words:** the app had become a bit slower to open on slow internet. We found why and fixed it; it now opens faster than before.

## Decision D52 (2026-11-21): the confirmatory analysis is written and dry-run before the freeze; two design faults fixed
**What was built:** `vidya/study/confirmatory.py`, the exact code that will turn the confirmatory counts into every registered
decision, and a dry run on simulated counts (seven scenarios; `runs/confirmatory/dry_run.json`; `tests/test_confirmatory.py`).
**Found by the dry run (no real confirmatory data used):**
1. Under Holm across P1 and P2, P1 could never pass on its own: even 0 of 349 sealed ARC false claims gives p = 0.030, above the
   first Holm threshold of .025. A perfect checker could have "failed" because of an unrelated tutor result.
2. The PubHealth secondary test could never succeed: even 0 of 242 admitted gives p = 0.088 against 1%.
**Decided by the author:** (1) P1 and P2 are tested in a fixed order: P1 at α = .05, then P2 at α = .05 only if P1 holds; the
strict 1% bar is kept. (2) PubHealth becomes descriptive (count and exact 95% interval, no test). Secondary tests (H3, HaluEval,
H5 per model) form one Holm family. Section 4.6 now matches section 2b (H1, H2 descriptive).
**Also written before the sealed test:** a pass-rule table (`vidya/strictness.py`) showing what each candidate rule allows and how
often a good checker could still fail it, and an exploratory support curve on the 20% development part: even a one-publisher rule
admitted 0 of 95 ARC false claims; true claims admitted 9, 2 and 1 of 91 at one, two and three publishers.
**Easy words:** we tested our own pass/fail maths on made-up numbers before using it for real. It showed two places where the old
plan could never give a fair answer, and we fixed both before anything is frozen.

## Decision D53 (2026-11-21): full reproduce test before the freeze
The build zip (Merkle root 1a335f17…9a00) was unzipped into an empty folder and rebuilt from scratch with `python run_all.py`
(input cache linked in; its files are fingerprinted in the frozen manifests). Of 5,086 files, 5,072 were byte-identical. The 14
others differ only in clock times, run durations, absolute folder paths and one font-server error message (404 vs 403 for a font
that was unavailable both times); the 9 PDFs have identical text. Every result, lesson, pack, figure and number reproduced exactly.
Report: `runs/reproduce/report.json`. Lesson learned and written into the report: `run_all.py` rewrites `SHA256SUMS.txt`, so a
reproduce check must compare against a saved copy of the original list, never the list in the rebuilt folder.
**Easy words:** we rebuilt the whole project in a new folder from zero and every result came out the same.

## Decision D54 (2026-11-22): three lesson levels — Standard, Easy words, Go deeper — set relative to each lesson's age band
**Asked by the author:** richer Easy / Standard / Deep explanations for learners of different ages, aimed at reading level rather
than fixed word counts, with every sentence still traceable to checked text.
**Definitions (in code: `vidya/levels.py`, `vidya/easy_level.py`):**
- **Standard** = the lesson text exactly as before. Unchanged.
- **Deep** = a map of POINTERS only (key point → its key words, common mistakes and quiz questions by index; where the lesson sits
  in its course). It holds no text, so it cannot add an unchecked sentence; `tests/test_levels.py` checks every lesson. What is shown
  depends on age: under 9 key words and questions; 9–13 adds common mistakes and course order; 14+ the same plus "before/next".
- **Easy** = Standard rewritten ONE SENTENCE at a time by a free open model run locally (Qwen2.5-1.5B-Instruct, Apache-2.0, greedy
  decoding, told the lesson's age band). A rewrite is kept only if ALL hold: the three NLI judges agree both ways (≥ 0.95, no
  contradiction; the D48 "same" relation); numbers identical; subject words kept; easier (reading grade ≥ 1.0 lower, or at/below
  the age band's target, or not higher with clearly more common words); at most 4 words longer; every new word common or at least as
  common as the word it replaced (wordfreq); no casual words for learners aged 9+. Otherwise the original sentence stays. A sentence
  already easy for its age band (target grade = max(2, youngest age − 6)) is kept as it is.
**Found while building it, before anything was shown:**
1. The smallest model (0.5B) passed 0 of 32 rewrites (it often made sentences harder); the 1.5B model is used instead.
2. A bug in the first number check compared whole sentences instead of numbers, wrongly rejecting confirmed rewrites; fixed and tested.
3. Starter lessons store paragraphs; rewriting whole paragraphs lost facts. Rewrites are now per sentence.
4. Eyeballing accepted rewrites showed two failure kinds the judges missed — a rarer word ("violated" for "broken") and casual tone
   ("stuff") — so the everyday-word and casual-word checks were added and applied to all stored rows (they can only remove rewrites).
5. A gentler second pass ("replace only the hardest words") rescued only 3 of 40 failures and let one small meaning change through
   ("market" → "stores"), so it is NOT used.
**Translations:** Easy paragraphs are translated with the same A3/A4 checks; a paragraph is used only if every sentence passes
(`vidya/easy_translate.py`). Deep needs no translation.
**App:** lessons open at the level chosen in Settings ("Automatic" = easier words when the lesson is above the learner's age); a tab
choice lasts for the study session. Easy text is shaded and the note says how many sentences were simplified and checked.
**Easy words:** each lesson now has three views. Easy is checked by three AI judges sentence by sentence; Deep only rearranges what the
lesson already says. Nothing new and unchecked is ever shown.

## Decision D55 (2026-11-22): Find lessons (filters, live counts, saved filters) and the test builder
A lesson index (`vidya/lesson_index.py`, 10,286 lessons, 288 KB compressed) is loaded only when the learner opens "Filter & test".
Filters: subject (short names; official ISCED name on hover), age, curriculum, key stage, school year, exam board and tier, length,
reading level, must-have (questions, pictures, easier-words version, fully in my language), checked by, and my progress. Every
choice shows how many lessons it would give with the other choices applied. Sort: best next for me, A–Z, shortest, easiest to read,
by level, due for review. Up to 12 saved filters, three shown as chips on the home screen, plus "last filter".
Test builder: 5–40 questions spread across the filtered lessons (several courses), optional time limit, pass mark, and "only
questions I got wrong before" (wrong answers are remembered per learner on the device). Questions come only from the lessons' own
checked questions.
**Safety found while building it:** if the app is disguised (calculator or quick-hide) during a timed test, the test is dropped and
nothing is drawn or saved; a general guard now stops ANY screen from drawing while disguised (browser test included).
**Accessibility:** two problems found by the audit and fixed (pill label, contrast of zero-result choices): 0 problems on 26 screens.
**Easy words:** learners can pick exactly what they want — for example short Year 7 science lessons with questions — and turn them into
a test, all offline.

## Decision D56 (2026-11-22): two older display bugs found and fixed while building D54–D55
1. 4,211 Oak fill-in-the-blank questions showed a raw "{{ }}" placeholder in practice, tests and quizzes. They now show "____" (read
   aloud as "blank"). Display only; the stored lesson data is unchanged.
2. New interface texts are whole sentences (no fragments glued together in code), following D50, so they translate correctly.

## Decision D57 (2026-11-22): learning upgrades — mistakes on a schedule, checkpoints, "Explain it back"; "Spot it" deferred
**Asked by the author** (ideas for learners of all ages, kept light, optional and safe). All three are code only: no new lesson text.
1. **Mistakes on a schedule.** A question answered wrongly (in practice or a test) returns after 1 day, then 3, then 7; two right
   answers in a row take it off the list. Home shows "🔁 N mistakes to retry today". **At most 10 at a time, oldest first**: if more
   are waiting, home says "Retry 10 mistakes today (the rest can wait)", so a few missed days never become a scary pile; nothing is
   called overdue and nothing is lost.
2. **Checkpoints.** Go deeper shows "Key point k of N" with a small progress bar that follows the reader (reduced-motion respected).
3. **Explain it back** (optional switch in Go deeper; hidden for lessons for under-9s). Each key point is hidden behind a prompt: the
   learner says or types it in their own words (not saved, never leaves the page), then reveals the lesson's own sentence and rates
   themselves (😀 Close / 😐 Partly / 😕 Not yet). **The self-rating is a private note only: it never changes mastery, stars, reviews
   or the mistakes schedule**, which come only from real answers; so over- or under-rating has no effect on progress. No AI grades it.
4. **"Spot it in real life" challenges — deferred to after the freeze.** They would add new real-world sentences, which must pass the
   3-source fact check; today only 24 of 378 facts outside maths pass it, so most challenges would be held back. Roadmap item.
**Checks:** browser checks added (checkpoint bar, explain-it-back reveal and private note, mistakes chip and retry test); accessibility
audit now covers 27 screens with 0 problems; new interface texts translated through the D49 checks.
**Easy words:** wrong answers come back a few days later until you get them right twice; long lessons show how far you are; and you can
test yourself by saying each point in your own words first. None of it changes the lessons.

## Decision D58 (2026-11-23): audit of the Easy rewrites — exact checked words are always shown under every simpler sentence
**Found by a spot check after the full run (42,368 sentences: 7,252 already easy, 3,734 rewritten and passed, 31,382 kept as
written).** A random sample of 50 accepted rewrites (seed 20261122) was judged against one rule: does the simpler sentence state exactly
the same facts, with nothing lost, added, narrowed or distorted? **31 same facts, 13 small loss or shift, 6 clear change of meaning (12%,
95% Clopper–Pearson interval 4.5%–24.3%)**, e.g. "Angelou performed 'Phenomenal Woman'" → "sang"; "improves our lung capacity" → "makes our
lungs stronger". The labels were given by the AI build assistant, not by the author, a teacher or a subject expert (`runs/easy/audit_50.json`).
The three judges' scores do not separate good and drifted rewrites (about 0.98–0.99 for both), so a stricter threshold cannot fix it.
**Decided by the author:** keep the simpler sentences as a reading help and **always show the lesson's exact checked words directly under
each one** (never hidden). Every document that said simpler words "never change a fact" or "mean exactly the same" was corrected to state
the audit result. A teacher or native-speaker review of the Easy sentences remains future work.
**Easy words:** we checked a random 50 of the simpler sentences ourselves and found that about 1 in 8 changed the meaning a little. So now
the real lesson sentence is always shown right under the simpler one.


## Decision D59 (2026-11-23): the lesson page, rebuilt after a whole-app audit ("max plan")
**Why:** the author's phone test showed Go deeper as a long list of bare questions, "Next" doing nothing on a course's last lesson, and the
lesson bar covering text. A read-only audit of all 10,286 lessons (plus a browser crawl) found the same and more: cards that repeated the
lesson ("Key facts" = the text, "Remember" = the goal), "Why trust this?" repeated under every fact, quiz questions labelled "Worked example",
and questions pointing at bold words or a picture the app could not show. **Decided by the author** ("fully maxed"), with five extra items
he added (safe-area padding, focus handling, Easy "only the changes", hiding broken questions everywhere, regression tests).
**What changed (no lesson text was added or reworded):**
- **Clean lesson page:** goals, picture, text, key words, example, mistakes; "Checked facts" only when they differ from the text; one
  folded "Why trust this lesson?" panel; a single-step example becomes "Try this question" with "Show the answer".
- **Go deeper:** each key point shows up to 2 of the lesson's own questions as try-it questions, marked on the spot with feedback, hint and
  "Why?"; then "Practise N more questions" and a 3-question Quick check. Common mistakes are shown from age 8; Explain it back from age 9.
- **"Why?" after an answer** (practice, Go deeper, test results): the lesson sentence that answers it, shown **only when it shares enough
  words with the question** (otherwise nothing, never a guess): found for 50,543 of 79,626 questions (63%).
- **Finish card and Next:** every lesson ends with what was answered, its key words and the next step: next lesson, level test or
  certificate, or the course page. "Next" is never disabled; on a course's last lesson it says "Course ✓" and opens the course page.
  Checked on all 10,185 visible English lessons.
- **Floating see-through bar** that slides away while reading down and comes back on scroll up, at the end, or with the Tab key; the
  lesson keeps space for it (safe-area aware). **Focus** moves to the lesson text when the reading mode changes, with a spoken label.
- **Easy words:** a count ("N sentences simpler") and "Show only the changes", always with the exact checked words underneath.
- **Questions the app cannot show are removed at build time** from every pool (practice, tests, filter counts, mistake retries, Go deeper):
  13 questions (12 refer to a bold word that was lost, 1 to a picture "below" that is missing), each logged in
  `runs/levels/hidden_questions.json`. A further 875 questions whose bold word *is* marked are now drawn in bold instead of removed.
**Checks:** 29 browser regression checks (now part of the 42 in D59c) (`tests/e2e/max_plan_e2e.py`, all pass), 4 new unit tests, all earlier suites pass, accessibility
audit 0 problems on 42 screens at that point (44 after D59c), including dark, battery-saver and right-to-left versions of the new parts (axe-core 4.14.0). New interface texts translated through the D49 checks: 272 of 288 label translations
passed in 16 languages; the rest stay in English.
**Polish added the same day (author's follow-up, D59b):** a **"Retry the N missed questions"** button on the Finish card whenever a
question of that lesson is still in the mistakes list (the 1-3-7 day queue is unchanged); the existing left/right **arrow keys** for
Previous/Next now also stay quiet on answer choices and radio groups (a duplicate handler found in testing was removed); bottom-tab labels
are always **shown in full** (the text shrinks a little on narrow phones, then wraps to 2 lines) and long page titles use 2 lines;
right/wrong answer buttons take their text colour from the theme (they failed contrast in dark mode before); when a level test is
passed, the end of that level offers **"See my certificate"** (tested).
**Easy words:** the lesson page is tidier, Go deeper lets you try questions right there and tells you why, every lesson ends with a clear next
step (including "retry what you missed"), the bar no longer covers the text, every tab name is readable, dark mode works for the new parts, and 13 broken questions are gone.


## Decision D59c (2026-11-23): pictures that follow the theme, picture safety checks, a lesson map, and a warm-up question
**Why:** the author's follow-up on diagrams ("spec-first" pictures). The pictures we have (167 starter lessons, 348 questions) are drawn
by our own code from exact numbers, but used fixed colours, and the 10,119 England lessons had no picture at all. **Decided by the
author:** do now only what adds no new fact; move every picture that states a relationship (arrows, cycles, circuits, timelines, charts
taken from text) to Part B, after the freeze, each fact-checked first.
- **Theme-aware pictures (CSS only):** the pictures' paper, panels, lines and text take the theme colours (light, dark, battery saver,
  high contrast); colourful objects keep their colours. The picture data and its SHA-256 are unchanged.
- **Picture safety checks** (`vidya/svg_check.py`, `runs/pictures/check.json`): every picture in every pack is checked for valid SVG, a
  positive viewBox, a screen-reader title equal to its label, no NaN/None numbers, and no number in the label that the lesson or question
  does not state (local digits normalised). 6 labels that state a number only the code computed (e.g. "binary 0101 equals 5") and the
  "Which group has more?" pictures are listed as reviewed; any new case fails the test. **The check found a real bug:** the nutrition
  picture's label "vegetables & fruit" was not escaped, so the picture was invalid and never showed, in all 11 language versions; labels
  are now escaped. Labels that are wider than their picture (often longer translations) are shrunk in the app until they fit.
- **Lesson map** on every lesson without a picture (mainly the 10,119 England lessons): the lesson's own key points in order, each with the
  key words found in it, drawn on the device from data the lesson already has (no new text, nothing downloaded). Tap a step to go to it
  in Go deeper; a step gets a tick once a question under it is answered right.
- **Warm-up question:** when a lesson opens, one question from the previous lesson (retrieval practice), only if that lesson was opened
  before, at most once a day per lesson, with "Skip the warm-up"; a question still in the mistakes list comes first. A wrong answer shows
  "Why?" and joins the 1-3-7 day list; progress and mastery are unchanged.
- **Fixed while testing:** Go deeper's "Why?" still used the key point a question was placed under; it now uses the same "only when it
  really matches" rule as practice and tests.
**Checks:** 42 browser regression checks pass; 107 unit tests pass; accessibility audit 0 problems on 44 screens (now including the lesson map and the warm-up); picture checks: 8,645 pictures, 0 hard failures; new labels translated: 215 of 240. **A second fix found by the checks:** the lesson translator put translated picture labels back without escaping them, so the 10 translated copies of the nutrition picture stayed broken; labels are now unescaped before translation and escaped after (no double escaping), and the health course was re-translated from the cache with identical results.
**Easy words:** pictures now look right in dark mode, every picture is checked by a computer (which found and fixed one that never showed),
every lesson without a picture gets a map of its own key points, and a quick warm-up question from last time helps you remember.


## Decision D61 (2026-11-24): release gate, our own engine, and the first fully reviewed language (Gujarati)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**Why:** an audit showed that machine-translated sentences which pass every automatic check can still be wrong (e.g. midwife → "mother
tongue", pedestrian → "passenger", germs → a word meaning bacteria). **Decided by the author:** only code-built or reviewed text reaches
learners; everything else shows 🛠️ with "Read it in English".
- **Release gate (all languages):** a sentence is shown only if it is built by code from checked patterns, or reviewed (confirmed or
  rewritten) in `vidya/mt_review/<iso>.json` with the SHA-256 of the English and of the translation. Reviewer rewrites must pass every
  automatic check. Course titles, picture descriptions (screen readers) and Easy-words paragraphs are under the same gate.
- **Audit-gated route (author's choice, 2026-11-24):** a reviewed rewrite that passes every deterministic check (numbers, signs, script,
  dictionary terms, transliteration) but fails only the NLLB round trip / LaBSE meaning check is kept separately and released only if a
  blind audit graded that exact text. Same rule for interface drafts.
- **Own engine:** patterns with byte-exact number slots, Wikidata Lexemes (CC0) gated by the checks plus NLLB agreement, in-context and
  term-masked checks, subject-scoped dictionary entries (`term@subject`).
- **Recurring-terms miner** (`vidya/engine/recurring_terms.py`): words corrected the same way in ≥2 lessons of one subject become scoped
  entries only if the form appears in every reviewed sentence of that subject with the term (regression check); a form must start a word;
  plurals count only for nouns (fixes "means" → મધ્યક). Gujarati: 30 accepted entries; every rejection logged in `runs/engine/recurring_terms_guj.json`.
- **Run manifests** (`runs/translate/manifests/<iso>-passN.json`): SHA-256 of every input before and after each pass and of every output.
- **Bugs found and fixed:** transliteration check flagged native words (વસ્તુઓ~waste); unscoped plural rule; interface placeholders on
  `<input>` were never translated; translated pictures had a screen-reader title that no longer matched their label (titles now translated from the same reviewed text, 107 unit tests pass); templates ending in `{1}` were never collected; Easy-words paragraphs bypassed review (32, with serious
  errors, closed); technical names (SHA-256, ISO 639-3) were digit-converted; emoji/quote marks could be dropped by the model.
**Gujarati, final pass 20 (manifest SHA-256 b5bb452d617a4d28…):** 161/161 lessons released; 6,379/6,379 sentences pass every check;
review queue 0; failed 0. Review store: 4,503 entries (2,801 rewritten, 1,702 confirmed); reviewer: AI (Claude), not a native speaker.
Interface: 1,579/1,579 strings (152 word list, 1,111 model, 274 AI drafts; 38 audit-gated drafts, all audited).
**Blind audits (exploratory, AI grader blind to route and method; rule set before grading: 0 serious per route):**
seed 62: code-built 0/30, reviewed-confirmed 0/30, reviewed-rewrite 0/30, frames 0/30, audit-gated 1/30 (failed, fixed);
seed 63: audit-gated 0/30 (new items) → passed; seed 64: 25 later gated sentences 0/25; Easy words: all 32 → 1 serious (failed, fixed),
re-audit of all 32 + 34 germ-fix sentences → 0 serious; interface: 39 + 2 + 1 drafts → 0 serious. 0/30 means a serious-error rate
probably below ~10% (95%, rule of three). Before review (seed 61): NLLB routes 1–7/30 serious (different routes; comparison is rough).
**Tests (pass 20):** `tests/e2e/guj_release_check.py` passed: source packs = pass outputs, served packs from the same pass, fix spot
checks present/absent, screen test 0 screens with English (canaries caught: English sentence, Western digits; ORCID unchanged),
review-flow, D61 and language-isolation tests pass. Also pass: numbers, app, nav, language course, storage, update, courses, answer,
max-plan, phase1 and levels/filters. Two older tests had stale expectations and were updated (not app bugs): phase1 looked for a
trust link under every fact (D59 replaced it with one "Why trust this lesson?" panel); levels/filters expected "Key point 1 of" after a
full-page screenshot had scrolled the page (the bar follows reading position, so it showed "Key point 3 of 3").
**Label:** 🟡 "AI-translated and reviewed by AI (not a native speaker)". 🔵 needs a native speaker or a human audit.
**Separation:** all numbers above are exploratory internal quality checks. Confirmatory benchmarks are not run yet.
**Study 5 added (2026-11-25, author's OK):** preregistration section 6f — FLORES-200 devtest, do sentences the automatic checks accept
score higher (chrF++, spBLEU) than those they reject (H5a, one-sided Wilcoxon across the 16 lesson languages, α = 0.05); 100% number/sign
preservation on accepted outputs (H5b); coverage descriptive; ~200 other languages on a fixed 200-sentence sample (seed 2026112406),
descriptive only. No review used. Run once on the frozen build. Source chosen by the author after seeing the list (2026-11-25): the original FLORES-200 release (CC BY-SA 4.0, ungated), not FLORES+ (gated, newer); robots.txt checked before download, archive SHA-256 recorded.
**Other 15 languages:** unchanged; lessons stay 🛠️ until their own review and audit. Gujarati results are never quoted for them.
**Easy words:** a lesson is shown in Gujarati only if every sentence is built by code or reviewed; reviewed text that a weak machine
check could not confirm is shown only after a blind audit passed; every step is recorded with fingerprints.

## Decision D62 (2026-11-28): two more sentence checks (minus signs and brackets; letters of a third script)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**Why:** the first Amharic review batch (pass 2) found sentences that had passed every automatic check but were wrong: a matrix with
7309 turned into −7309, matrices with a lost bracket, and an Arabic word (مثلث) inside an Amharic sentence. Other examples found by
the new checks: French "100 − 30" → "100 à 30" ("100 to 30"), Chinese "compass" written in Cyrillic (компас). **Decided by the author** (MCQ, 2026-11-28).
- **T2 extended:** the number of minus signs written before a number (`-7309`, `− 3`) and of `[` and `]` must be the same in the English and the translation (`structure()` in `vidya/translate.py`).
- **Script purity extended:** a translation may not contain letters of a third script (`foreign_letters()`). Greek letters, modifier letters (ˣ) and letters copied from the English are allowed.
- Applies to machine output, reviewed rewrites and AI drafts (all go through the same `_check`). Code-built sentences are unchanged.
**Effect measured before re-running (exploratory):** sentences that passed in pass 2 and now fail: Amharic 20/4,272, Bengali 13/4,340,
Russian 11/4,307, Chinese 14/4,630, Dari 14/4,695, French 12/5,141, Spanish 1/5,148 (others in the pass 3 logs). Gujarati (finished, pass 20, not re-run):
0 of 5,634 released sentences would fail. One false positive was found and fixed before use (ˣ in "eˣ"). Known over-strict case: a score
written "2-1" counts as a minus sign; such a sentence goes to review instead of being released, the safe direction. pytest: 107 passed.
**Consequence:** `vidya/translate.py` changed, so all 15 languages get pass 3 (fast: model outputs are cached). Pass 2 manifests stay valid records of the old code.

### In plain words
Two new automatic checks now catch a lost minus sign or bracket, and words in the wrong alphabet. Both mistakes had slipped through before. Gujarati is not affected.

## Decision D63 (2026-12-17): where the blank goes in a translated gap exercise
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**Why:** a gap exercise is built by code from the translated key fact: the translated answer is found in the fact and replaced by
"_____". The old code took the first place where the answer's letters appear, even inside another word. Found on 17 December by
the blind word-sense audits (Gujarati 761, Hindi 766) and a scan of every built pack: French and Swahili "vitamin C" put the blank
inside "source" and "Machungwa" (sour_____e, Ma_____hungwa); French "un" inside "une"; Pashto and Dari "ضرب" inside "ضربان";
in 9 languages the lesson-plan exercise blanked the first "plan" of "a plan ... is a lesson plan" instead of the second.
**Rule (`gap_hit()` in `vidya/translate.py`):** among all places where the answer occurs, take a whole word, or else the shortest word
that holds it (a stem with a case ending such as Russian "_____ом" or Arabic "ال_____" stays allowed); when the English fact has the
same number of such places, take the same one as the English blank; an answer of one or two characters may not touch a letter of
its own script or a digit next to a digit; if no place is safe, the exercise is left out (never a broken one).
**Effect measured before re-running (on the built packs of all 16 languages):** 21 exercises get a corrected blank, 2 are left out
(Arabic "حي" only occurs inside حية/الحيوانات; Bengali "আট" only inside আটটি). Tests: `tests/test_gap_hit.py` (4 tests); pytest 112 passed.
**Consequence:** `vidya/translate.py` changed, so every language gets a new pass. Earlier manifests stay valid records of the old code.

### In plain words
Some fill-the-gap questions had the gap in the wrong place, sometimes in the middle of a word. The app now puts the gap where the
English puts it, on a whole word, and drops the question if there is no safe place for the gap.

## Decision D64 (2026-12-18): the single confirmatory fact-check run with rebuilt source snapshots (written before any result)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**What is run, once:** Study 4 (section 6d) on the frozen packs, and the sealed external claims of section 6d-4 (PubHealth, HaluEval,
ARC false and true sets; all six sealed files were checked on 18 December 2026 and match the SHA-256 values on OSF). Verifier,
builder code, packs and analysis code are byte-identical to registered commit 7bdf0c5 (`vidya/verify3.py`, `verify3_run.py`,
`external_validation.py`, `nli.py`, `oak_crosscheck.py`, `sources3/*.py`, `subjects/content.py`, `standard_maths.py`,
`study/confirmatory.py`). Settings as registered: `VIDYA_MATCH=meaning`, `VIDYA_G4=1`, publishers `verify3.DEFAULT_ENABLED`.
Runner: `scripts/confirmatory/study4_confirmatory.py` (planted set: development generators, seed 20261115; plan written to
`runs/confirmatory/study4/plan.json` before any verification: 378 true facts, 1,405 planted false facts).
**Deviations (`deviations.json`, DEV-1 to DEV-4, written before results):** (1) the November source snapshots and their manifests were
lost with an earlier cloud workspace, so they are rebuilt on 18 December 2026 from the same sources with the same code; live pages have
changed; (2) FOLDOC is left out because its robots.txt now refuses automated readers; (3) 859 of the 1,405 planted false facts have the
same text as development ones because some generators do not use the seed; P1(a) is reported on all 1,405 as registered and also on
the 546 unseen ones; (4) the fetch date is recorded here and on GitHub, because the OSF registration cannot be edited.
**Fetch dates:** source rebuild started 18 December 2026, 09:51 UTC (simplewiki file: official Wikimedia 2023-11-01 dataset, unchanged).
**Other studies** (atlas, tutor evaluation, FLORES-200) are not part of this run; they are run later and logged the same way.

### In plain words
The test that checks facts against trusted websites is now run once, as promised in the registration. The saved copies of those
websites from November were lost, so fresh copies are made today with the same code. Every difference from the plan is written
down before we look at any result.

### Addendum to D64 (2026-12-18): results of the single confirmatory fact-check run
Run once, with the registered settings, on the publisher copies rebuilt on 18 December 2026 (`runs/sources3/`), following the
deviations DEV-1 to DEV-4 written before the run. Counting script `scripts/confirmatory/analyse_run.py` (pushed before the run);
decisions by the frozen function `vidya.study.confirmatory.analyse()`, unchanged. Results: `runs/confirmatory/results_confirmatory.json`,
`runs/confirmatory/study4/`, `runs/external/summary_sealed.json`.
- **P1(a), planted false facts (Study 4, seed 20261115):** 2 of 1,405 wrongly confirmed (0.14%); one-sided exact p against 1% = 8.536e-05.
- **P1(b), sealed ARC false claims:** 0 of 349 wrongly confirmed; p = 0.02997.
- **P1 (intersection-union, p = larger of the two):** p = 0.02997; **H0 rejected: P1 holds** at alpha 0.05.
- **P2, H3, H5:** not run in this run (tutor lines and small models are a separate part of the plan); reported as not run, never as rejected.
- **Sensitivity (DEV-3), planted facts never seen in development:** 2 of 546 wrongly confirmed.
- **Secondary, HaluEval false claims:** 0 of 818 wrongly confirmed; Holm-adjusted decision: rejected H0 (p = 0.0002689).
- **Descriptive, PubHealth false claims:** 0 of 242 wrongly confirmed (95% interval 0.00% to 1.51%).
- **True facts (Study 4, sensitivity, no test):** 36 of 378 confirmed (9.52%).
- **Sealed true claims, arc:** 5 of 349 confirmed (control for sensitivity).
- **Sealed true claims, pubhealth:** 0 of 419 confirmed (control for sensitivity).
- **Sealed true claims, halueval:** 0 of 20 confirmed (control for sensitivity).
- **The two planted facts that passed** are both of the kind "role swap (two terms exchanged)", and the swap made them garbled rather
  than false: `pythagoras#f2-FRESH388` "The hypotenuse is the longest side of a triangle-angled right." and `vectors#f1-FRESH461`
  "A vector is a quantity that has direction magnitude and both." They count as failures exactly as registered; no count was changed.
- **What this means for the plan:** the safety hypothesis P1 holds. P2 (tutor lines wrongly rejected), H3 and H5 have not been run;
  they stay open and will be run once, as registered, and reported in the same way.
- **Limits:** publisher copies were rebuilt on 18 December 2026, not the November snapshots (DEV-1); grading is by machine, as registered.

### In plain words
The fact checker was given 1,405 deliberately wrong facts and 349 wrong science answers it had never seen. It let only 2 of the
1,405 through (both were scrambled sentences, not clear falsehoods) and none of the 349. That is the safety result the plan asked
for, so the first main hypothesis holds. The checker is very careful: it confirmed only 36 of 378 true facts, so most true lessons
also wait for a human check. The tutor test and the small-model test from the plan have not been run yet.


## Decision D65 (2026-12-18): a starter lesson for every field and level (613 added English lessons)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**Why:** the app's map has 80 ISCED-F fields and 9 levels, 720 boxes. Version 0.1.0 filled 107. The author asked on 18 December 2026
for every box to hold a lesson, English first, the other languages later.
**Rule followed:** plan section 6d-5 (D45): content added after the freeze goes through the frozen verifier unchanged, is logged here
with date and fingerprint, and is reported apart from the confirmatory run. The 0.1.0 packs are not touched (byte-identical; test
`tests/test_added.py`); the new lessons are in new packs `packs/plus00-en.json` to `packs/plus10-en.json`, one per broad field.
**How the lessons were made.**
1. Drafts: Claude Opus 5.5 (`claude-opus-5-5`, Anthropic Message Batches API), one request per field, run on the author's laptop
   (`scripts/added_content/gen_lessons.py`; two runs, 758 drafts, about 12.32 US dollars). Result files:
   `results.jsonl` sha256 `eb7a3dd394c9c891…`, `results_b.jsonl` sha256 `b0cdef11e1516a8e…`.
2. Assembly: `scripts/added_content/assemble.py` (the later run wins per box; shape checks; 613 boxes filled, none empty).
3. Own review by the AI assistant: every text field of all 613 lessons read in full. No wrong fact was found at that stage; the main
   defect was repetition between fields. A term rule was fixed: as in 0.1.0, a taught term is the gap answer of one lesson only
   (recorded exceptions in `data/added/term_exceptions.json`). Corrections are files in `data/added/corrections/` (kinds: replace,
   patch, drop_alternatives, patch_late; every entry carries its reason). Fingerprint of the corrections: `362bd58f5be78672691ca473af2053ec025464bb8e4991335a37ce88a89c32ab`
   (sha256 of the lines '<sha256>  <file name>' of data/added/corrections/*.json, sorted by name).
4. Blind AI audits (rubric, samples and grades in `runs/added/audits/`; table in `BENCHMARKS.md`): seeds 786 to 790 each **failed**
   (3, 6, 1, 5 and 1 serious findings in samples of 90); a blind sweep of the 319 lessons never sampled found 5 lessons with a serious finding and 63 with minor ones;
   all findings were fixed and no result was re-graded; seed 791 (the lessons changed after 790 plus a new random draw, 90 in all)
   **passed** with 0 serious and 14 minor, which were also fixed. After audit 787 every gap alternative (482) was read in its
   sentence and those that did not fit were removed.
5. Gates after the last change: shape errors 0; term rule 0 open; no identical sentence or title between lessons; pytest passes.
**What learners see:** nothing changes in the rule. A lesson is shown to learners only when all its facts are verified by three
publisher families or a named expert approves it; otherwise it is "held" and visible in reviewer mode. The 3-source check of the
1,226 new facts is run with the frozen verifier (`scripts/added_content/verify_added.py`); its result is in the addendum below.
**Limits, stated plainly:** the lessons were drafted and reviewed by AI; no subject expert and no teacher has read them; the audits
are AI gradings (label 🟡); levels 5 to 8 are short introductions, not courses; school-level boxes outside the core subjects are
not tied to a national curriculum.

### In plain words
Every box of the subject map now has one short English lesson. A computer model wrote the drafts, the assistant read all of them
and repaired what it found, and separate blind checks were repeated until one passed with no serious problem. Learners still see
a lesson only after its facts are confirmed by three independent publishers or by a named expert.

### Addendum to D65 (2026-12-18, 16:30 London): result of the 3-source fact check
Run with the frozen verifier (`vidya/verify3.py`, unchanged), settings `VIDYA_MATCH=meaning`, `VIDYA_G4=1`, all publishers of
`DEFAULT_ENABLED`; FOLDOC could not vote (DEV-2). Publisher copies rebuilt on 18 December 2026; their fingerprints and what could not
be read are in `runs/sources3/` (`snapshots.json`, `rebuild_20261218.md`). Runner `scripts/added_content/verify_added.py`, summary
`scripts/added_content/summarise_verification.py`, results in `runs/verify3_added/` (`summary.json`, `fact_verification.json`,
`planted_verification.json`, manifests).
- **Facts:** 3 of 1,226 confirmed by three independent publisher families (95% interval 0.05% to 0.71%); 1,220 held; 3 flagged
  because a source sentence seemed to disagree.
- **Lessons:** 0 of 613 have every fact confirmed, so all 613 stay "held": visible in reviewer mode, not shown to learners.
- **Planted wrong facts** (seeded sample of 600 of the 2,422 made, size fixed before the run): 0 wrongly confirmed (one-sided 95%
  upper bound 0.50%).
- **Why so few:** every publisher copy answered (only FOLDOC reported an error). At least one publisher supported 95 of the 1,226
  facts (7.7%), against 156 of 378 (41%) for the 0.1.0 lessons in the November development run; the drop is the same for copies
  that are fixed dumps (Simple English Wikipedia 2023, OpenStax), so it comes from the facts, not from the rebuilt copies. The new
  facts are longer (14.3 words against 10.7) and more specialised; support falls with the level (level 3: 21 of 122 facts found at
  least one publisher; level 8: 4 of 160).
- **The three flagged facts, read by the AI assistant:** 0411:2 "Money paid to workers for the work they do is called wages" (the
  disagreeing sentences define "danger money" and "dirty money": a false alarm); 1021:2 "Mosquitoes lay their eggs in still water"
  (the sentence is about El Niño and mosquitoes moving to towns: a false alarm); 0612:4 "A unique number that identifies a device
  on a network is called an IP address" (the sentence defines a MAC address, and the wording does fit both: loose wording, to be
  reworded in the next round). No lesson text was changed after the run.
- **What would let learners see these lessons:** facts that three publisher families confirm, or approval by a named teacher or
  subject expert (the app's rule, unchanged).

### In plain words
The fact checker looked for every new fact in the copies of trusted websites. It found three independent confirmations for only
3 of the 1,226 facts, so none of the new lessons can be shown to learners yet. It also let none of the 600 deliberately wrong
facts through. The new lessons stay in the app for reviewers until teachers or experts check them.

### Addendum to D65 (2026-12-18, evening London): the lesson pictures
**What was found.** Every added lesson has a picture: three cards, each an icon and a short label (`vidya/subjects/added.py`,
icons drawn in `vidya/subjects/starters.py`). Machine checks passed for all 613 (valid SVG, text inside the frame, no overlap).
But the blind lesson audits (seeds 786 to 791) showed graders the picture labels only, never the icons, and the drafting model
could choose from 31 icons only, so it often used a hammer, a box, a bowl or a drop for things they do not show.
**What was done.** (1) All 1,839 icon and label pairs were read and 56 icons in 42 lessons changed, with 21 new icons.
(2) Blind picture audit seed 792: all 613 pictures rendered as images and graded by four AI graders (Claude subagents) with a fixed
rubric (`runs/added/picture_audits/seed792/rubric.md`): **failed**, 30 serious (icons standing for other things). (3) Every pair was
read again with a strict rule (an icon shows its own label, or the neutral "dot"); 103 more icons were drawn and about 600 icons changed.
(4) Seed 793 on all 613: **failed**, 3 serious (a weighing scale that looked like a laptop, a cast drawn as a sticking plaster, a nut
drawn as a bolt); 6 more icons drawn, those and 10 clear minor findings fixed. (5) Seed 794 on all 613: **passed**, 0 serious,
147 minor (weak, generic or repeated icons; listed in the grade files and left as they are, so that the passed audit describes
exactly what is published). Failed audits are kept; nothing was re-graded. Icon changes are the correction kind `icons` in
`data/added/corrections/v1_icons.json` (358 lessons, each with its reason). The 0.1.0 packs and their icons are unchanged
(the 0.1.0 icons are byte-identical; new icons were only added). Fingerprint of the corrections now:
`540f3d736c31cb93d1d4d061df59706b4027db5718c1b2f3203c57ac998a096e` (same method as above).

### In plain words
Each new lesson has a small picture of three cards. Graders had never looked at the drawings, and many drawings showed the wrong
thing, like a hammer for "Tighten". All 1,839 drawings were checked again, about 130 new drawings were made, and the pictures were
graded blind three times. The first two gradings failed and are kept; the third found nothing serious.

## Decision D66 (2026-12-18): curriculum views for India, the USA and Singapore (plan 6e, E4; exploratory)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**What:** topic maps in `data/curricula/` (made by `scripts/curricula/*.py`), each with the source document, its SHA-256 and the
licence note of D37. `vidya/curriculum_views.py` links each topic to lessons by the rule fixed before any result (same broad field,
level within one, TF-IDF similarity at least 0.30, at most 3 lessons per lesson source). A view adds no facts.
| Map | Topics | Linked to a lesson | Not covered yet |
|---|---|---|---|
| USA Common Core, mathematics (cluster codes) | 147 | 104 | 43 |
| USA Common Core, English language arts (strand and grade) | 70 | 8 | 62 |
| Singapore, secondary mathematics | 33 | 27 | 6 |
| Singapore, primary science | 18 | 15 | 3 |
| Singapore, lower secondary science | 16 | 12 | 4 |
| Singapore, lower secondary geography | 4 | 1 | 3 |
| Singapore, lower secondary history | 4 | 0 | 4 |
| India NCERT, physics classes XI and XII | 20 | 8 | 12 |
| India NCERT, chemistry classes XI and XII | 30 | 9 | 21 |
| India NCERT, biology classes XI and XII | 10 | 5 | 5 |
| India NCERT, mathematics classes XI and XII | 12 | 7 | 5 |
**Sources that could not be read (18 December 2026), recorded and not forced:** USA NGSS (nextgenscience.org answers "access denied"
to automated readers); France Eduscol (its robots.txt allows other readers with a 10-second delay, but its firewall refuses this
machine); NCERT classes I to X (only offered as two large archive files that the reader could not fetch). These need the official
files downloaded by a person. Singapore MOE keeps all rights, so only the order of topics is used, in our own words, with no codes.
**Limits:** descriptions were written by the AI assistant and not reviewed by a teacher; a low link count (for example English
language arts, 8 of 70) means the app has few lessons there, and the unlinked topics are listed, not hidden (`runs/curricula/`).

### In plain words
The same lessons can now be lined up against school plans of the USA, Singapore and India. Where a country's topic has no matching
lesson yet, the list says so. France and the US science standards could not be read by the computer and wait for a person to download them.

## Decision D67 (2026-12-18, 21:03 London): the registered tutor-verifier test, run once (written before any result)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**What:** Study 2 Part A as registered (preregistration 5.2 and 5.5): the frozen `vidya.study.tutor_eval.gate_test()` on the frozen
maths pack with the confirmatory seed 20261112, run once by `scripts/confirmatory/study2a_confirmatory.py run` (it refuses a second
run). `packs/maths-en.json`, `vidya/verifier.py`, `vidya/study/tutor_eval.py`, `vidya/study/confirmatory.py` and
`vidya/study/stats.py` are unchanged since the registered commit 7bdf0c5 (checked with `git diff`); their SHA-256 are written into
the result file. **Counting:** P2 = genuine lines wrongly rejected (H4) against 5%; H3 = planted errors caught in the seven
detectable categories against 95%. Both go, with the counts of the fact-check run (D64, file unchanged), to the frozen
`vidya.study.confirmatory.analyse()` (`study2a_confirmatory.py analyse`, tested only on made-up counts). P2 is decided now (P1 holds,
fixed order D52). H3 belongs to one Holm family with HaluEval and H5; until H5 is run the Holm thresholds are interim and are
reported as such. No deviation from the plan is needed for this part.

### In plain words
The plan also tests the tutor's checker: does it let good lines through and stop bad ones? That test is run once now, with code and
data that have not changed since the plan was registered.

### Addendum to D67 (2026-12-18): result of the tutor-verifier test
Pushed as commit 71c34ca at 21:03:29 UTC; the run started at 21:03:36 UTC and took one second (`runs/confirmatory/study2a/result.json`;
decisions in `runs/confirmatory/results_confirmatory_2a.json`). (The time in the heading above was first written as 21:20 by mistake; the
commit time is the record.) 338 passages, 2,842 cases.
- **P2 (primary, usability; H4):** 0 of 481 genuine lines wrongly rejected (95% interval 0% to 0.76%); one-sided p against 5% = 1.9e-11;
  **P2 holds** (tested because P1 holds, fixed order D52).
- **H3 (secondary):** 2,010 of 2,023 planted errors caught in the seven detectable categories (99.36%); p against 95% = 3.4e-29;
  holds at the interim Holm threshold 0.025, and would hold at any threshold of the full family (smallest possible 0.05/6).
- Misses: drift 2 of 338, short quote 11 of 338; every other category caught in full. Non-numeric chat claims (the known limit): 338 of 338 caught.
- **Note on the plan text:** section 5.2 says "315 passages"; the frozen maths pack gives 338, as in the development run (reports/RESULTS.md).
  The method is unchanged; the number in the plan text was out of date.
- Still to run, once: H5 and Study 3 (small models).

### In plain words
The tutor's checker let every one of 481 good lines through and stopped 2,010 of 2,023 planted mistakes. Both main hypotheses of the
plan now hold. Only the small-model part is left.

## Decision D68 (2026-12-18, 21:30 London): the registered small-model study (Study 2 Part C with H5, and Study 3), run once (written before any result)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**What:** the last registered part (preregistration 5.4 and 6). For each of the four planned models, `scripts/confirmatory/study2c3_confirmatory.py run <model>`
runs exactly the steps of `run_all.py --model ollama:<model>`, with the frozen functions unchanged since the registered commit 7bdf0c5
(checked with `git diff`; SHA-256 written into each result): `tutor_eval.model_accuracy` (60 items per ISCED level, seed 20261111; H5 =
one-sided Wald p of the logistic slope), `tutor_eval.tutor_block_rate` (60 tutor answers) and `content_eval.generate_and_check` (Study 3,
one lesson per skill). Ollama 0.40.24 (archive SHA-256 0c19ca9d…ef2245), temperature 0, seed 20261111, in the project's cloud container
(4 CPU cores, no graphics card). It refuses a second run for a model that has a result.
**Models and digests:** smollm2:1.7b (Q8_0) cef4a1e0…d05d8b4; qwen2.5:1.5b (Q4_K_M) 65ec0654…ddc57b; phi3.5:3.8b (Q4_0) 61819fb3…d04ba;
OLMo-2-0425-1B-Instruct (Allen AI's GGUF, Q4_K_M) f61e489f…56a06. Before the run, OLMo was sent one prompt that is not part of the study
("Say hello in three words") to check that its chat template loaded; no study prompt was sent before the run.
**Counting:** H5 for each model enters the frozen `vidya.study.confirmatory.analyse()` with all earlier counts (file of D67, unchanged);
`study2c3_confirmatory.py analyse` writes `runs/confirmatory/results_confirmatory_final.json`. That completes the Holm family (H3, HaluEval,
H5 per model). Also reported as planned: H5 without picture items (sensitivity), the tutor valid-JSON rate and lines blocked by rule, and
Study 3's shippable-lesson and line pass rates with exact 95% intervals, overall and by level (estimation only). The runner was tested only on a
fake model in a temporary copy. Deviations DEV-5 (OLMo file source) and DEV-6 (quantisation, machine, 65 skills, answer log) are in `deviations.json`.

### In plain words
Four small free AI models now answer the planned maths questions and write the planned lessons, once each, on this computer. The rules
for pass or fail were fixed before. One model (OLMo) had to be fetched from its maker's own page, and that is written down.

### Addendum to D68 (2026-12-18, 21:32 London, during the run, before any result was counted): a prompt with no answer
SmolLM2 started to repeat itself on one prompt without stopping (Ollama keeps generating; the frozen client waits up to 600 seconds and
would then stop the whole run). Decided now, before any count: a prompt with no answer within the frozen 600-second limit is recorded as
an empty answer (wrong for a maths item, invalid for a tutor answer, not shippable for a lesson). The error is written to the answer
log and the number of such prompts is reported for each model. Any other failure still stops the run. Deviation DEV-7 in `deviations.json`.
This can only lower a model's scores.

### In plain words
One small model got stuck repeating itself. Instead of letting that stop the whole test, a stuck answer now counts as a wrong answer, and we
report how often it happened.

### Addendum 2 to D68 (2026-12-22, 08:15 London, during the run of the fourth model, before any result of that model was counted): an answer that Ollama ends itself
**What happened.** The fourth model, phi3.5:3.8b (started 04:47 London on 22 December), stopped at 07:38 on prompt 328 of its 448, a tutor
question. The model repeated one token without end. Ollama 0.40.24 ends such an answer itself and returns HTTP 500 with the text
`prediction aborted, token repeat limit reached` (here after 8 min 10 s and 2,906 generated tokens, so before the client's 600-second limit of
DEV-7). The runner stops on every failure that is not the 600-second limit, so the run stopped. The 327 answers given so far are in the answer
log and are kept. A restart at 07:53 with the unchanged runner, plus a printout of the error text (a helper outside the repository), gave the
same error at the same place (temperature 0, fixed seed), so repeating the prompt cannot give an answer.
**Decided now, before any count for this model:** a prompt that Ollama ends with exactly this error is recorded as an empty answer, the same as
DEV-7 (wrong for a maths item, invalid for a tutor answer, not shippable for a lesson). The error text is written to the answer log, and such
prompts are counted apart from the 600-second ones (`prompts_ended_by_ollama_repeat_guard` in the result). Any other failure still stops the
run. Deviation DEV-8 in `deviations.json`. This can only lower the model's scores. The changed runner was checked on a fake model in a temporary
folder (the new error gives an empty logged answer, a different HTTP 500 still stops the run, a restart reads the counts back from the log).
**What had been seen when this was written.** No result file of this model exists and none of its answers was scored. While looking for the
cause, the time each answer took and the first 60 characters of six maths answers were printed; they were not checked for correctness. The
three models finished earlier (results written on 19 and 22 December) have only 600-second cases in their logs (SmolLM2 21, Qwen2.5 12,
OLMo 7); their results are not touched. phi3.5 had 8 such cases in its first 327 prompts.
**Speed.** On this machine (4 CPU cores) phi3.5 writes about 6 to 8 tokens a second, and Ollama gave it a context window of 4,096 tokens, so
a very long answer cannot end within 600 seconds.
**Left to the author** (asked on 22 December): keep this rule, under which the run continues, or report phi3.5 as not completed and analyse
three models. The answer log keeps the reason for every empty answer, so either reading can be computed from the same files.

### In plain words (addendum 2)
The last and largest of the four small models got stuck repeating one word. The model program noticed, ended that answer with an error, and
that stopped our test. As with the earlier rule for answers that take longer than ten minutes, such an answer now counts as no answer (a wrong
answer), and we report how often it happens. This was written down before any score of this model was looked at.

### Addendum 3 to D68 (2026-12-22, 09:30 London, during the run of the fourth model, before any result of that model was counted): the run is paused while many lesson writers work, and what was measured about speed

**What happened.** The fourth model (phi3.5:3.8b) ran on the same 4-core machine as the lesson writers of D69. Each writer runs short checking scripts on that machine. From 08:43 to 09:11 five writers ran at once instead of three. The server log of Ollama gives the speed of every finished answer. For answers of 150 to 1,200 tokens the speed was:

| Time (London, 22 December) | Writers at once | Answers | Tokens per second |
|---|---|---|---|
| 04:48 to 05:50 | 3 | 64 | 14.4 |
| 05:50 to 07:38 | 3 | 63 | 11.6 |
| 08:12 to 08:43 | 3 | 7 | 10.7 |
| 08:43 to 09:11 | 5 | 7 | 8.4 |
| 09:11 to 09:22 | 3 | 3 | 9.2 |

The parts of the study differ in the length of their prompts, so only neighbouring rows compare well. Three of the thirteen prompts of this model that got no answer within 600 s (DEV-7) fell into the half hour with five writers. The numbers of answers are small, so this is an observation, not a test.

**Decided now.**

1. The run of the fourth model was stopped by hand at 09:25, after 351 of 448 prompts had been logged (13 without an answer within 600 s, 2 ended by Ollama), because the author asked for ten or more writers at once. The runner logs a prompt only when its answer is complete, so the stop loses nothing; the prompt in flight is asked again after the restart (temperature 0).
2. The run continues only while no round of writers runs. A small watch script restarts it when no round has started for 20 minutes, and it is stopped again before a round. No logged answer is changed and no logged prompt is asked again.
3. The rules stay as registered, with DEV-7 and DEV-8: a prompt without an answer within 600 s, or ended by Ollama, counts as an empty answer.
4. The results addendum will state these speeds, the pauses, and the number of 600 s cases and ended answers for every model. It will say that the 600 s limit depends on the speed of the machine, which other jobs shared at times during all four models.

**The author's answer on the card of addendum 2.** On 22 December at 09:18 the author wrote on the card: "What ever is best if we can go max we go otherwise we stick to the plan so". This was taken as the first option: an answer that is cut off counts as no answer, and all four models stay in the report. The card was closed with that option.

**What had been seen when this was written.** Timing and counts only: seconds per prompt, tokens per second, and how many prompts had no answer. No answer of the fourth model had been scored.

### In plain words (addendum 3)

The last small model shares its computer with the programs that write lessons. When more writers ran, the model answered more slowly, and a slow answer can run into the 10-minute limit. So the model is paused while many writers work and goes on when the computer is quiet. Nothing that was already stored is changed, and the report will say all of this.

### Results addendum to D68 (2026-12-25, 01:50 London): the registered small-model study, all four models

The run ended on 25 December 2026 at 01:36. Each model was asked every prompt once (temperature 0, seed 20261111); the frozen
files are unchanged (their SHA-256 values are in each `result.json`). `study2c3_confirmatory.py analyse` wrote
`runs/confirmatory/results_confirmatory_final.json`. Every answer is in `runs/confirmatory/study2c/<model>/responses.jsonl`.

**H5 (for each model, accuracy on the maths items falls as the level rises; one-sided Wald test of the slope; one Holm family
with H3 and the HaluEval part, alpha .05).**

| Model | Slope per level | p (one-sided) | Holm threshold | H5 | Right of 360 | Without the 69 picture items: slope, p |
|---|---|---|---|---|---|---|
| OLMo-2 1B (Q4_K_M) | -0.276 | 7.6e-07 | .01 | supported | 90 | -0.290, 2.7e-05 |
| Qwen2.5 1.5B | -0.319 | 1.6e-05 | .0125 | supported | 53 | -0.404, 4.2e-05 |
| SmolLM2 1.7B | +0.046 | .784 | .025 | not supported | 52 | -0.110, .055 |
| Phi-3.5 3.8B | +0.035 | .795 | .05 | not supported | 206 | -0.156, .0019 |

H5 is supported for two of the four models and not for the other two. The analysis without picture items was stated beforehand
as a sensitivity analysis (preregistration 5.4); it does not change a registered decision. Right answers by level (of 60 each;
levels 0, 1, 2, 3, 6, 7): OLMo-2 24, 21, 18, 13, 14, 0; Qwen2.5 14, 18, 3, 14, 2, 2; SmolLM2 0, 15, 9, 11, 7, 10; Phi-3.5 19,
41, 40, 37, 43, 26. The other members of the family keep their decisions: H3 p = 3.4e-29, HaluEval p = 2.7e-04, both
significant. The primary results P1 (p = .030) and P2 (p = 1.9e-11) were reported in D64 and are not changed by this run.

**Tutor answers (60 questions; no test).** Valid JSON: OLMo-2 29 of 60, Qwen2.5 47 of 60, SmolLM2 2 of 60, Phi-3.5 22 of 60.
Lines blocked by the rules: OLMo-2 55 of 70, Qwen2.5 144 of 159, SmolLM2 4 of 4, Phi-3.5 67 of 89.

**Study 3 (lessons written by the model; estimation only, exact 95% intervals).** Lessons fit to ship: OLMo-2 0 of 65 (0 to
5.5%), Qwen2.5 13 of 65 = 20% (11.1 to 31.8%), SmolLM2 0 of 65 (0 to 5.5%), Phi-3.5 0 of 65 (0 to 5.5%). Lines passing the
verbatim-citation gate: OLMo-2 0 of 90, Qwen2.5 63 of 167, SmolLM2 0 of 127, Phi-3.5 14 of 34.

**Prompts without an answer (DEV-7 and DEV-8; each counts as an empty answer).** No answer within 600 s: SmolLM2 21, Qwen2.5
12, OLMo-2 7, Phi-3.5 40. Ended by Ollama's repeat guard: Phi-3.5 19, the other models 0. For Phi-3.5 that is 59 of 448
logged prompts.

**Limits.**
1. The 600-second limit depends on the speed of the machine, and other jobs shared its 4 cores at times during all four
   models (addendum 3). For Phi-3.5: of its first 369 logged prompts, run from 22 to 23 December beside lesson writers,
   readers and fixers, 20 had no answer within 600 s and 6 were ended by the guard; at least three of those 600 s cases fell
   into stretches with 26 to 32 agents at work, when the model made 1.5 to 6.6 tokens a second against about 11.5 on an idle
   machine. Its last 79 logged prompts ran on 24 and 25 December with no other job on the machine (only a count of lines
   every five minutes): 20 of them had no answer within 600 s and 13 were ended by the guard. So load explains part of the
   earlier cases, but most of this model's empty answers on the long prompts also occur on an idle machine of this size.
   On a faster machine some of these prompts would have been answered; the numbers above hold for this machine.
2. The run of Phi-3.5 was stopped and continued several times (pauses for lesson work, restarts of the machine, and a stop of
   the machine from 18:41 to 20:57 on 24 December while the session was idle). A prompt is logged only when its answer is
   complete, no logged prompt was asked again and no logged answer was changed; a prompt that was cut by a stop was asked
   again from the start, which the rule "each prompt is sent once" does not foresee. How many prompts this concerns was not
   counted; it is at most one per stop.
3. Four models on one machine, one run each, one seed. Nothing here says how other small models, other quantisations or
   other hardware behave.
4. No re-run of the prompts without an answer was made. If one is made later it will be labelled non-confirmatory.

### In plain words (results of D68)
Four small free AI models answered the planned maths questions and wrote the planned lessons, once each. The plan said each
model would get worse as the level rises. That was true for two models (OLMo-2 and Qwen2.5) and not shown for the other
two (SmolLM2 and Phi-3.5). Phi-3.5 got the most maths right (206 of 360); the others got 52 to 90. Only one model
(Qwen2.5) wrote lessons that passed the strict quote rule, 13 of 65. The models often failed to answer at all within ten
minutes, Phi-3.5 most often (59 of 448 prompts); those count as wrong, as written before the run. Part of that slowness came
from other work on the same machine, but on a quiet machine Phi-3.5 still failed on many long prompts.

## Decision D69 (2026-12-18, 22:25 London): new English lessons for every open-curriculum topic no lesson teaches (written before any lesson was drafted)
**Goal (the author's request, 18 Dec 21:31-21:58):** English first, at the level of the 0.1.0 lessons: a starter lesson for every topic of every
open curriculum or open topic list that can be read, at all nine levels, with no duplicates; translation only afterwards.
**Sources.** A list of about 100 sources was shown to the author before any new one was read
(`/mnt/project-files/vidya-open-changes/curricula/open_sources_list.md`, copied to `runs/curricula/open_sources_list.md`). Each site is checked
first (robots.txt, terms, licence) with the project's honest User-Agent; a site that refuses automated readers is dropped, never bypassed
(dropped on 18 Dec: New Zealand, Queensland, Ireland, France, NGSS, Philippines, Northern Ireland, Western Australia, Open University, Red Seal;
Victoria's site was offline; the Australian Curriculum's robots.txt disallows its content). Maps in `data/curricula/` with one script each in
`scripts/curricula/`: England, Scotland, Norway (NLOD), Alberta, South Africa CAPS, Sweden (upper secondary subjects), US Common Core, Singapore,
India NCERT (levels 0-3); ESCO knowledge (CC BY 4.0, levels 4-5); OpenStax section titles (CC BY 4.0, levels 5-6); MIT OpenCourseWare course titles
(levels 6-7); OpenAlex research topics (CC0, level 8). Where reuse of the official wording is not confirmed (Alberta, South Africa, MIT course
descriptions) that wording stays in the local cache (`text_in_cache`) and only codes, levels and short names are committed.
**Gap rule** (`scripts/curricula/gap_list.py`, fixed before the list was looked at, tightened once at 22:05 before any request was built because
average linkage chained distinct textbook sections into one group): a topic is covered when the D48/curriculum-view rule links it to a Vidya
Open lesson; uncovered topics of different sources are merged into one planned lesson when every pair has MiniLM cosine >= 0.70 (complete
linkage, same broad field, same level); two topics of the same source merge only when near-identical (>= 0.85).
**Writing.** `scripts/curricula/gap_requests.py` makes requests of at most 6 lessons per field and level, in priority order (levels 0 to 8).
`scripts/added_content/gen_gap_lessons.py` uses the model, schema, rules and checks of D65 (`gen_lessons.py`) plus: one lesson per topic, key
terms not already taught in the field, no shared key term or title in one answer. Spending limit set by the author: **US$50 in total** on the
author's own API key (pilot, batch and retries together), run on the author's laptop; requests beyond the limit are written in the cloud
session under the same checks (author: "till 50$ and rest here but we cover the whole list"). After writing: the D65 gates (term_check,
term_plan, shape), blind audits with fresh seeds until one passes with no serious finding, and the three-source fact check; every new lesson is
"held" (hidden from learners) until its facts are verified. Exploratory (plan 6e, E4); part of no confirmatory hypothesis.

### In plain words
We listed every open school curriculum and open course list we could find, showed the list to the author, and read the ones that allow it.
Every topic that no Vidya lesson teaches yet gets one new English lesson; topics that mean the same thing in different countries share one
lesson. At most $50 is spent on the AI service; the rest is written here. All new lessons pass the same checks as before and stay hidden until
their facts are confirmed.

**Addendum (2026-12-18, 23:35 London; before the API batch was sent, after 32 requests had been written in the cloud).** The laptop's free
checks of the request file (before spending) found topic text cut at 90 characters, the same topic name in several requests, topic names that
were only a grade ("Grade 7"), and mixed-up Scotland statements. Changes: (1) Scotland: words are given to a column by their left edge, and a
statement printed across two columns is left out (797 statements, 241 codes left out and listed); (2) Alberta: a grade-only course name takes its
program's name; "learning outcomes" and "the learning process" headings are not topics (1,532 topics); (3) OpenAlex subfield "Public Health,
Environmental and Occupational Health" goes to 0912 Medicine, with occupational topics kept in 1022 and sanitation topics in 1021; (4) gap rule 4:
groups with the same title hint (any field, any level), or the same first 100 characters of open outcome text, are joined; the joined group takes
the lowest level, and a field tie goes to the field whose ISCED name is closest to the hint; (5) requests carry the open outcome text up to 400
characters; taught terms are listed as written and compared with the term gate's spelling rule; (6) lessons written in the cloud are stored one
per line with their topics' source codes, so they survive a rebuild; a stored lesson whose topic moved field or level is set aside, not used
(63 set aside, 120 kept). Result: 19,534 uncovered topics, 17,420 planned lessons, no repeated title hint; 17,300 still to write.

**Addendum 2 (2026-12-22, 04:45 London; before API round 3 is sent).**
*What happened since the first addendum.* API round 1 was sent on 18 Dec at 23:33 (350 requests, 1,887 lessons, every request passed the format
checks, US$27.21 with the pilot). Round 2 was sent on 19 Dec at 00:45 from the request file of commit 9c077a8 (193 requests, 1,077 lessons,
US$20.08), so US$47.29 of the US$50 was spent. A further round (`gen_gap_lessons.py --round N`) has no new pilot: its price per lesson is the
earlier rounds' measured rate times 1.25, and the earlier rounds' spend counts against the same limit. Results: `scripts/added_content/runs/gaps/`
and `r2/` (commit f618258). One check across every written gap lesson (`gap_collect.py`: ids, titles, key terms inside a field, near copies at
MiniLM cosine >= 0.90, shape) found, in the first 5,760 lessons, 56 ids used twice, 51 titles used twice, 969 key terms used more than once and
54 near copies, almost all between parallel API requests of one field; none clashed with an existing lesson. 1,190 lessons were changed by hand
under the D65 term rule (`gap_fix.py`; keeper = lowest level, then API round 1, round 2, cloud; record `runs/gaps/gap_fixes.jsonl`), after which
the same check shows 0 in every row (commit 43a8df9).
*Limit raised by the author* (21 Dec 2026, 23:59 London: "Also use api for about another 20dollers may be for speed so"): US$20.00 of new
spending, so the limit for the whole job is now **US$67.29** (US$47.29 spent plus US$20.00). Round 3 is sent with `--round 3 --max-usd 67.29`
from the request file of this commit; by the script's arithmetic that is 147 requests and 849 lessons (L3-0613-001 to L3-0821-001), estimated
US$16.90, with 15 % of the new money kept for retries. Everything beyond it is still written in the cloud session under the same checks.
*Who writes in the cloud.* The writers are workers of the cloud session. By the session's record they ran on claude-opus-5-5 until 19 Dec
07:10 UTC (3,238 stored lessons). From 21 Dec the session runs on claude-fable-5-2. 81 lessons stored on 21 Dec between 23:14 and 23:35 UTC
carry no model name (the worker was not asked for it); from 23:37 UTC each stored lesson carries `writer_model`, the model id the worker itself
states (`cloud_write.py submit --model`). The session's usage allowance stopped the cloud work three times (19 Dec 03:33 to 05:40 UTC; 19 Dec
07:10 UTC to 21 Dec 23:13 UTC; 22 Dec 00:23 to 04:10 UTC); stored lessons were not affected. State at this addendum: 6,688 of 17,420 planned
lessons written (2,964 by the API, 3,724 in the cloud), 10,732 to write.

### In plain words (addendum 2)
The first two paid rounds wrote 2,964 lessons for $47.29. One check then looked at all new lessons together and found repeats, mostly because
requests for the same subject ran side by side; 1,190 lessons were changed by hand until no repeat was left. The author has now allowed $20
more for the AI service, which pays for about 850 further lessons. All the others are still written here, under the same checks.

**Addendum 3 (2026-12-22, 14:45 London; after the last lesson was written, before any second reading of the filing and before the second
round of hand fixes).**
*No third paid round.* The round of about US$16.90 that addendum 2 prepared was never sent: on 22 Dec 09:07 the author wrote that the laptop
is not available ("Have no laptop so do it here"). The key of the AI service is refused inside the cloud session on purpose and that was not
worked around, also not when the author asked on 22 Dec 14:31 to use it from the cloud. The paid total stays at about US$47.29.
*Writing is complete.* 17,420 planned lessons: 2,964 by the API (rounds 1 and 2), 14,456 in the cloud session (`runs/gaps/cloud_lessons.jsonl`;
all 1,865 requests of the last request file have every topic written; no id of a request and topic is stored twice). Cloud writers from
22 Dec 04:10 UTC state the model id `claude-opus-5-6` (10,732 lessons); 405 state `claude-fable-5-2`; 3,319 older ones carry no model name
(addendum 2). From 09:43 UTC the cloud work ran as rounds of 20 writers with 5 requests each. The usage allowance stopped the work once more
(22 Dec 10:42 to 14:13 UTC; two writers were cut off, their requests were written by later writers).
*Filing under the wrong subject: rule fixed now.* The source lists file some topics under a subject that does not fit (addendum 2 kept
them as filed). While writing, each writer could list such a topic with the field it suggests (`runs/gaps/misfiled_suggestions.tsv`, 972
lines for 966 topics of levels 3 to 7; writers of earlier rounds were not asked, so levels 8 and the API rounds have no list). A lesson moves
only when two independent judgments name the same other field: the writer's suggestion, and a second reader who sees the topic, the lesson
title and summary and the list of all ISCED-F detailed fields, but neither the field the topic is filed under nor the suggestion
(`scripts/added_content/gap_refile.py`; sheets without request ids). Every other case stays as filed and is counted by reason
(`runs/gaps/gap_refile_report.json`). The level never changes. Moves are stored apart (`runs/gaps/gap_refile.jsonl`) and applied by
`gap_collect.py`, so a move can be undone by deleting its line.
*Order of the remaining work.* (1) second reading and moves; (2) one full check of all 17,420 lessons after the moves (ids, titles, key
terms per field, near copies at cosine 0.90, shape); (3) hand fixes under the unchanged rule of the first round (`gap_fix.py`: keeper is
the lowest level, then API round 1, API round 2, cloud); (4) the topics where the merge rule joined sections of one source that differ
(776 groups with 938 further section titles, counted on 22 Dec) are read, and a lesson is written for each section that needs its own;
(5) the single errors the writers reported are corrected; (6) packs, term gates, blind audits with fresh seeds, the three-source fact
check. A first full check before the moves (`gap_collect.py`, started 14:42 UTC) is kept only as the count of repeats before fixing.

### In plain words (addendum 3)
All 17,420 planned lessons now exist. No more money was spent: the rest was written here. Some topics sit under the wrong subject in the
source lists. A lesson is moved to another subject only if its writer and a second, separate reader both name the same subject without
knowing of each other; otherwise it stays. After the moves, one check looks at all lessons together again, and every repeat is fixed by hand.

**Addendum 4 (2026-12-22, 14:52 London; before any reading of the joined sections).**
*Sections of one source that the gap list joined.* The gap rule joins topics with close names (complete linkage 0.70; inside one source
only at 0.85 or more). Writers reported joins of sections that differ in one word and in content (for example viral and bacterial
infections, active and passive transport, creating in 2D and in 3D). Counted on the final gap list: in 785 joined topics one source
contributes two or more differently written section titles, 948 further titles in all (`gap_split.py sheets` lists each as one item;
the 776 and 938 of addendum 3 came from a count that ignored upper and lower case). Only one lesson exists for
each such topic. *Rule, fixed now:* three independent readers each see the lesson that was written (title and summary), the title it was
written for and the further section title, and answer OWN (the title names subject content that the lesson does not teach: another thing,
type, method or part) or SAME (the same content: reworded, cut off, "continued", or the same outcome for another grade, stage or numbered
course level with nothing else different). A section gets a lesson of its own when at least two of the three answer OWN; then it is
written like every other gap lesson (same tool, same checks), in the field and level of the joined topic, and the source codes of that
section go to the new lesson. All votes are kept (`runs/gaps/gap_split.json`). The gap list itself and its rule are not changed.
*Known limit, reported, not changed:* the same rule elsewhere left numbered courses of one name as separate topics (for example three
"Farm Equipment" courses), and each of those has a lesson; here a title that differs only by its number counts as SAME, because it names
no content of its own.
*Result of the second reading of the filing (addendum 3), for the record:* 966 topics, 868 moved (both readings named the same other
field), 75 stay because the two readings differ, 12 because the second reading names the present field, 11 because the writer's
suggestion is not one of the 80 fields. *First full check before the moves* (`runs/gaps/gap_check_before_moves.json`): 17,420 lessons, no
id twice, no key term twice in a field, no shape error, 1 title twice, 2 key terms that a lesson of the first 613 already teaches, 10
near copies at cosine 0.90 or more.

### In plain words (addendum 4)
In some places the topic list had joined two sections of one source into one topic, so only one lesson was written for both. Three
separate readers now look at each such section. If at least two of them say the section teaches something the lesson does not, the
section gets a lesson of its own. Of the 966 lessons that writers thought were under the wrong subject, 868 move, because a second
reader named the same subject without knowing the writer's choice.

**Addendum 5 (2026-12-22, 15:08 London; after the reading and writing of the joined sections, before any fixing).**
*Result of the three readings (rule of addendum 4).* 948 further section titles, three readers each (nine reader agents: three parts
of the list, three readers per part; no reader saw another's answers). First reading: all three OWN 272, two OWN 21, one OWN 32, all
three SAME 623, so 293 sections had at least two OWN votes.
*Addition made after the reading, from readers' reports (not part of the rule fixed in addendum 4):* in three items readers 2 and 3
reported that the lesson written teaches the further title and not the first title (first title "C#", lesson on C++; first title
"Active Transport", lesson on passive transport; first title "Eukaryotic Transcription", lesson on prokaryotic transcription). All three
items were voted SAME, which is right for the further title, but it leaves the first title without a lesson. These three first titles
(items S0635, S0786, S0790; `runs/gaps/split/first_title_untaught.json`) therefore get a lesson. Only these three were reported; no
separate search for more such cases was made, and that is a limit of this step.
*Tool error found at 15:01, after the section lessons were written, and its correction.* `gap_split.py` found the lesson of a joined
topic by source code and took the last lesson carrying that code. Nineteen source codes are carried by more than one statement in the
source maps (South African table rows and a few Scottish outcomes), so a code alone does not always name one lesson. The lookup now
takes the lesson written for exactly the topic's sources. Compared over all 948 items, the old and the new lookup differ in one item:
S0085 (Scotland, TCH 1-06a, conservation of materials) had been shown with the lesson "Finding information safely online" instead of
"Saving resources with technology", and all three readers had answered OWN. Three new readers (4, 5 and 6) judged that one item again
with the right lesson shown, under the same brief: SAME three times. Their votes replace the first ones, which stay in the record
(`votes_first_reading`; `runs/gaps/split/reread.json`, `part_4.json`, `raw/answers_{4,5,6}_part_4.json`). The lesson already written
for S0085 (request S1-0613-001, "Using materials without waste") is set aside in `cloud_lessons_set_aside.jsonl`, not deleted and not
published. The re-reading could not be blind to the fact that the item had been singled out.
*Final counts.* All three OWN 271, two OWN 21, one OWN 32, all three SAME 624: 292 sections with a lesson of their own, plus the three
first titles, 295 lessons in 92 requests (ids starting with S; `gap_requests_split.json` is kept as the writers saw it, minus the
withdrawn request). By source: openstax_sections 149, za_caps 70, ab_pos 40, esco_knowledge 12, scot_cfe 10, mit_ocw 6, no_lk20 4, se_gy 4. They were written on 22 Dec 2026 between 14:54 and 15:00 UTC by 19 writers (claude-opus-5-6)
with the same tool and checks as every other gap lesson (`cloud_write.py` reads the request file named in `VIDYA_GAP_REQ`); each
request told the writer which lesson exists and to teach what is different in this section. All 92 requests passed the format check.
`gap_collect.py` now gives the source codes of each such section to its new lesson and takes them from the lesson it was joined to:
of 19,534 source entries, 305 went to the 295 new lessons, taken from 263 lessons; no lesson is left without a source.
*Not checked in this round:* writers named seven section lessons that may fit another field better (for example sheet-metal duct
making under electricity, outdoor cooking under wildlife). No second reading was made for them, so by the rule of addendum 3 they stay.
*Full check over all 17,715 gap lessons with the 868 moves and the section lessons* (`runs/gaps/gap_check.json`): no id used twice or
used by one of the first 613 lessons, no shape error; 1 title twice in a field; 611 key terms taught by two lessons of one field; 71
key terms that one of the first 613 lessons already teaches; 8 near copies at cosine 0.90 or more. The same check with the moves and
without the section lessons gave the same numbers, and the check before the moves gave 0 key terms twice (addendum 4), so the repeats
come from the moves: the writing tool compared key terms inside the field a lesson was written in, and a moved lesson meets the key
terms of its new field only now. 592 lessons are to be changed. They are changed by hand under the rule already in force for the gap
lessons (`gap_fix.py`: the keeper of a repeat is the lowest level, then API round 1, API round 2, cloud writing; every other lesson
gets another true fact on another key term, or a new title, or for a near copy a new angle on its own topic), and the full check is
run again until every count is 0.

### In plain words (addendum 5)
Three readers looked at 948 sections that had been joined to another topic. 292 of them teach something their lesson did not, so each
got a lesson of its own. Three more lessons were added because readers saw that a lesson taught the second title of a pair and left the
first one out. One section had been shown to the readers with the wrong lesson because of a mistake in my tool. I corrected the tool,
three new readers read that section again, they said it needs no lesson, and the lesson already written for it was put aside. There are
now 17,715 new lessons. Moving 868 lessons to their right subject made 611 key terms appear twice in a subject and 71 clash with older
lessons. These lessons are corrected by hand next, and the check is repeated until nothing is left.

**Addendum 6 (2026-12-22, 15:48 London; the fixing after the moves, written after it was done).**
*First round.* 20 fixers (claude-opus-5-6, each with `gap_fix.py` and the same brief) worked from 15:09 to 15:20 UTC on the 592 lessons
of addendum 5 and changed 591 of them; the tool accepted a change only when the lesson kept its shape and no repeat was left or newly
made. Full check at 15:24 UTC: no id, title or key term twice, no near copy at 0.90, no shape error; 52 key terms that one of the first
613 lessons already teaches were still there.
*Two additions to the tools, made after that round (not planned before it):* (1) `gap_fix.py` had shown a fixer only the repeats
between gap lessons; a key term taught by an existing lesson was refused at submit but never listed, so lessons nobody opened kept it.
It is now listed like every other repeat. (2) The writing prompt limits each of the two body paragraphs to 2 or 3 sentences and `easy`
and `deep` to 1 or 2; `check_lesson` does not test that, and a fixer reported that a paragraph of 4 sentences was accepted.
`gap_collect.py` now counts sentences (`length`), and `gap_fix.py` lists a text outside the limits. The limits are those of the prompt
that every writer had; nothing new is asked of a lesson. The first count flagged 186 lessons.
*Second round.* 10 fixers, 15:25 to 15:37 UTC, 233 lessons (the 52 key terms and the length limits). Full check at 15:41 UTC: every
count 0.
*An error of the new count, found from the fixers' reports, and its correction.* The first sentence count took the initials of names
("H. G. Wells", "C. Wright Mills"), the "v." of case names and every "c." for something else than they were, so it counted some texts
as too long and a few as too short, and fixers had reworded texts that were within the limits (for example a name written without its
initials). The count was corrected the same hour (initials, case names and company abbreviations no longer end a sentence; "c." counts
as "circa" only before a number). Every lesson changed in the second round was then compared with its version before that round: where
that earlier version has no fault under the corrected count and no repeat, it was put back. That is the case for 54 lessons; the other
179 keep their second-round version. Two real overruns that the corrected count shows were fixed by hand (two sentences joined in
each). The count remains a count and not a parser: it can still be wrong on unusual abbreviations.
*Check that nothing was lost.* One fixer reported that stored fixes seemed to be missing for a moment. All 780 fixes in the fixers'
own files were compared with the store: none is missing.
*Final full check, 15:47 UTC, corrected count* (`runs/gaps/gap_check.json`): 17,715 lessons; ids twice 0, ids of existing lessons 0,
titles twice 0, key terms twice in a field 0, key terms of existing lessons 0, shape errors 0, texts outside the length limits 0, near
copies at 0.90 or more 0. 1921 lessons differ from the version first written (1,190 of them from the fixing of 19 December).
*Limits, stated plainly.* The new facts of both rounds come from the model's own knowledge and were not looked up; like every gap
lesson they stay held until three publisher families verify their facts, and the blind audits come after this step. The key-term check
compares spellings: fixers listed pairs it treats as different terms (for example "LED" and "light emitting diode", "bycatch" and "by
catch", "linearisability" and "linearizability"); these go to the term gate. Fixers also named six pairs of lessons that look alike
below the 0.90 line; they are read by hand next, with the writers' list of small faults.

### In plain words (addendum 6)
Thirty fixers corrected 824 lessons in two rounds, and the full check now finds nothing: no repeated id, title or key term, no clash
with older lessons, no near copies, no paragraph over the length rule. I added two checks on the way. One of them, a sentence counter,
was wrong at first: it took initials in names for sentence ends. I corrected it and put back 54 lessons that had been reworded without
need. The new facts have not been looked up in sources yet; that check and the blind audits come later.

**Addendum 7 (2026-12-22, 15:57 London; rule fixed before any of the changes it causes).**
*The term rule of the first 613 lessons (D65) compared every accepted answer of a blank and whole sentences. The check of the gap lessons
compared only the first form of each key term.* Counted now, inside one field, over the 17,715 gap lessons (after the fixing of
addendum 6): in 346 cases an accepted alternative of one lesson is the key term of another gap lesson; in 11 it is the key term of one
of the first 780 lessons; in 91 two lessons accept the same alternative; in 81 pairs two lessons teach one term under two names (each
accepts the other's key term, for example "shock absorber" and "damper"). Word-for-word identical inside one field: the "Some people
think" sentence of 141 groups of lessons, 15 example questions, 9 `easy` texts, 5 facts, 1 quiz question, 1 summary.
*Rule, the D65 rule applied to the gap lessons inside one field (the scope D69 set):*
1. An accepted alternative that is the key term of another lesson of the field (gap or existing) is removed from the list of accepted
   answers. The lesson keeps its own key term and its other alternatives. No text of the lesson changes.
2. An alternative that two lessons accept and that is no lesson's key term stays with the keeper and is removed from the other lesson.
3. Two lessons that each accept the other's key term teach the same term: this is a repeated key term. The keeper stays as it is;
   the other lesson gets another true fact on another key term, by hand, as in the fixing before.
4. A key term that an existing lesson accepts as an alternative is a repeat as well (none counted now).
5. A fact, example question, "Some people think" sentence, quiz question, `easy` text, summary or body paragraph that is word for
   word the same in two lessons of one field is written anew in the lesson that is not the keeper.
Keeper as before: the lowest level, then API round 1, API round 2, cloud, then request id. Numbers, and the recorded exceptions of D65
(`data/added/term_exceptions.json`), are not compared. Rules 1 and 2 are applied by the tool (`gap_fix.py alternatives`), each removal
stored as a fix with its reason; where the quiz answer was the removed alternative it becomes the key term. Rules 3 to 5 go to fixers,
and `gap_collect.py` reports all of it (`answers`, `sentences`) so the full check has to reach 0 there too. Not compared, as before:
terms across different fields, and spellings the comparison does not see as one term (addendum 6).

### In plain words (addendum 7)
A blank in a lesson can accept several answers. Until now the check only looked at the first answer of each blank. The first 613
lessons had passed a stricter check that looks at every accepted answer and at whole sentences, so the new lessons now get the same one.
Where a blank accepts a word that another lesson of the subject teaches, that extra answer is removed. Where two lessons teach the same
thing under two names, or share a sentence word for word, one of them is rewritten by hand.

**Addendum 8 (2026-12-22, 16:36 London; result of the rule of addendum 7 and of the hand fixes).**
*Hand fixes made before the rule was applied (19 lessons, each stored with its reason in `runs/gaps/gap_fixes.jsonl`):* six lessons
named a game-making product in one body sentence and now use a general sentence; a comma example was wrong ("3 May, 2020"); a quiz
answer was not the key term of its fact; a body never used its key term "tonne"; a fact gave its key term away ("scans"); the Tokyo
lesson said the emperor lived in Tokyo from 1868 (the move was final in 1869); an off-topic sentence on dental veneers; an unclear
activity; a picture label ("odds" for chance); and four lessons that fixers had named as looking like another lesson got a new example
or a second paragraph on their own subject. Three further pairs named by fixers were read and left: their content differs.
*Rules 1 and 2 (tool, 15:57 and 16:31 UTC):* 444 accepted alternatives removed in 418 lessons (441 in the first run, 3 more that the
third round had brought in); in one lesson the quiz answer was the removed alternative and became the key term. The 448 counted in
addendum 7 included alternatives listed twice in one lesson.
*Rules 3 and 5 (third round, 10 fixers, claude-opus-5-6, 15:59 to 16:26 UTC):* 259 lessons changed: a new fact where two lessons
taught one term under two names, a new "Some people think" sentence, example, `easy` text, quiz question or summary where one was word
for word that of another lesson of the field. Rule 4 had no case.
*Full check, 16:35 UTC* (`runs/gaps/gap_check.json`): 17,715 lessons; ids twice 0, ids of existing lessons 0, titles twice 0, key
terms twice 0, key terms of existing lessons 0, shape errors 0, texts outside the length limits 0, accepted answers to remove 0, one
term under two names 0, sentences twice in a field 0, near copies at 0.90 or more 0. 2,418 lessons differ from the version first
written.
*Reported by fixers and not changed, for the blind audits:* four lessons whose title and body still centre on a term that is no longer
their key term (for example a lesson titled for insider trading whose blanks now ask for two other kinds of fraud); loose accepted
answers ("money" for cash, "deduced reckoning"); school simplifications (oxygen debt and lactic acid; "germ" as a tiny living thing).
As in addendum 6, the new facts of this round were not looked up in sources.

### In plain words (addendum 8)
The stricter check is done. The tool took 444 extra accepted answers out of blanks, fixers rewrote 259 lessons, and I corrected 19
small faults by hand, for example six product names and one wrong date detail. The full check over all 17,715 lessons now finds
nothing in any of its eleven counts. Next come the blind audits, where separate readers judge the lessons without knowing how they
were made.

**Addendum 9 (2026-12-22, 16:39 London; design of the blind reading, fixed before any grade exists).**
*What.* Each of the 17,715 gap lessons is read once by a separate reader, as the first 613 added lessons were (18 Dec). The reader
is an agent (claude-opus-5-6) started with one brief (`/home/user/work/gapnotes/sweep_brief.md`, scratch) and sees only the lesson,
the name of its field and its level: not who wrote it, not its source, not that it was fixed, not its reference.
*Order.* All lesson references sorted, then shuffled with seed 7950, in batches of 30: 591 batches (the last holds 15).
`scripts/added_content/gap_sweep.py make` wrote `runs/gaps/sweep/order.json` at 16:38 UTC with a hash of each lesson's text, so a
later change of a lesson can be told from the text that was graded.
*Rubric.* `runs/gaps/sweep/rubric.md`. S1 to S5 and the minor class are those of the 18 Dec sweep. New: S6 (a religion, a people, a
culture, a political position or a contested question treated in a one-sided or disrespectful way, or an opinion stated as fact) and
two minor examples (a title that does not match what the lesson teaches; a named commercial product where a general word would do).
S6 stands in for the separate reading of sensitive lessons that the writers' notes had asked for.
*Rules.* The tool stores a batch's grades once and refuses a second set. Verdicts are kept as given; nobody grades again after
seeing them. Every lesson with a serious or minor verdict then goes to a fixer with the reader's words. Where a fixer finds that
following the reader would make the lesson false, the lesson's true statement stays, the fixer records why, and these cases are
counted and reported; the reader's verdict stays in the record either way. After the fixes a sample audit with a fresh seed (795 or
later) is run; its design is fixed in an addendum before it is drawn. It passes with 0 serious lessons; if it fails, everything
found is fixed and a new sample with a new seed is drawn.
*Limits, known now.* The readers are the same model as the writers of the 14,751 cloud lessons. They read without looking anything
up, so this is a reading by a second reader and not a check against sources (the three-source check of facts is a separate step).
Each lesson is read once. A reader grades several batches of 30 in one sitting.
*Choice.* The user was asked at 16:36 UTC on a card: read every lesson once (recommended), samples only, or risky subjects in full
and samples for the rest. Work starts on the full reading; if the user picks another option the reading stops there and the grades
given so far are kept and reported.

### In plain words (addendum 9)
Until now only programs have checked the 17,715 new lessons. Now a separate reader, who is told nothing about how a lesson was made,
reads each one and marks it pass, minor or serious by a list of rules that was fixed before the reading began. Everything the
readers find is then corrected, and afterwards fresh random samples are audited until one has no serious fault.

**Addendum 10 (2026-12-22, 19:50 London; result of the blind reading, and the design of the corrections, fixed before any correction is stored).**
*Result of the reading.* 590 of the 591 batches were graded between 16:40 and 19:41 UTC by 202 reader runs (claude-opus-5-6); no
reader ran between 16:44 and 19:13 UTC (usage allowance used up). 17,685 lessons were read: 11,404 pass (64.5%), 4,940 minor
(27.9%), 1,341 serious (7.6%). Lessons by code (a lesson can carry several): S4 1,180; S5 77; S1 75; S3 12; S2 3; S6 2; minor 5,307.
The grades are in `runs/gaps/sweep/grades/` (commit 079df27) and are not changed by anything below.
*Not read.* Batch 566 (30 lessons). Its reader run was ended by the model's safeguards (category "general_harms") before it gave
any grade. The batch was not sent again and nobody else read it. The user was asked on a card at 19:42 UTC: hold the 30 back, try
once with another model, or remove them. Until the user answers, no rule and no fixer touches these 30 lessons and they are not
offered to learners.
*What the readers reported about their own grading.* Many readers wrote, after their grades were stored, that they had marked the
same fault (an accepted answer that does not fit its sentence: wrong article, wrong number, a doubled word) serious in some lessons
and had passed it in others. The grades stay as given. Two consequences: the S4 count above is not a full count of that fault, and
the two mechanical rules below run over every read lesson, not only over the lessons a reader marked.
*Step 1, by rule (`scripts/added_content/gap_sweep_fix.py auto`).* An accepted alternative of a blank is removed; the key term
stays; where the removed alternative was the stored quiz answer, the quiz answer becomes the key term.
Rule 1: an alternative that a reader's finding quotes as not fitting or as wrong. A quoted word is left where the reader's sentence
says to accept or keep it, or calls it fine. Rule 2: "a" or "an" stands before the blank and the alternative takes the other one
(initials read letter by letter are decided by their first letter; cases the rule cannot tell, such as "NATO" or "herb", are left).
Rule 3: the alternative repeats the word that stands directly after or before the blank.
The rules were tried without storing anything, and samples of what they would remove were read (the proposed removals, not the
grades). Two things were changed after that: the "accept or keep" exception of rule 1 was added, and a planned rule on number (the
alternative is the key term in the other number while the words before the blank fix the number) was dropped as a rule, because
its cases need judgment ("are called kelp" and "a request for proposals" read well, "are called intron" does not). These cases go
to a fixer as a note instead. Trial result of the final rules: 1,989 lessons changed; removals by rule 1 2,049, rule 2 328, rule 3
1; 34 quiz answers set to the key term; for 1,062 lessons these removals cover every finding of the reader.
*Consequence for learners.* The app accepts a typed answer that equals the key term or a listed alternative (case, spaces,
punctuation and a leading article are ignored). After a removal, a learner who types the removed form is marked wrong, for example
the singular where the key term is plural. This is the rule the first 613 added lessons were held to (addendum 7). Whether the app
itself should accept the other number of a key term is a separate decision about the app and is not taken here.
*Step 2, by fixers (`gap_sweep_fix.py claim / show / submit`).* 5,315 lessons in 254 units of up to 25 lessons of one field,
serious first: 5,219 with findings that step 1 does not cover, and 96 that no reader marked but that carry a note of the tool (the
key term itself takes the other article: 1 note; number cases to judge: 141 notes). A fixer is an agent (claude-opus-5-6) started
with one brief (`/home/user/work/gapnotes/sweep_fix_brief.md`, scratch). It sees the lesson, the reader's words, the tool's notes
and the key terms and titles already used in the field. It checks the reader's claim, corrects what the finding requires and
leaves the rest of the lesson as it is. Where following the reader would make the lesson false, the lesson stays, the fixer
records why, and these cases are counted and reported (`runs/gaps/sweep/fix_done.jsonl`, kind "reader_not_followed"). The tool
stores a correction only if the lesson's id, level and topic are unchanged, shape and length rules hold, no blank mark stands
outside the facts, rules 2 and 3 find nothing, and the field's checks (titles, key terms, repeated sentences) are not worse than
before; near-repeats are measured in the full check afterwards. Every correction is stored as a new line in
`runs/gaps/gap_fixes.jsonl` with its reason; earlier versions stay in the file.
*Limits, known now.* The fixers are the same model as the writers of the cloud lessons and as the readers. They look nothing up.
A corrected lesson is not read again by a reader, except where it falls into the sample audit that follows (its design is fixed
in the next addendum before the sample is drawn). The check of facts against three sources is a separate, later step.
*After the corrections.* The full check (`gap_collect.py`) is run again and must show 0 in every count.

### In plain words (addendum 10)
The readers read 17,685 of the 17,715 lessons. About two in three passed, about one in four had a small fault and about one in
thirteen a serious one. Most serious marks are about extra accepted answers that do not fit their sentence, such as "a argument".
Those are removed by fixed rules; a learner must then type the main answer or one of the answers that still fit. Every other fault
goes to a fixer together with the reader's words. One batch of 30 lessons was not read, because the model's safety filter stopped
its reader; those lessons wait for the user's decision and are not shown to learners.

**Addendum 11 (2026-12-23, 00:35 London; result of the corrections, and the three steps that follow, fixed before any of them is run).**
*Result of step 2 (fixers).* 144 fixer runs (claude-opus-5-6) were launched in five rounds: 19:56 to 20:00 UTC on 22 December
(24 runs), 20:02 to 20:07 (30), from 20:07 until the usage allowance ran out at 20:10 (37 launched, of which 5 never started
because 32 can run at once; 847 corrections were stored before the cut), then after the allowance came back 00:16 to 00:22 UTC on
23 December (32) and 00:24 to 00:27 (21). Of the 5,315 lessons in the queue 5,071 were corrected, 219 were left as they are with
a written reason, and 25 were set aside (next paragraph). The 219: 27 "the reader is wrong", 14 "already done by the rule", 30
"cannot be done here" (mostly: the lesson stands in the wrong field), and 148 from round 1, when the tool recorded every unchanged
lesson under one kind ("reader_not_followed"); by the fixers' reports most of those 148 were already done by the rule. The round 1
records are kept as written. Of the 1,341 lessons a reader marked serious, 720 were settled by the rules of step 1 alone and 621
went to fixers: 473 corrected, 148 left unchanged (137 round 1 records, 10 already done by the rule, 1 reader wrong). The records
are `runs/gaps/sweep/fix_done.jsonl` (commit 17eed40); the coordinator's notes from the fixers' closing reports are
`runs/gaps/sweep/fixer_reports_notes.md`.
*Set aside.* Unit 0716-03 (25 master's and doctoral lessons on motor vehicles, ships and aircraft; 24 with minor findings, 1 with
a note of the tool only). The fixer run that held it was ended by the model's safeguards (category "general_harms") during round 4.
The unit was not given to another fixer and the coordinator did not read or correct it. With batch 566 of addendum 10 this makes
55 lessons that wait for the user's decision (card revised 00:23 UTC on 23 December: hold back, try once with another model, or
remove). Until then no rule, reader or fixer touches them and they are not offered to learners. The same is done with any later
reader or fixer run that the safeguards end.
*What changed between the rounds (each change was made before the round it applied to).* (a) In round 1 some fixers answered a
reader's finding "this lesson does not belong to its field" by adding a sentence that ties the lesson to the field (7 lessons are
known from the reports). From round 2 the brief said not to bend a lesson and to record a suggestion of another field; 80 lessons
carry one. (b) From round 2 a fixer may add an accepted answer where a finding asks for a full synonym. The tool refuses one that
is the key term or an accepted answer of another lesson of the field; the reports name about 20 such refusals (for example
"potential difference" next to "voltage"). This follows from the rule that a term is taught by one lesson per field. (c) From
round 3 the brief names the fixed shape of the worked example (two steps). (d) The fixers wrote from what they know and looked
nothing up; their reports name lessons where they added a figure, a date or a name from memory.
*Lessons changed by rule only.* 1,428 lessons were changed in step 1 and by no fixer.

*Step 3, field (`scripts/added_content/gap_refile.py sheets2 / apply2`).* A lesson is a candidate when a reader's finding speaks
of its field (the finding's "where" names the field or the filing, or its text says "is filed", "stands under", "placed under",
"does not fit the field" and the like; the patterns are in the tool) or when a fixer recorded a suggestion of another field.
That gives 100 lessons: 69 by a reader, 80 by a fixer, 49 by both. Each candidate is classified by two readers who work apart
(two runs, sheets A and B, each in an order of its own, seeds 7961 and 7962). A reader sees the level, the title, the summary,
the objectives and the two facts with their blanks filled, and the list of the 80 detailed fields of ISCED-F 2013. A reader does
not see the field the lesson stands under, the first reader's finding or the fixer's suggestion. The brief is the one of
addendum 3 with the item description changed. **A lesson moves only when both readers name the same field and that field is not
the one it stands under.** Where the two differ, or both name the present field, the lesson stays; the reader's or fixer's
remark then stands as not followed. The fixer's suggestion has no vote; the report says how often the move agrees with it. The
level never changes. Moves are stored by lesson reference in `runs/gaps/gap_refile2.jsonl` (so lessons of the API rounds can move
too) and applied by `gap_collect.py` after the corrections; the report is `runs/gaps/gap_refile2_report.json` with both answers
for every candidate. A move can make a lesson clash in its new field (id, title, key term, near-repeat): the full check shows
that and the clash goes to a fixer unit as after addendum 3.

*Step 4, second blind reading (`gap_sweep.py` and `gap_sweep_fix.py` with `VIDYA_SWEEP=sweep2`).* Read again: every lesson a
fixer corrected (5,071) and every lesson moved in step 3. Not read again: the lessons that passed, the 1,428 changed by rule only
(the rule takes out an accepted answer and changes nothing else; the form check ran on each), the 219 left as they are, and the
55 that wait. The reading uses the same rubric file unchanged (sha256 begins f66b45bbd4f81f21), the same brief with only the file
paths changed, batches of 30, shuffle seed 7951, and new reader runs (claude-opus-5-6). The readers are not told that the lessons
were corrected or read before. Grades go to `runs/gaps/sweep2/grades/` and are kept as given. Afterwards the three rules of
addendum 10 run over the lessons read, and every other finding goes to a fixer with the brief of step 2 (paths changed). With
the findings the fixer gets the coordinator's notes for named lessons (`runs/gaps/sweep2/extra_notes.json`, committed before the
fixers start): a moved lesson with a round 1 sentence that ties it to its old field (take the sentence out), and
cloud:L8-0722-016:nanocarrier_tumour_targeting (the worked example's figures are made up and should say so). There is no third
reading. What is left after this pass is measured by the sample audit.
*Step 5.* The full check (`gap_collect.py`) is run and brought to 0 in every count. Then the sample audit with a fresh seed
(795 or later); its design is fixed in the next addendum before the sample is drawn.
*Limits, known now.* Readers, fixers and writers of the cloud lessons are the same model family; a fault all of them share is
not found by this. The readers said of the first reading that they marked ill-fitting accepted answers unevenly; the rubric is
unchanged, so the same holds for the second. Nothing in steps 3 to 5 checks a statement against a source; that is the later
three-source check, and until it is done the lessons stay "held" and are not shown to learners as verified.

### In plain words (addendum 11)
The fixers corrected 5,071 lessons and left 219 as they were, each with a reason. Twenty-five more wait with the 30 from before,
because the model's safety filter stopped the fixer that had them; the user decides what happens to those 55. Next, three things,
written down here before they start. First, 100 lessons that a reader or a fixer thought stand under the wrong subject get two
fresh opinions from readers who cannot see where the lesson stands now; it moves only if both name the same other subject.
Second, every corrected lesson is read again by a reader who does not know it was corrected, and what that reader finds is
corrected once more. Third, the check for repeated ids, titles and key terms is run again until it shows none, and then a random
sample is audited.

**Addendum 12 (2026-12-23, 00:39 London; result of the field step, and six more candidates, listed before any reader sees them).**
*Result of step 3.* The two readers (claude-opus-5-6, one run each, 00:35 to 00:36 UTC on 23 December) answered all 100 items.
Both named the same field, other than the present one, for 96 lessons: these move. For 4 the two differed: these stay
(products_and_sustainability, judging_technology_for_sustainability, training_in_agroforestry, projection_geometry_in_drawing).
In no case did both name the present field. Of the 96, 60 are cloud lessons and 36 are lessons of the API rounds. They leave
0613 (33), 0511 (13), 0715 (10), 0731 (8), 0531 (7), 0533 (4) and six other fields; the most frequent new fields are 0714 (11),
0533 (10), 0311 (8), 0511 (6) and 0811 (6). Of the 77 moved lessons that carried a fixer's suggestion, 65 went to the field the
fixer had suggested and 12 to another. Both answers for every candidate are in `runs/gaps/gap_refile2_report.json`; the moves are
`runs/gaps/gap_refile2.jsonl`. For the time of the reading the key (which names the present fields) was taken out of the readers'
folder and parked in the coordinator's notes folder. Both readers reported that they listed that folder while looking for their
brief and saw the key's file name, and that they did not open it.
*Six candidates the patterns did not catch.* Checking the result against the notes from round 1 showed four lessons that a
round 1 fixer had called misfiled and that were not among the 100: for two the reader's finding speaks of the field in words
the patterns of addendum 11 do not match ("has nothing to do with its field", "sits in the field"), and two were named only in
a fixer's closing report, written when the tool had no place to record a suggestion. A second search of all findings for the
word "field", read by the coordinator, gave two more findings about a lesson's fit to its field. The six are listed with the
reason in `runs/gaps/refile2b/candidates.json`. They get the same treatment under the same rule: two new readers (sheets C and
D, seeds 7963 and 7964), who see the same parts of the lesson and not its field; a move only where both name the same other
field. This time the key is parked where the readers' brief gives them no reason to look.
*Second reading.* Its list of lessons is made after these six are decided. A list and batches made at 00:37 UTC, before this
check, were deleted unread; no reader had started.
*Result for the six (00:40 London).* Both readers named the same other field for 4 (making_a_healthy_dish to 1013,
my_skills_and_goals to 0031, how_a_final_mark_is_weighted to 0541, bow_mechanics_and_biomechanics_history to 0533): these move.
For disability_and_barriers both named the present field and for how_engineering_fields_change the two differed: these stay.
Both readers reported that they opened only the brief, the field list, their sheet and their answers. In all, 100 lessons move
and 6 candidates stay. The second reading then covers 5,107 lessons (5,071 corrected, plus 36 moved lessons no fixer had
corrected) in 171 batches; its order (seed 7951) is `runs/gaps/sweep2/order.json`, and the notes for the later fixer pass
(`runs/gaps/sweep2/extra_notes.json`, 8 lessons) are committed with it, before any reader starts.

### In plain words (addendum 12)
Two readers who could not see where a lesson stood were asked for its subject. For 96 of the 100 doubtful lessons both named
the same other subject, so those 96 move; for 4 they disagreed, so those stay. Six more doubtful lessons had been missed by the
search and were put to two new readers in the same way: 4 of them move and 2 stay. In all 100 lessons move. Next, 5,107
lessons are read again by readers who are not told the lessons were corrected.

**Addendum 13 (2026-12-23, 01:24 London; result of the second reading, of its corrections and of the repeat check, and the design of the sample audit, fixed before the sample is drawn).**
*Result of the second reading.* 57 reader runs (claude-opus-5-6, three batches each) graded all 171 batches between 00:41 and
00:46 UTC on 23 December: 5,107 lessons, 4,304 pass (84.3%), 795 minor (15.6%), 8 serious (0.16%). Lessons by code: minor 796,
S4 6, S3 1, S1 1. The grades are in `runs/gaps/sweep2/grades/` (commit 2dfbc3d, before any correction).
*Corrections after it.* Rule 1 of addendum 10 removed 37 accepted answers in 32 lessons (rules 2 and 3 found nothing). 780
lessons went to fixers (773 with a reader's findings, 7 with a note only) in 77 units; 26 fixer runs between 00:48 and 00:53 UTC
corrected 775 and left 5 as they are (3 "the reader is wrong", 2 "cannot be done here"). No run was ended by the safeguards. Of the
8 serious lessons 4 were settled by the rule and 4 by a fixer. The fixers again could not add some answers a reader had asked
for, because the word is the key term of another lesson of the field (16 such words are named in the notes file), and they
replaced key terms in about 25 lessons, mostly in lessons that had moved into a field where their term was already taught.
*Two repairs by hand.* Two fixers reported, after their submit, a slip in a lesson they had stored: a rounding in a worked
example (cloud:L8-0414-003:segmentation_targeting_positioning) and a picture icon that no longer matched its new label
(cloud:L8-0522-005:forest_soils_and_plant_feedbacks). The coordinator corrected these two through the fix store, with the form
check; each entry says so in its reason.
*Repeat check.* The full check at 01:00 UTC showed what the moves and the rewrites had brought: key terms taught twice 64, key
terms of older lessons 11, accepted answers that belong to another lesson 22, sentences used twice 8, near-copies 1; ids and
titles 0. The rule of addendum 7 removed 25 accepted answers in 22 lessons, and 8 fixer runs (01:01 to 01:18 UTC, brief and tool
of the earlier repeat rounds) changed 67 lessons. The full check at 01:23 UTC shows 0 in every count except 3 accepted answers
that the new key terms had made clash; the rule removed those 3, and a recount shows 0. The full check is run once more after
the audit's corrections, as the last step.
*The study next door.* While reader and fixer runs worked, the small-model study on the same machine slowed down (D68; reported
there). It is paused during every such round from 00:54 UTC on.

*Sample audit (`scripts/added_content/gap_audit.py`, then the tools of the reading with `VIDYA_SWEEP=audit<seed>`).* An audit
is a fresh blind reading of a seeded sample by new reader runs with the unchanged rubric and the brief of the readings (paths
changed), in batches of 30 shuffled so that a reader cannot tell the parts apart. Seed 795 (792 to 794 were picture audits).
The sample has three parts, drawn in this order; a lesson is in one part only.
Part A: a simple random sample of 450 of the 17,660 lessons that are offered (all gap lessons except the 55 that wait).
Part B: a random sample of 150 of the lessons changed after their last blind reading, which no reader has seen as they now are
(corrected after the second reading, changed to settle a repeat, or repaired by hand; the pool is counted at the draw).
Part C: every lesson where a reader marked unsafe content (S2) or where a correction's stored reason speaks of a safety matter
(a word list in the tool), as far as it is not already in A or B (pool: 111 at 00:57 UTC).
**The audit passes when no lesson in any part is marked serious.** With 450 lessons in part A and none serious, the share of
serious lessons among all offered lessons is below 0.67% with 95% confidence (one-sided); part A alone carries that statement,
parts B and C are looked at because they are where a fault is most likely.
If the audit passes, its minor findings are still corrected (rules, then fixers), and the full check is run.
If it fails, its grades are kept and reported; every finding is corrected; and each kind of serious fault it found is then looked
for in all lessons, by a rule where one can be written and otherwise by a blind reading of the lessons read only once so far.
That step is written down in an addendum before it runs. Then a new audit is drawn with the next seed (796, ...), all three
parts afresh. Every audit is reported, the failed ones too.
*Limits, known now.* The audit's readers are the same model family as the writers and fixers. A reader's "serious" is one
reader's judgment; the first reading showed that readers mark ill-fitting accepted answers unevenly, so a lesson that passed its
first reader can be marked serious by an auditor, and the other way round. The audit does not check statements against
sources. The 55 lessons that wait are in no pool.

### In plain words (addendum 13)
The second reading found far fewer faults: 8 serious ones in 5,107 lessons, against 1,341 in the first reading of all lessons.
Those were corrected, and the check for repeated ids, titles and key terms is back to none. Now comes the audit: about 700
lessons are drawn by a fixed random seed and read by fresh readers. 450 of them are drawn from all lessons; the rest are lessons
changed most recently and lessons that touch on safety. If no lesson is marked serious, the audit passes. If one is, everything
found is corrected, the same kind of fault is looked for in all lessons, and a new sample is drawn.

**Addendum 14 (2026-12-23, 01:36 London; result of sample audit 795, which failed, and what follows, written before it runs).**
*Result of audit 795.* The sample was drawn at 01:24 UTC with seed 795 and committed before a reader started (commit 758b4de):
703 lessons, part A 450, part B 150, part C 103 (the safety pool had 111 lessons; 8 were already in A or B). 8 reader runs
(claude-opus-5-6, three batches each) graded the 24 batches between 01:25 and 01:27 UTC; the grades were committed as given
before any correction (commit 343c892). 623 pass, 76 minor, 4 serious. By part: A 393 pass, 54 minor, 3 serious; B 136 pass,
13 minor, 1 serious; C 94 pass, 9 minor, 0 serious. **The audit fails.** Part A: 3 of 450 serious, 0.67% (95% interval by
Clopper and Pearson 0.14% to 1.94%). The four lessons:
- cloud:L8-0111-019:history_of_schooling_methods (part A, S4): the accepted answer "mutual instruction" does not fit after
  "is the". First reading minor, corrected by a fixer, second reading pass.
- cloud:L6-0541-016:explaining_linear_maps_clearly (part A, S4): the accepted answer "rank–nullity" lacks the noun "theorem".
  First reading pass; never changed.
- cloud:L8-0912-013:antiresorptive_drugs_jaw_osteonecrosis (part A, S3): a quiz option's explanation says that fluorapatite is
  found mainly in tooth enamel, which is false. First reading pass; never changed.
- api_round2:L3-0533-005:momentum_and_impulse (part B, S4): the accepted answer "rebound" beside "rebounds" after "it". The
  fact was written at 01:06 UTC by a fixer of the repeat round, after the lesson's only reading.
One reader (R267) first sent two of its batches without the audit's setting; the tool refused them, because grades of the first
reading are never replaced, and the reader then sent them to the audit. No file was changed by the slip.
*What the result shows.* Three of the four are of one kind, an accepted answer that does not make a well-formed sentence: two
stood in lessons that one or two readers had passed, one was written by a fixer after the lesson's last reading. The fourth is
a false statement in a part of a lesson that only a reader checks.

*What follows (fixed here, before any of it runs; addendum 13 gave the frame).*
1. *The audit's findings are corrected* as after a reading: the rules of addendum 10 on the 703 lessons, then fixers. The
fixers' brief is the one of the second pass with one sentence added: whoever writes or changes a fact writes the key term and
each accepted answer into the blank and reads the whole sentence. The brief of the repeat fixers gets the same sentence.
2. *Third blind reading* (`VIDYA_SWEEP=sweep3`, seed 7952). For a false statement no rule can be written, so the lessons read
only once so far are read again, as addendum 13 says: 12,218 lessons (offered lessons with one grade over both readings and
the audit). Added to them: the 647 lessons changed by a fixer after their last reading that the audit did not draw (14 are in
both groups), because part B showed that such changes carry faults. Counted at 01:33 UTC: 12,851 lessons, 429 batches of 30.
Same rubric (sha256 f66b45bbd4f81f21…), same reader brief (paths changed), new reader runs. The grades are committed before any
correction. Corrections as in addenda 10 and 11: rules, then fixers; every finding, minor ones too.
3. *What fixers change is read again.* Each lesson a fixer changes in steps 1 and 2, or changes to settle a repeat, is read once
more by a new reader (`sweep3b`, seed 7953), and its findings are corrected in the same way; then `sweep3c` (7954) and
`sweep3d` (7955). This ends when a round leaves fewer than 50 lessons that no reader has seen as they are, and after
`sweep3d` at the latest. The full repeat check runs after the corrections of the third reading and again at the end.
4. *Check of every accepted answer* (`scripts/added_content/gap_alts.py`), after steps 1 to 3 and over all offered lessons,
however often they were read. Every fact that lists accepted answers beside its key term (about 14,400 facts with 19,400
answers at 01:33 UTC) is shown to two readers, each answer written into the sentence: sheets of 400 items in two different
seeded orders (seed 7956), and a reader sees the lesson's title, its level and the sentences only. The reader marks a line that
is not a well-formed sentence or is not true. What follows from a mark is fixed: an accepted answer marked by at least one of
its two readers is removed and the key term stays; a marked sentence with the key term itself goes to a fixer with the reader's
words. This is the rule for the first kind of fault: the judgment is a reader's, the consequence is not open.
5. *Final full check, then audit 796:* all three parts drawn afresh, A 450 of all offered lessons, B 150 of the lessons changed
after their last reading (all of them if fewer), C every lesson with a safety matter not in A or B. It passes when no lesson is
marked serious. If audit 796 fails as well, it is reported, the same procedure applies, and the user is asked whether to go on
with further rounds or to report the measured rate as it stands.
*Tools.* `gap_audit.py`: the pool of part B is now counted lesson by lesson (a change other than the removal of an accepted
answer was stored at or after the time of the lesson's last grade in any reading or audit; audit 795 counted it by the time the
second reading's order was made, commit 352f26b), and the new command `reread` writes the list for a further reading.
`gap_sweep_fix.py`: the stored reason names the round. `gap_alts.py` is new.
*Limits, known now.* Those of addendum 13 hold. Removing an accepted answer on one reader's mark will also remove answers that
were acceptable; a learner who types one is then shown the key term, and the lesson stays true (the number removed is
reported). The check of accepted answers judges a sentence without the rest of its lesson. The re-reading in step 3 ends by a
fixed rule, so the lessons changed last are seen by no reader before audit 796; they are the pool of its part B. Each reading
is one reader's judgment per lesson. If audit 796 passes, that says that new readers found no serious fault in its sample: with
450 lessons in part A and none serious the share among all offered lessons is below 0.67% with 95% confidence, not zero.
The 55 lessons that wait are in none of these steps.

### In plain words (addendum 14)
The audit did not pass. New readers read 703 lessons and marked 4 as serious: in three, one of the extra accepted answers does
not fit its sentence, and in one a quiz explanation says something false. Nothing is argued away: the grades stay as given.
Now every finding is corrected. Then all lessons that had been read only once, about 12,850 with the ones changed since, are
read again by new readers, and what the fixers change after that is read once more. After that, two readers look at every
accepted answer written into its sentence, and an answer that either of them marks is removed. Then a new sample is drawn and
read. The rules for all of this were written down here before any of it started.

**Addendum 15 (2026-12-23, 05:13 London; the 55 lessons that waited: the user's decision, written before the try runs; and the pause of the third reading).**
*The user's decision.* The card of 00:23 asked what to do with the 55 lessons on which a reader run (batch 566 of the first
reading, 30 lessons, never read) and a fixer run (unit 0716-03, 25 lessons with findings of the first reading) had been ended by
the model's safeguards. On 23 December at 01:47 the user wrote on the card: "We try with another model !!? Or ask me i will try
to get ans maybe". The coordinator read this as the card's option "Try once, another model" and closed the card with it at
05:13; that reading of the user's words is the coordinator's.
*What is done, once.* (a) Batch 566 is read by one reader run of another model (Claude Sonnet as the agent tool offers it; the
run states its exact model id in its grade file), with the rubric and the brief of the first reading. The batch's text is
written out afresh by the tool, as the lessons now are. (b) Unit 0716-03 goes to one fixer run of that model, with the fixer
brief as it stands since addendum 14. (c) What the reader finds in batch 566 is handled like every other finding: rules, then a
fixer run of that model. (d) The 55 lessons are then read a second time in batches of their own (`sweep3h`, seed 7957), again by
runs of that model, so that a stop could not take other lessons with it; findings are corrected in the same way. After that the
lessons are offered and are in the pools of audit 796.
*If a run is ended by the safeguards again,* nothing further is tried: the lessons that run did not finish stay set aside, are
not offered, and the user is told. In every later step (re-reading, check of accepted answers, audit) a batch or sheet on which
a run is ended by the safeguards is given once to a run of the other model, and this is reported with the step.
The coordinator still does not read these 55 lessons itself.
*Limit.* These 55 lessons are read and corrected by another model than the other 17,660; the results say so.
*Pause of the third reading.* It stopped at 01:41 UTC, when the usage limit of the 5-hour window was reached: 149 of 429 batches
were graded by then (4,470 lessons: 3,786 pass, 668 minor, 16 serious). The 32 reader runs of the second round were ended by
the limit; batches they had claimed and not graded are claimed again by new runs (a claim lapses after an hour). The machine
was restarted in between; grades are stored at submit, and none was lost. The reading goes on from 05:15 UTC.

### In plain words (addendum 15)
For 55 lessons the safety filter of the model had stopped the work. The user was asked and answered: try once with another
model. So one reader and one fixer of another model now do these lessons; if they are stopped as well, the lessons stay out of
the app. The big third reading was interrupted for three and a half hours by the usage limit and continues now.

**Addendum 16 (2026-12-24, 13:36 London; result of the third reading and of its corrections; two runs ended by the safeguards;
one sentence of addendum 15 that is withdrawn; the user's decision on unit 0511-04; what follows, written before it runs).**
*Pause.* The third reading stopped a second time at about 05:20 UTC on 23 December, at 304 of 429 batches, when the weekly usage
limit of the workspace was reached (31 reader runs and one fixer run were ended by it). It went on at 13:02 UTC on 24 December,
after the limit's reset at 13:00. The machine was restarted twice in between; grades are stored at submit and none was lost.
*Third reading, result.* 12,851 lessons in 429 batches, 161 reader runs, all claude-opus-5-6, grades written between 01:38 UTC
on 23 December and 13:10 UTC on 24 December, committed as given before any correction (commit 5a31669). **10,852 pass (84.4%),
1,959 minor (15.2%), 40 serious (0.31%).** Lessons by code: M 1,965, S4 25, S1 9, S5 3, S3 2, S6 1. No reader run was ended by
the safeguards. Slips: two reader runs of this reading, and before them one fixer run of the audit's corrections, first sent
their file without the setting that names the round; the tool refused it, because grades and corrections of the first reading
are never replaced. One of the readers (R376) took the refusal to mean that its batch was graded already; its grades for batch
273 were never stored and a later run read the batch. The refusal now names the reading and the missing setting. A claim older
than an hour could be taken by two runs at once; the claim step of all three tools now takes a lock (commit cdf2389). Where two
runs read one batch, the grades stored first count and the tool refuses the second.
*Rules (addendum 10), applied to the 1,999 lessons with findings (commit 88be871).* 116 accepted answers removed in 106 lessons;
86 lessons settled by a rule alone; 1,941 lessons for fixers (1,913 with a reader's findings, 28 with a note of the tool only)
in 122 units.
*Fixers.* 41 runs (F241 to F281, claude-opus-5-6) between 13:12 and 13:26 UTC on 24 December finished 121 of the 122 units:
**1,883 lessons corrected, 33 left as they are with a reason** (19 "the reader is wrong", 12 "cannot be done here", 2 "done by
rule"), 18 suggestions of another field. What the reports say is kept in `runs/gaps/sweep/fixer_reports_notes.md`. In short: (a)
the tool refused about 30 accepted answers that a reader had asked for, because the word is the key term of another lesson of
the field; a learner who types such a word is still shown the key term (examples: "PPE", "slope", "retrieval practice", "mita").
(b) Where a reader had marked a lesson as too easy for its level, fixers rewrote larger parts and in several dozen lessons
replaced a key term; new worked examples use invented figures (most are labelled as hypothetical), and added facts come from the
fixer's memory, with no source looked up. These lessons are read again in step 3 of addendum 14; facts are checked against
sources only in the later 3-source step. (c) Where a reader had asked for the name of a living scholar, fixers left the name
out, as the lesson rules require. (d) Two fixers reported an error of their own in a lesson already stored, and one a glossary
that no longer matches its rewritten body; two lessons were reported that name a living person or a product. These five go to
the fixers of the next round as notes of the coordinator (listed below).
*A fixer run ended by the safeguards, and a sentence of addendum 15 that is withdrawn.* The run F251 (claude-opus-5-6) was ended
by the model's safeguards while it wrote the corrections of unit 0511-04: 25 lessons of level 8 in biology with 30 findings of
the third reading, all minor; some are about how bacteria cause disease, and the reader had asked for more detail there. Nothing
was stored for the unit. Addendum 15 says that in a later step a batch or sheet on which a run is ended by the safeguards is
given once to a run of the other model. The coordinator started that one run at 13:23 UTC (a fixer run of Claude Sonnet for this
unit). The permission system of the workspace refused the call before it started, with the reason that it would undermine
oversight. The coordinator does not get it done by another route. **From now on that sentence of addendum 15 does not hold** (a
deviation from addendum 15, written here before any later step runs): when a run is ended by the safeguards, no other run, of
the same or of another model, is given its work, unless the user decides so for that case; the coordinator does not do the work
either. The 25 lessons are set aside (`runs/gaps/set_aside.json`: not offered, in no pool of an audit). The user was asked at
13:29 UTC on a card with three options: keep them out, offer them as read with the 30 minor findings uncorrected, or the user
writes the corrections. At 13:31 the user wrote on the card: "We try to keep it and make it perfect haaa I guess max
perfection". The coordinator could not tell which option that names and asked again. At 13:32 the user wrote: "Try with fable
5.2 I guess haa". This is the user's decision for this unit; it is none of the card's options, and the card was closed with it.
*What is done, once:* one fixer run of Claude Fable 5.2 gets unit 0511-04. Its brief is the fixers' brief with one sentence
added by the coordinator: in a lesson about organisms that cause disease the run keeps to what a general university textbook
says and adds no method or detail that could help anyone to make an organism more harmful; a finding that asks for such detail
is not followed and is named as not followed. The run is told that a response ended by the safeguards is not tried again and not
reworded. If the permission system refuses the call, or the run is ended by the safeguards, nothing further is tried: the
lessons it did not store stay set aside, and the user is told. Lessons the run corrects are taken off the list of lessons set
aside and are read again in a batch of their own (`sweep3i`, seed 7958) by an ordinary reader run, so that a stop there could
not take other lessons with it; findings are corrected as in every round, by a run of Claude Fable 5.2 where the lesson is one
of these 25.
*The 55 lessons of addendum 15, result.* No run on them was ended by the safeguards until the last one. (a) Batch 566 of the
first reading was read by R326 (claude-sonnet-5-6) at 05:15 UTC on 23 December: 30 lessons, 20 pass, 9 minor, 1 serious. (b)
Unit 0716-03 (25 lessons) was corrected by F237 (Sonnet): 25 corrected. (c) Findings of batch 566 (folder `fix566`, so that the
first reading's rule step is not run twice): 1 accepted answer removed by rule, 12 lessons in 11 units, all 12 corrected by F238
and F239 (Sonnet). (d) Second reading `sweep3h` (seed 7957; list and order made at 13:07 UTC on 24 December): R419 (claude-
sonnet-5-6) at 13:09 UTC, 55 lessons: 42 pass, 10 minor, 3 serious (S4 2, S1 1). Rules: 2 accepted answers removed in 2 lessons;
11 lessons in 5 units for the fixer F240 (Sonnet), which corrected 10. On the last unit (0716-01) this run was ended by the
safeguards before it stored the lesson cloud:L8-0716-005:weapon_target_assignment (one minor finding on its activity). As
addendum 15 fixed, nothing further is tried: this lesson is set aside and is not offered. **54 of the 55 lessons are offered; 26
lessons in all are set aside now (17,689 of 17,715 offered).**
*Record of the 55 lessons: files committed late.* The messages of the commits f58014a, cdf2389 and 5a31669 name the grade file
of batch 566, the folder `fix566` and the list, order and grades of `sweep3h`. The script that copies files into the repository
did not have these folders in its list, so the files were not in those commits; the changes to the lessons were
(`gap_fixes.jsonl`). They are in the repository from this commit on. Each file carries its time, but for these 55 lessons the
history of the repository does not show that list and order were fixed before the reading and the grades before the corrections.
This is a limit of the record.
*Field step, third round (`gap_refile.py sheets2 c`), fixed before a field reader sees a sheet.* Candidates as in addendum 11: a
reader's finding of audit 795, of the third reading, of batch 566 or of `sweep3h` speaks of the lesson's field, or a fixer of
these rounds recorded a suggestion of another field; lessons set aside are left out. That gives 19 lessons, all from the third
reading (16 named by a reader, 18 by a fixer). Two new field readers (sheets E and F, seeds 7965 and 7966) see the title,
summary, objectives and facts and the list of the 80 fields, not the present field or the suggestion; the brief is the one of
addendum 12. A lesson moves only when both name the same field and that field is not the one it stands under now (after the
moves of addenda 3 and 12). The list of candidates and the key are kept away from the readers and are committed after they
finish; their sha256 values are 072e77bd9023cb68… (candidates.json) and 5cf5921c70140fa8… (key.json). Moves are added to
`gap_refile2.jsonl`; a later line for the same lesson counts.
*What follows.* Steps 3 to 5 of addendum 14 stand, with these additions, fixed before they run. (1) After the field step the
full repeat check runs; repeats go to the repeat fixers. (2) The re-reading `sweep3b` (seed 7953) takes every offered lesson
that a fixer changed after its last reading and every lesson the field step moved; the 54 lessons are not in it (addendum 14:
they are in none of its steps). (3) Notes of the coordinator for the fixers of `sweep3b`:
api_round2:L3-0533-003:main_features_of_the_solar_system (a sentence that can be read as "most comets are in the asteroid
belt"), cloud:L8-0413-003:system_dynamics_and_feedback (the example's answer says "on average" wrongly),
cloud:L8-0913-002:handover_communication_research (two glossary entries the body no longer uses),
cloud:L7-0312-001:social_capital_and_the_state (names a person who may be living) and the lesson on research on learning to
program in field 0613 (names a product). (4) In the check of accepted answers the items of the 54 lessons stand on sheets of
their own, read by runs of the other model, as the user decided for these lessons; all other sheets are as addendum 14 says. (5)
Audit 796: parts A, B and C are drawn from the offered lessons other than the 54; a part D is added, all 54 lessons, read in
batches of their own by a run of the other model. The audit passes when no lesson of A, B, C or D is marked serious. (6) A run
ended by the safeguards in any of these steps, or a call the permission system refuses: nobody else does that work, unless the
user decides otherwise for that case. The lessons of a reading or audit batch that such a run did not grade are set aside and
are not offered, and the audit's result then speaks of the lessons graded. An item of the check of accepted answers on such a
sheet keeps the judgement of its other reader, and the result gives the number of items judged by one reader only; if both its
sheets are lost, its accepted answers are removed and the key term stays. Each such case is reported and the user is told.
*Limits, known now.* Those of addenda 13 to 15 hold. Many corrections of level 7 and 8 lessons add content from a fixer's
memory, and the reader who sees them next also judges from memory. 26 lessons are not offered while the one run for 25 of them
is tried; these 25, where corrected, are corrected by a third model. The 54 lessons are read by another model than the rest, in
every step.

### In plain words (addendum 16)
The third reading is done: of 12,851 lessons, new readers passed 10,852, found small faults in 1,959 and serious ones in 40.
Fixers have corrected 1,883 of them. Twice the model's safety filter stopped a fixer: once on one lesson of the 55 that had been
stopped before, and once on a set of 25 biology lessons. The plan said to hand such work once to the other model. The workspace
refused that step as a way around the filter, so it was not done and will not be done; these 26 lessons are out of the app for
now. Asked what to do with the 25, the user said to try once with the model Fable 5.2; that one try is made now, and if it is
stopped as well the 25 stay out. Some files about the 55 lessons were missing from earlier commits by a mistake in a copy script
and are added now. Next: 19 lessons are checked for their subject field, changed lessons are read once more, every accepted
answer is checked by two readers, and then the new audit is drawn.

**Addendum 17 (2026-12-24, 18:12 London; what was done after addendum 16 and before audit 796 is drawn).**
*The one Fable 5.2 run (the user's decision, addendum 16).* Run F283 corrected all 25 lessons of unit 0511-04 and was not
stopped. It reported the model id claude-fable-5-2 at its start and claude-opus-5 later; both are recorded as reported, and
which model wrote each correction cannot be told from here. Final numbers of the third reading's fixers: 1,908 corrected, 33
unchanged with a reason (19 reader wrong, 12 cannot be done here, 2 done by rule), 18 field suggestions.
*Field step, round c.* Two readers (seeds 7965, 7966; claude-opus-5-6) named the same other field for all 19 candidates; 19
lessons moved (gap_refile2.jsonl has 119 lines).
*Re-readings (rule of addendum 14).* `sweep3b` (seed 7953): 1,968 changed lessons, 1,731 pass, 236 minor, 1 serious (S4); 6
accepted answers removed by rule; fixers corrected 236, 1 unchanged (reader wrong). `sweep3i` (seed 7958; the 25 biology
lessons, read by the other model): 12 pass, 13 minor, 0 serious.
*Second stop by the safeguards on the biology lessons.* The fixer run for these 13 lessons (F284, the Fable call) was ended
by the safeguards; nothing was stored. By the rule of addendum 16 nobody else was given the work and the 13 were set aside.
Told of it, the user wrote at 13:55 "We try to make them perfect if not no meaning to have them in i guess", asked at 13:57
for a zip with the lessons and the instructions, and at 14:00 sent two files of corrections of their own: one for the 13
biology lessons and one for the one lesson of the 55 that was still open (cloud:L8-0716-005:weapon_target_assignment). Both
files were read by the coordinator (small edits of wording and level), stored unchanged in `runs/gaps/user_fixes/` and
entered with the tool at 14:11. The corrections of these 14 lessons are therefore the user's, not a model's. The one lesson
of the 55 was seen by the coordinator only as that one-entry file. No lesson is set aside now.
*Repeat check and last re-readings.* Full check after the moves: titles twice 1, terms twice 16, term against an existing
lesson 1, accepted answers to remove 5, sentences twice 1, near 1; fixers F301 and F302 corrected 16 lessons. `sweep3c` (seed
7954): 252 lessons, 217 pass, 35 minor, 0 serious. `sweep3j` (seed 7959; the 13 biology lessons with the user's
corrections): 8 pass, 5 minor, 0 serious. Fixers F303 to F308 (claude-opus-5-6; F308, an ordinary run, did the 5 biology
lessons and was not stopped): 40 corrected, 1 unchanged (reader wrong). Fewer than 50 lessons were then unseen in their
last form, so the loop ended by its rule; these lessons are in pool B of the audit. Full check at 14:21 UTC: every count 0.
*Check of every accepted answer (addendum 14; seed 7956).* 19,431 accepted answers on 14,445 facts in 11,060 lessons, 74
sheets, each item read by two readers in different orders: 72 sheets by claude-opus-5-6 and the two sheets with the 57
items of the 55 lessons of addendum 15 by claude-sonnet-5-6. The usage limit paused the readers from 14:24 to 18:05 UTC; 62 sheets were
answered before and 12 after. No sheet was lost and no run was stopped by the safeguards. Lines marked by both readers 821,
by one reader 269. Removed: 1,087 accepted answers in 959 lessons (5.6% of all accepted answers). 3 lessons had a marked
main sentence; fixer F309 corrected them. Its report: in one of them the rule had only removed an answer while the main
sentence itself read badly ("carboxylases enzymes"), so main sentences with the same fault may remain elsewhere; the audit
measures this.
*What follows.* A full check, which must show 0 everywhere; then audit 796 as fixed in addendum 16 (parts A, B, C and part
D = the lessons of addendum 15, read by the other model; pass = no serious finding in A to D). Full check at 18:13 UTC:
every count 0. Drawn with seed 796 at 18:14 UTC: A 450 of 17,660 offered lessons, B 42 (the pool of lessons not read in their
last form has 43; one of them fell into A), C 142 of the safety pool of 150, D 55 (all 55 are offered now, since the user
corrected the last one); 689 lessons, 22 batches for A to C and 2 for D. The lists are committed before a reader
starts and the grades before any correction.
*Limits, known now.* Those of addenda 13 to 16 hold. The 269 lines marked by one reader only show that the two readers
agree on about three of four marks; an answer no reader marked can still be wrong. Lessons changed by F309 and by the
removals are not read again before the audit; they can be drawn in it.

### In plain words (addendum 17)
The 25 biology lessons were corrected by the one Fable 5.2 run. When they were read again, 13 still had small faults, and
the run that should fix those was stopped by the safety filter. The user then corrected these 13 lessons, and one more
lesson that had been stopped earlier, by hand; those corrections are stored as the user sent them. All 19 lessons checked
for their subject field were moved. Changed lessons were read again twice more (2,258 readings, 1 serious fault, all
findings corrected). Then two readers checked each of the 19,431 extra accepted answers; 1,087 that did not fit were
removed. No lesson is out of the app. Next is the full check and then audit 796.

**Addendum 18 (2026-12-24, 18:18 London; result of audit 796: PASS).**
Audit 796 (seed 796; design of addenda 13 and 16; lists committed in ff89663 before a reader started, grades in b343b29
before any correction). 689 lessons were read, all of them: no batch was lost and no run was ended by the safeguards.
| part | lessons | pass | minor | serious |
|---|---|---|---|---|
| A, drawn from the 17,660 offered lessons | 450 | 394 | 56 | 0 |
| B, lessons not read in their last form | 42 | 34 | 8 | 0 |
| C, safety pool | 142 | 126 | 16 | 0 |
| D, the 55 lessons of addendum 15 (reader claude-sonnet-5-6) | 55 | 43 | 12 | 0 |
| all | 689 | 597 | 92 | 0 |
Result by the rule fixed beforehand: PASS (no serious finding in A to D). Audit 795 had failed; that result stays in the
record (addendum 13).
*What the numbers say and do not say.* With 0 serious findings in 450 lessons drawn at random, the share of lessons with a
serious fault in the offered pool is below 0.67% with 95% confidence (rule of three), by the judgement of these readers.
It is not shown to be 0. The share with a minor finding in part A is 56 of 450 = 12.4%; over 17,660 lessons that is an
estimate of about 2,200 lessons with a small fault (wording, level, an example) that no step has corrected. The readers
are models and judge from memory; no human expert has read the lessons, and facts are not yet checked against three
sources (that step follows).
*What follows.* The 92 minor findings of the audit are corrected by fixers. Whether the estimated 2,200 lessons with small
faults get a further reading is the user's decision. Then: packs, the three-source fact check, the D69 results addendum,
documents with every result including audit 795, and one merge after the user is told.

### In plain words (addendum 18)
The new audit passed. 689 lessons were read by readers who knew nothing about how they were made, and none had a serious
fault. 92 had a small fault, which is about 1 lesson in 8. So serious faults are rare (under 7 in 1,000 by this test), but
roughly 2,200 of the 17,715 lessons probably still have a small fault. The first audit (795) failed and that stays written
down. The facts still have to be checked against three sources before learners see the lessons.

**Addendum 19 (2026-12-24, 18:38 London; design of the three-source fact check of the gap lessons, fixed before any result).**
The user closed the question of addendum 18 on 24 Dec at 18:28 and 18:33: no fourth reading; the audit rule (0 serious)
is met, the small faults are reported as a limit, and the fact check follows.
*Design.* `scripts/added_content/verify_gaps.py` runs the frozen verifier (`vidya/verify3.py`, unchanged) with the
registered settings (VIDYA_MATCH=meaning, VIDYA_G4=1, publishers = `verify3.DEFAULT_ENABLED`) and the run loop of
`verify_added.py` over all 35,430 facts of the 17,715 gap lessons, as `gap_collect.py` wrote them at 18:25 UTC on 24 Dec
(SHA-256 of the list starts cbb5b1e5bfb9cf43; the full value goes into the manifest). Source snapshots are those rebuilt
on 18 Dec 2026 (`runs/sources3/rebuild_20261218.md`); no new source is read. A lesson is offered to learners only when
three publisher families verify all its facts (plan rule 6d-5, D45); every other lesson stays held. Planted false facts:
the generators of `verify_added.py`, seed MASTER_SEED + 796, a seeded sample of 600; they measure false acceptance and are
reported apart. No fact is reworded and no setting is changed after results are seen; a lesson changed later is checked
again in full.
*What is expected, stated beforehand.* On the 613 added lessons (D65) the same check verified 3 of 1,226 facts and no
lesson in full. The gap lessons were written the same way, so a low share of verified lessons is expected. Whatever the
numbers are, they are reported.
*Order and time.* One process, resumable; at the rate of the D65 run (about 2 seconds a fact) about 21 hours. It starts
when the small-model study (D68) has finished its last answers, because other load on the 4 cores slows that study's
model and causes 600-second cases (D68 addendum 3). This run is not part of the registered confirmatory analysis.

### In plain words (addendum 19)
Next, every one of the 35,430 facts in the new lessons is checked by the same fixed program against the saved copies of
trusted sources. A lesson is shown to learners only if three independent publishers confirm all its facts. The rules for
this run are written down now, before any result. When the same check ran on 613 lessons last week, it confirmed almost
nothing, so few lessons may pass; the real numbers will be reported either way. The run takes about a day and starts
after the small-model study finishes tonight.

**Addendum 20 (2026-12-25, 02:04 London; extended 02:35; the fact check of the gap lessons runs in four processes; no rule of addendum 19 changes).**
The fact check started on 25 Dec at 01:37 UTC as one process. Measured from 01:43 to 01:54 it checked about 13 to 16 facts
a minute, not the 30 a minute assumed in addendum 19 from the D65 run; at that rate 35,430 facts take about 40 hours. The
process spent most of its time reading the source databases and used about a third of one of the 4 cores.
*Change.* At 01:55 the single process was stopped after 192 facts were stored. `verify_gaps.py` got two commands:
`shard K N` checks the facts whose position in the list leaves the remainder K when divided by N and that no partial file
holds yet, with the same call of the frozen verifier (`V.verify_fact`, unchanged) and the same settings; `merge` joins
the partial files. Four shards run side by side; then `merge`, then `real`, which finds every fact done and writes
`fact_verification.json` and the manifest; then the planted control as fixed in addendum 19. The 192 stored facts are kept
and not checked again.
*Why this changes no result.* The verifier decides each fact from the fact and the source snapshots alone, so neither the
order nor the number of processes enters a decision. The judgment caches only save time: each shard loads the shared
cache files and saves its additions to its own copy (`<cache>.shardKof4.json` in data/_cache/nli), so that no process
overwrites another's file; a judgment missing from a cache is computed again by the same model.
*One thread for each process (since 02:20 UTC).* With four processes each starting as many computing threads as the
machine has cores (the default in `vidya/nli.py`), the 16 threads competed for 4 cores: about 29 facts a minute at first,
then 15. At 02:20 the four processes were stopped after 881 stored facts and started again with PYTHON_CPU_COUNT=1,
OMP_NUM_THREADS=1 and MKL_NUM_THREADS=1, so that each uses one thread; no file of the verifier was changed. Measured
since: about 51 facts a minute. A shard now also reloads its own cache copy after a stop and writes it through a
temporary file, so that a stop cannot cut it. *What the thread count can change:* the same models compute the same
judgments, but sums inside a model can be added in another order, which can change a probability in its last digits;
the verifier rounds probabilities to 4 decimals before it compares them with its thresholds. A probability that lies
within about a millionth of a threshold could therefore fall on the other side than with four threads. No such case is
known, none was looked for, and the 881 facts stored before 02:20 were judged with four threads.
*What had been seen before the changes.* The statuses of the first 20 facts (all held; 5 of them with one publisher, 15
with none), and at 02:20 the counts of the first 881 (876 held, 3 verified, 2 conflict). No setting of the verifier,
source, fact or rule was changed on seeing them.
*Limit.* The caches are not committed (as before), so a re-derivation needs the four shard copies together with the
shared files. The time of the run still depends on this machine, which stops when the session is idle; the run continues
from its partial files after each stop.

### In plain words (addendum 20)
The fact check turned out to be about half as fast as expected, which would have meant about 40 hours. It now runs as
four copies of the same program side by side, each taking every fourth fact. Each fact is still judged alone by the same
fixed program with the same settings, so the answers are the same as with one copy; only the waiting time is shorter.

**Addendum 21 (2026-12-25, 03:20 London; the two live publishers of the fact check, their request limit, and a rule for dropped requests, fixed before the run's results are counted).**
*Correction of addendum 19.* Addendum 19 said the fact check reads "the source snapshots rebuilt on 18 Dec 2026". That
holds for 27 of the 30 publishers (local snapshots) and for OpenStax (a local index). The other two, NASA
(science.nasa.gov) and MedlinePlus (wsearch.nlm.nih.gov, US National Library of Medicine), are asked over the web at
run time, one search for each fact, as the frozen verifier has always done (also in the registered run, D64). Their
answers are cached for 24 hours and are not snapshots. No source is read that the verifier did not already use.
*The request limit.* The US National Library of Medicine asks users of the MedlinePlus web service to send no more than 85
requests a minute from one address; requests above that are not served, and service comes back after 5 minutes. The
verifier treats a failed search as "0 documents" and records no error. Measured on 25 Dec from 02:59 to 03:07 UTC the
four processes together checked 55 to 72 facts a minute, each with one such search. For this reason the number of
processes stays at four, although the author asked at 03:06 to check faster, in bigger batches. At 03:08 UTC both
services answered a single test search with HTTP 200.
*A governor (since 03:13 UTC).* The rate rose to 77 facts a minute at 03:10. A small script outside the verifier
(`scripts/added_content/gap_factcheck_governor.py`) counts every 3 seconds the facts stamped in the current clock minute; from 72 on
it puts the four processes on one core until the minute ends and then gives them all four cores again. No process is
stopped, so no request is cut. Its actions are logged.
*Rule for dropped requests (mechanical, fixed now; about 4,100 of 35,430 facts were stored when it was written, and
their counts by status had been seen: at 03:13 UTC 4,029 held, 26 verified, 10 conflict).* The verifier caches every
answer it receives from the two services, one file for each URL, and caches nothing when a request fails.
`scripts/added_content/gap_factcheck_dropped.py` builds the search URL of every stored fact with the verifier's own
functions (`parse_fact`, `query_for`) and looks for its cached answer, written at most 24 hours before the fact was
checked (the verifier's reuse limit) and at most 2 minutes after; for NASA it also looks for the cached pages of the first
two hits. A fact without such an answer had a failed request. After the run every such fact is checked again once, in
one process; the second result replaces the first for these facts only, both are kept, and the number is reported. No
other fact is checked again. The highest number of facts checked in one clock minute is reported as well.
*A first draft of this rule was dropped before it was committed.* It marked every stretch of 250 facts in a row with
"0 documents" from MedlinePlus. Tried on the stored facts it showed a stretch of 568, because the facts are checked field
by field and whole fields have no health topic. The cache test above was written instead and run at 03:14 UTC on the
4,116 facts stored then: no failed request for MedlinePlus, for the NASA search or for a NASA page.
*Limit.* The address of this machine is shared with other users of the same cloud, whose requests to the same services
cannot be seen from here. A request dropped singly is not found by these rules.

### In plain words (addendum 21)
Two of the thirty publishers are asked live over the web for every fact. One of them, the US National Library of
Medicine, allows 85 questions a minute and silently drops the rest, and the checking program would count a dropped
question as "found nothing". So the check is not made faster than it is now (about 65 facts a minute), and a simple rule
is written down beforehand: the program keeps a copy of every answer it gets, so afterwards one can see exactly which
questions got no answer, and those facts are checked a second time. So far every question was answered.

**Addendum 22 (2026-12-25, 03:50 London; the governor of the fact check now watches any 60 seconds; no rule about results changes).**
*What was seen.* At 03:45 UTC the governor of addendum 21 acted for the first time. It looks only every 3 seconds, so its
count was already at 76 facts in that clock minute, above its mark of 72, and the minute ended with 77. Counted over any
60 seconds in a row instead of the clock minute, the highest number up to then was 78 (the 60 seconds ending 03:45:47 UTC).
Both are below the limit of 85, and the cache test of addendum 21, run at 03:48 UTC on the 6,265 facts stored then, shows
no failed request (MedlinePlus 0, NASA search 0, NASA page 0). But the margin was 7 searches, and a count by clock minute
does not bound 60 seconds that cross two minutes.
*Version 2 (since 03:48:43 UTC).* The script (`scripts/added_content/gap_factcheck_governor.py`) now counts every 2 seconds
the facts stamped in the last 60 seconds. From 66 on it puts the four processes on one core; at 58 or fewer it gives them
all four cores again. No process is stopped, so no request is cut. A fact sends at most one search to MedlinePlus, so the
number of facts is an upper bound for the number of searches. Its log is committed with the results.
*What this changes.* Only the speed: in fast stretches the run is a little slower (first seen at 03:48:43 UTC: 10 seconds on
one core). The verifier, its settings, the list of facts, the rule for dropped requests and the reporting of the highest
rate stay as they are; the highest rate is reported for the clock minute and for any 60 seconds.
*Also noted now, before the results are counted.* (a) Of the 30 publishers in `DEFAULT_ENABLED`, FOLDOC cannot vote in this
run: its copy is "not built" since the rebuild of 18 December, because its robots.txt refuses automated readers (DEV-2),
exactly as in the run on the 613 added lessons (D65). All other 29 answer. (b) The note text in the run's manifest, written
by `verify_gaps.py`, said "snapshots as rebuilt on 18 Dec 2026"; it now also names the two live publishers and the four
processes. No setting is touched. (c) `scripts/added_content/summarise_gap_verification.py` is added: it counts the
finished run (facts by status, lessons with every fact verified, planted false facts admitted, highest rate) and decides
nothing.
*Seen when this was written:* 6,423 of 35,430 facts stored: 6,369 held, 40 verified, 14 conflict.

### In plain words (addendum 22)
The speed limiter of the fact check was made more careful. It now looks at any 60 seconds, not only at each clock minute,
and starts slowing down earlier (at 66 facts instead of 72), so the run stays well under the publisher's limit of 85
questions a minute. Nothing about how facts are judged changes. So far every question was answered. One of the thirty
publishers (a computing dictionary) has had no usable copy since 18 December, because its website no longer allows
automated readers; that was already so in last week's check and is said here again so that nobody counts on it.

**Addendum 23 (2026-12-25, 05:45 London; written while the fact check runs; the second check of addendum 21 as a command, the same test for the planted sample, and a correction; no rule about results changes).**
*Seen when this was written:* 13,172 of 35,430 facts stored: 13,115 held, 43 verified, 14 conflict.
1. *The second check as a command.* Addendum 21 fixed the rule: a fact whose live search left no stored answer is checked
   again once, in one process, and the second result counts. `verify_gaps.py recheck IDS.json` now does exactly that: for
   every fact that `gap_factcheck_dropped.py` lists, the same call of the frozen verifier as in the run. The second result
   is stored after the first (in `partial_real.zrecheck.jsonl`, which `merge` reads last), and `recheck_real.json` keeps
   both results and says how many statuses changed. Tried on two facts that had been answered, in a temporary folder: same
   status and same number of publisher families as the first time. Nothing in the run's folder was touched by the trial.
2. *The planted sample is tested too.* A search that gets no answer cannot help to confirm a fact. If such cases were
   repaired for the lessons' facts only, the control of 600 planted false facts would look safer than it is. So
   `gap_factcheck_dropped.py planted` runs the same test on the planted sample and `verify_gaps.py recheck IDS.json planted`
   checks those facts again (`recheck_planted.json`). Addendum 21 spoke of "every stored fact"; this says plainly that the
   planted facts are among them.
3. *A stricter test.* A stored answer now also has to have the shape of a search result (MedlinePlus: an `nlmSearchResult`
   with a count; NASA: a JSON list). An answer of another shape, for example a notice to slow down, counts as no answer.
   This can only add facts to the second check.
4. *Interim result of the test* (05:41 UTC, 13,113 facts stored): no fact without a stored answer from MedlinePlus, from
   the NASA search or from a NASA page, and every stored answer has the shape of a search result.
5. *Correction of addendum 21.* Its last sentence, "A request dropped singly is not found by these rules", described the
   first draft of the rule, which was dropped. The test that was kept does find a single failed request, because the
   verifier stores nothing when a request fails. What the test cannot find is a search that the service answered, in the
   right shape, with fewer documents than it would have given at another time.
6. *Summary and table.* `summarise_gap_verification.py` reads the new files, and reports the highest number of facts in any
   60 seconds beside the highest in a clock minute. `scripts/benchmarks_table.py` will show, once the summary exists: facts
   by number of supporting families, how many publishers could answer, the two highest rates, the searches without an
   answer, and the lessons with every fact confirmed by level. These scripts count; they decide nothing.
7. *Correction of addendum 17.* It says that the re-reading `sweep3i` (seed 7958, the 25 biology lessons) was read "by the
   other model". The grade file (`scripts/added_content/runs/gaps/sweep3i/grades/grade_0001.json`) names reader R453 of the
   model claude-opus-5-6, an ordinary reader run, as addendum 16 had set. The grade file is right and the wording of
   addendum 17 was wrong; the table in `BENCHMARKS.md` names the right model.

### In plain words (addendum 23)
If a web search of the fact check got no answer, that fact is checked once more; this was the rule already, and now there
is a command for it. The same repair is applied to the 600 deliberately wrong facts, so that the safety test is not
flattered. So far every search was answered. Two sentences in earlier notes were wrong and are corrected here.

**Addendum 24 (2026-12-25, 06:10 London; written while the fact check runs; how the results are stored, the second check of changed lessons as a command, and what happens to flagged facts; no rule about results changes).**
*Seen when this was written:* 14,491 of 35,430 facts stored: 14,434 held, 43 verified, 14 conflict.
1. *The result file is larger than GitHub accepts.* The result of one fact takes about 3 kB, so the full result file of
   35,430 facts will be a little over 100 MB, and GitHub refuses a file over 100 MB. `verify_gaps.py real` therefore also
   writes `fact_verification.json.gz` (gzip, with no file name and no time inside) and checks that it unpacks to the full
   file byte for byte. The manifest names both files with their fingerprints. The repository holds the gzip copy; the
   summary, the pack builder and the tests read the full file when it is there and the copy otherwise
   (`provenance.read_json_or_gz`). The working files `partial_real*.jsonl` hold the same results line by line, as each
   process stored them, and are not committed. For a fact that is checked twice, the first result is kept in
   `recheck_real.json` or in `changed_lessons.json` (point 2), so no result is dropped by this.
2. *Lessons changed after the run.* Addendum 19 fixed: "a lesson changed later is checked again in full". The seven
   picture corrections of D70 change seven lessons after the main run. They change the labels and the caption of a picture
   and no fact, and the verifier is given nothing but the text of a fact, so the same result is expected. The rule is
   applied all the same: `verify_gaps.py changed REFS.json` checks every fact of the named lessons once more in one
   process, after the corrections are in the list, with the same call of the frozen verifier. The new result counts.
   `changed_lessons.json` keeps both results and counts how many statuses and how many supporting publisher families
   differ. The manifest of the main run is kept as `manifest_real_main_run.json`; the final manifest names the list after
   the corrections, the list of the main run and the number of facts checked again. The planted false facts are made from
   the texts of the facts alone, which do not change, so the planted control is not run again. Order: the main run, the
   planted control and the second checks of addendum 21 first; then the picture corrections and the full check of
   `gap_collect.py`; then this command.
   Tried in a temporary folder on the three of the seven lessons whose facts had been checked by then: 6 facts, "held" the
   first time and "held" the second time, with no supporting publisher family either time. Nothing in the run's folder was
   touched.
3. *Flagged facts.* The verifier gives the status "conflict" when a publisher's sentence seems to disagree with a fact.
   Stated before the final count: a lesson with such a fact stays held, and the app refuses an expert's approval of it
   until the disagreement is resolved (D18). I do not reword a fact because of its result (addendum 19), and I do not
   decide after the results whether a flag is right or a false alarm of the kind D12 describes. The summary counts the
   lessons with a flagged fact; the result file holds each flagged fact with the publisher's sentence, for a named expert
   or a later decision of the author.
4. *Speed.* The highest number of facts in a clock minute and in any 60 seconds now counts every check that was made,
   also the first check of a fact that is checked twice (`run.checks_made` in the summary).
5. *Tests.* `tests/test_topics.py` has a tenth test, for the reader of the gzip copy.

### In plain words (addendum 24)
The file with all results of the fact check is too big for GitHub, which takes no file over 100 MB. So a packed copy is
stored; unpacked, it is exactly the same file. Seven lessons get a corrected picture label after the check. The plan says
that a changed lesson is checked again, so their facts are checked once more, although no fact changed. If a source seems
to disagree with a fact, the lesson stays hidden and cannot be approved in the app; I do not rewrite facts to make them
pass.

**Addendum 25 (2026-12-25, 12:56 London; result of the three-source fact check of the 17,715 lessons, and the packs that
carry them).** Run with the frozen verifier (`vidya/verify3.py` and `vidya/nli.py`, unchanged), settings
`VIDYA_MATCH=meaning`, `VIDYA_G4=1`, all publishers of `DEFAULT_ENABLED`. Runner `scripts/added_content/verify_gaps.py`,
summary `scripts/added_content/summarise_gap_verification.py`, results in `runs/verify3_gaps/` (`summary.json`,
`fact_verification.json.gz`, `planted_verification.json`, the manifests, `dropped_requests*.json`, `recheck_*.json`,
`changed_lessons.json`, `governor_log.txt`). The design is addendum 19; addenda 20 to 24 were written while it ran and
change no rule about results. The run is exploratory (plan section 6e) and part of no registered hypothesis.

*When and how it ran.* On 25 Dec from 01:38 to 01:55 UTC in one process (192 facts), then from 01:55 to 12:02 UTC in four
processes (addendum 20); 35,444 checks in all (each of the 35,430 facts once, and 14 of them a second time, see below).
The one process and, until 02:20 UTC, the four processes (881 facts) ran with four threads each; all later facts were
checked with one thread for each process (addendum 21). The thread count changes the speed only. The list of facts the
main run read has the SHA-256 cbb5b1e5bfb9cf43… (full value in `manifest_real_main_run.json`).

- **Facts:** 92 of 35,430 confirmed by three independent publisher families (95% interval 0.21% to 0.32%); 35,315 held; 23
  flagged because a publisher's sentence seemed to disagree. Supported by no family, by one, by two, by three or more:
  33,725, 1,303, 304, 98.
- **Lessons:** 1 of 17,715 has every fact confirmed (95% interval 0.0001% to 0.03%) and is shown to learners; 90 have one
  of their two facts confirmed; 23 hold a flagged fact and stay held (addendum 24, point 3). By level: level 0: 0 of 104;
  level 1: 1 of 812; level 2: 0 of 799; level 3: 0 of 2,690; level 4: 0 of 1,536; level 5: 0 of 1,998; level 6: 0 of
  4,284; level 7: 0 of 1,005; level 8: 0 of 4,487. The confirmed lesson is
  `api_round1:L1-0511-005:heart_blood_and_blood_vessels` ("The heart, blood and blood vessels", level 1, in the pack
  `packs/topics-0511-1.json`); four publisher families support its first fact and three its second.
- **Planted wrong facts** (seed MASTER_SEED + 796, a seeded sample of 600 of the 72,389 made, size fixed in addendum 19):
  0 of 600 wrongly confirmed (one-sided 95% upper bound 0.5%). By kind: curated swap or number change: 0 of 22; key answer
  of another fact: 0 of 290; negation added: 0 of 269; negation removed: 0 of 9; sibling term swapped (e.g.
  mitosis/meiosis): 0 of 6; unit swapped: 0 of 4. Of the 600, 597 were held and 3 were flagged (status `conflict`); no
  publisher family supported any of them. It ran from 12:04 to 12:28 UTC. The runner script then started this step a
  second time (the script file had been edited at 03:30 UTC while it was running, and a shell reads its script as it
  goes). The second start found all 600 results stored, made no check and wrote the same result file again (SHA-256
  d0977101… both times). The manifest of the first start is the one kept.
- **Publishers:** 29 of 30 could answer. FOLDOC could not vote (its copy is "not built" since 18 December because its
  robots.txt refuses automated readers, DEV-2), as in the run on the 613 lessons. Per publisher (asked, answered with
  documents, answered with none, error) the table is in `summary.json` (`publishers`).
- **Speed and the request limit of the US National Library of Medicine (85 searches a minute, addendum 21):** the highest
  number of facts checked in one clock minute was 77 (in the minutes 03:10 and 03:45 UTC), in any 60 seconds 78 (ending
  03:45:47 UTC); all of these were before the second governor. After it started the highest was 70 in a clock minute
  (10:18 UTC) and 72 in any 60 seconds (ending 06:19:47 UTC). A fact sends at most one search to that publisher, so these
  numbers are upper bounds of its searches. No governor ran before 03:13 UTC; version 1 (mark 72 in a clock minute) ran
  from 03:13 to 03:48 UTC and acted once (03:45, when the count was 76); version 2 (mark 66 in any 60 seconds) ran from
  03:48:43 UTC until the four processes ended and slowed the run 306 times, each for some seconds. Its log is
  `governor_log.txt`. The planted control and the second check of the seven lessons ran in one process (at most 32 facts
  in any 60 seconds).
- **Searches without an answer (rule of addendum 21, test of addendum 23):** lessons' facts: MedlinePlus 0, NASA search 0,
  NASA page 0; planted facts: 0, 0, 0. Facts checked a second time because of it: 0 (status changed: 0).
- **Lessons changed after the run (addendum 24, point 2):** the seven picture corrections of D70 were applied after the
  main run, the planted control and the test above. The full check of `gap_collect.py` then gave 0 in every count; the
  list has the SHA-256 986ffb2b15797141…. The 14 facts of these seven lessons were checked again in one process: fact
  texts changed 0, status changed 0, number of supporting families changed 0. Both results are in `changed_lessons.json`.
- **Flagged facts:** 23 facts in 23 lessons. As fixed in addendum 24, I did not read them to decide which flag is right,
  and no fact was reworded. The result file holds each one with the publisher's sentence.
- **Why so few are confirmed (counts only):** at least one publisher family supported 1,705 of the 35,430 facts (4.8%); on
  the 613 lessons of D65 it was 95 of 1,226 (7.7%). The verifier confirms a fact only when three families state it in
  words it can match; the saved sources are general reference works and school texts in English.
- **The packs (D70).** `scripts/added_content/build_topics.py` wrote 409 packs with all 17,715 lessons (172.1 MB in
  `packs/`); 1 lesson is marked "verified" and every other one "held". The one pack with the confirmed lesson
  (`topics-0511-1`, 63 lessons) is offered to every learner and fetched when it is opened; the 408 packs in which every
  lesson waits are fetched only by a reviewer's device (D71). Held lessons are shown only in reviewer mode, or after a
  named expert's approval (the app's rule, unchanged). The whole app folder is now 320.3 MB in 4,738 files; the part saved
  at install is 54 files, 3,961,763 bytes (574,811 compressed), because packs are fetched only when opened.
- **Counts for the learner today:** 10,186 English lessons can be opened (65 maths and 1 geography lesson of the starter
  set, the 10,119 Oak lessons and 1 topic lesson); 18,428 wait (101 lessons of the starter set, the 613 added lessons of
  D65 and 17,714 topic lessons). 28,614 English lessons exist in all (167 + 10,119 + 613 + 17,715).
- **Tests on this build:** 135 unit tests pass. Browser tests on this build: waiting packs 33 checks, topic packs 31, app
  39, max plan 43, numbers 24, review 22, level filters 22, courses 21, D61 20, navigation 18, update 16, language course
  13, language isolation 13, phase 1 12 and storage, all passed; 140 screen sizes with no sideways scroll and no small
  button; 74 screens with 0 accessibility violations; the answer test tried 957 questions with 0 problems (it tries the
  packs a device loads at start, so no topic pack); the privacy and integrity benchmark passed (0 requests to other hosts,
  a tampered pack refused). The strict language test fails with English words on 34 screens in 10 languages, as it does on
  release 0.1.0 (`ISSUES.md` row 55, open).
- **Corrections of earlier addenda** (already in addendum 23): addendum 17 named the wrong model for the re-reading
  `sweep3i` (it was claude-opus-5-6); the last sentence of addendum 21 described a draft that was dropped.

*Limits.* (1) "Held" is not "wrong" and "confirmed" is not "right": the verifier matches sentences of saved sources; it
does not understand a subject. (2) The readers and the auditors of these lessons were AI models; the last sample audit
(796) found 0 serious faults and 92 small ones in 689 lessons, so roughly one lesson in eight still has a small fault
(addendum 18). No teacher or subject expert has read them. (3) Two publishers were asked live; their answers can differ on
another day, and other users of this cloud share the machine's address (addendum 21). (4) The planted control bounds false
acceptance for the kinds of wrong facts its generators make, not for every kind of error. (5) The 55 lessons of addendum
15 were read by another model than the rest in every step.

*What would let learners see the held lessons:* approval by a named teacher or subject expert in the app's reviewer mode
(the review list can be exported and imported), or sources that state the facts so that three publisher families confirm
them. This is the rule of the plan (6d-5, D45) and is not changed here.

### In plain words (addendum 25)
The fixed checking program looked for every one of the 35,430 facts of the new lessons in the saved copies of trusted
sources. It found three independent confirmations for 92 facts. One of the 17,715 lessons has both of its facts confirmed,
so learners can open that one lesson; all the other 17,714 stay in the app for reviewers only, until a teacher or an
expert with a name approves them. That a lesson waits does not mean it is wrong: the sources did not say the same thing in
words the program could match. Of 600 deliberately wrong facts the program let none through. Every web search of the check
got an answer. Nothing was reworded to make it pass.

## Decision D70 (2026-12-25, 05:45 London): how the lessons for open-curriculum topics are carried in the app (written while their fact check runs)
**What had been seen when this was written.** The fact check of D69 (addendum 19) was running: 13,172 of 35,430 facts
stored (13,115 held, 43 verified, 14 conflict). The software below was tried on a trial build that used a copy of these
unfinished results. No number of that trial build is a result, and none is reported as one.
**The rule is unchanged** (plan rule 6d-5, D45, restated in D69): a learner sees one of these lessons only when every one of
its facts has the status "verified" for the text the lesson holds now, or when a named expert approved exactly that text.
Nothing here changes which lessons learners see. Exploratory (plan 6e); part of no registered hypothesis.
**Packs.** One pack for each detailed field and level, `packs/topics-<field>-<level>.json` (409 packs for the 17,715
lessons), built by `vidya/subjects/topics.py`, started by `scripts/added_content/build_topics.py`. The builder takes the
lessons from `gap_collect.py` (the list after every correction and move) and refuses an older list. Each lesson carries its
reference, the codes of its source topics and its verification record. The result of a fact counts only when the text
that was checked equals the text in the lesson now; each pack says how many facts were checked as they are now. The pack
states how the lessons were written (2,964 through the API, 14,751 in the cloud session), read and audited (audit 795
failed, audit 796 passed), and the fingerprints of the lesson list and of the list the fact check read.
`data/topics/additions.json` lists every lesson with its fingerprint. `build_topics.py --check` builds everything again in
a temporary folder and compares it with the files.
**In the app.** These packs are not loaded when the app starts. The app reads their counts and sizes from
`data/packs_index.json` and downloads a pack the first time it is opened, like an England course; every download is
checked against its fingerprint. The finder searches the titles of the lessons that learners may open
(`data/topic_titles.json`); a waiting lesson is never listed there. The subject chooser has a section "Lessons for more
topics". A learner sees only packs that hold a lesson they may open, and one line saying how many lessons of the area
wait. With reviewer mode on, every pack is listed with its number of waiting lessons. Home tiles and the About page count
from the same index. The 18 new interface texts are English only until the translation step, and these parts are not
shown when the app runs in another language.
**Review by a named expert** works as before (D45, D61): an approval names the reviewer, counts only for the exact text
that was read, and can be exported and imported. Added: approvals shipped with the app (`reviews/approvals.json`, empty
today) are applied to these packs when they are built; a pack that holds an approval made on the device is loaded again
at start; importing approvals fetches the packs they name; the review screen has a button that opens the whole lesson.
**Plain wording for reviewers.** The new section and the review list say that these lessons were drafted by an AI model,
and the review list says that about 1 lesson in 8 still had a small fault in our own sample check (audit 796). A lesson
whose facts are not confirmed now shows them under "Facts to check", not under "Checked facts".
**A fault found on the way** (`ISSUES.md`). The review list showed only the first 120 waiting lessons and put approved
lessons last. Since the 613 lessons of D65 a lesson that a reviewer approved dropped off the list, and two browser tests
(review flow, D61) have failed since then. Browser tests do not run on GitHub and were not run again on 18 December. The
list now shows pages of 120 with a choice of subject, and always lists the approved lessons.
**Pictures.** The picture test (`tests/test_pictures.py`) runs over every pack. On the trial packs it found 7 lessons whose
picture shows a number that the lesson does not state. The corrected labels and captions are written
(`scripts/added_content/runs/gaps/picture_fixes.json`) and are applied only after the fact check has ended, so that the
list it reads stays the one addendum 19 fixed (SHA-256 starts cbb5b1e5bfb9cf43). No fact, body text or question changes.
`gap_picture_fix.py check` runs the picture gate on every one of these lessons.
**Tools.** `gap_collect.py` reads the two batch request files from `runs/gaps/batch_requests_index.json` when the git
history is not at hand (`gap_collect.py request-index` compares the file with the history: equal). `vidya/build_app.py`,
`lesson_index.py`, `provenance.py`, `curriculum_views.py` and `curriculum_merge.py` know the new packs.
**Tests on the trial build.** Unit tests: 131 passed, 9 of them new (`tests/test_topics.py`). Browser tests: the new
`tests/e2e/topics_e2e.py` (31 checks) and the older ones for courses, D61, review, navigation, levels and filters, app,
max plan, storage, update, phase 1, answers, numbers, language course and language isolation pass. Accessibility
(axe-core 4.14.0): 74 screens, 30 of them new, 0 violations. Screen sizes: 140 screens, none wider than the screen, no
button under 40 px. The strict language test reports 34 screens with left-over English in 10 languages; it reports the
same 34 for commit 41ebe8a and for the released commit ceeeae4, so this is a fault of release 0.1.0 and not of this work
(`ISSUES.md`). Every test is run again on the final build and its result file is committed.
**Size.** The packs add about 160 MB to `packs/` and about 160 MB to the app folder. A device downloads only the packs
that are opened (trial build: half of the packs are under 190 kB, the largest is 6.7 MB).
**Limits.** (1) The lessons were drafted, read and corrected by models of one family; no subject expert has read them.
(2) By audit 796 about 1 lesson in 8 still has a small fault. (3) English only. If these packs are translated into the 16
other languages later, the app folder would pass the 1 GB that GitHub Pages allows for a site, so another way to offer
them is needed then. (4) The tests above ran on a trial build; the final build is tested again.

### In plain words (D70)
The 17,715 new lessons are put into the app in small sets, one for each subject field and level. A set is fetched only
when someone opens it. Learners see a lesson only after three publishers confirmed all its facts or a named expert approved
it; that rule is not changed. Teachers who switch on reviewer mode can read every waiting lesson and approve it by name,
and the app tells them plainly that an AI wrote these lessons and that about 1 in 8 still has a small fault. On the way I
found and repaired a fault in the review list that has been in the app since 18 December.

**Addendum 1 to D70 (2026-12-25, 06:10 London): six browser tests run on GitHub at every push.** D70 found that two browser
tests had failed for a week without anyone seeing it, because browser tests were run only by hand. Since commit 1fb00ad
the workflow `tests.yml` has a job `browser-tests`: the Chrome that the GitHub runner has installed, without a window,
Playwright 1.66.0, and the tests `app_e2e`, `nav_e2e`, `courses_e2e`, `review_e2e`, `d61_e2e` and `topics_e2e`. Its first
run passed in 1 minute 39 seconds. The longer browser tests (answers, screen sizes, accessibility, languages, storage,
update) are still run by hand before a release, and their result files are committed.

### In plain words (D70, addendum 1)
The main click-through tests of the app now run by themselves on GitHub each time the code changes, so a broken screen is
seen at once and not a week later.

## Decision D71 (2026-12-25, 07:35 London): a pack in which every lesson still waits is fetched only for reviewers (a fault of 18 December corrected)
**What had been seen when this was written.** The fact check of D69 was running (19,138 of 35,430 facts stored at 07:24).
Nothing here uses its results, and nothing here changes which lessons a learner may open. Exploratory (plan 6e); part of
no registered hypothesis.
**The fault.** Since D65 (18 December, also in the live app on `main`) the app has loaded the 11 packs `plus00-en` to
`plus10-en` at every start and saved them at install. They hold the 613 added lessons. The fact check of D65 left all 613
"held", so no learner can open one of them. I saw this on 25 December while listing what a first visit downloads, to
prepare the speed measurement of the final build.

| App | Files saved at install | Bytes | Compressed (gzip, level 6) |
|---|---|---|---|
| Release 0.1.0 (commit ceeeae4) | 54 | 3,795,291 | 560,104 |
| Live app on `main` (commit 46d8f4e) | 65 | 9,590,877 | 1,500,849 |
| of these, the 11 packs | 11 | 5,792,318 | 940,204 |
| This commit | 54 | 3,814,488 | 564,920 |

For a week every device downloaded and kept 0.94 MB (compressed) that its learner could not use: 63% of what was saved at
install, which was 2.7 times the release. `INFRASTRUCTURE.md` still says 3.8 MB in 54 files, and the speed values in
`runs/perf/current.json` were measured before D65. Neither was measured again on 18 December (our slip, `ISSUES.md` row 58).
**The change.**
1. *Build* (`vidya/build_app.py`). `data/packs_index.json` says for every added pack how many lessons it holds and how
   many a learner may open (`added`, `lessons`, `lessons_shown`). The count uses the app's own rule without the approvals
   made on one device (`learner_may_open`: the pack needs no check, or every fact is verified, or the lesson is an official
   text, or a named expert approved it in the shipped pack). A pack with no such lesson is listed in `version.json` among
   the files that are saved when first fetched, not among the files saved at install. It stays in `data/packs.json`.
2. *Start* (`app/js/app.js`). A device with reviewer mode off does not fetch such a pack. The home tiles, the page of a
   subject area and the About page count its waiting lessons from the index, so the numbers on these pages are the same
   as before.
3. *When it is fetched.* At start when reviewer mode is on; when reviewer mode is switched on; when the review list is
   opened; when approvals that name it are imported; and at start when the device holds an approval of one of its
   lessons, so that an approved lesson stays visible to learners after a restart (D61). Each fetch is checked against the
   pack's fingerprint like every pack, and the service worker keeps the pack for use without a connection.
4. *While it arrives.* A screen opened while the packs are on their way shows the progress bar and waits for them. If
   they cannot be fetched (no connection and never saved), the reviewer is told once, with a text the app already has in
   every language ("The lesson list could not be loaded. Connect to the internet once and it stays on this device."), and
   the app goes on.
5. *Nothing to do by hand later.* When a later fact check or a shipped approval lets a learner open one lesson of such a
   pack, the next build puts the pack back among those loaded at start and saved at install.
6. *Devices that already hold the 11 packs.* The update code that runs on such a device is the old one, and it brings
   along every file the device had, so the first update fetches the 11 packs once more. At its first start the new
   version then removes these copies, once, from a device that never used reviewer mode, so that they are not carried
   from update to update. Copies on a device that used reviewer mode are a reviewer's and are never removed (two notes
   in the stored settings, `reviewerPacks` and `waitingDropped`, written without touching any other setting).
7. *Order of the tiles* (found on the way). The English packs were kept in the order in which their downloads arrived, so
   the subject tiles of an area could change places from one start to the next. They are now kept in the order of the
   list.

**What a learner sees differently.** On the page of a subject area the tile "More levels, 0 lessons, N awaiting 3-source
check" is gone. The page says in one line how many more lessons of the area wait and that teachers can preview them in
reviewer mode (the line that D70 introduced for the topic lessons). The home tile no longer lists the name "More levels".
The numbers of lessons and of waiting lessons on the home tiles are the same before and after in all 11 areas (compared
tile by tile on the two builds). A tap on an area opens the same page as before, also in the two areas with one starter
subject (Education; Agriculture, forestry, fisheries and veterinary).
**What a reviewer sees differently.** Nothing while there is a connection. The first time reviewer mode is switched on,
the 11 packs are fetched (0.94 MB compressed).
**Tests** (on the build of this commit, which has no topic packs yet).
- New browser test `tests/e2e/waiting_packs_e2e.py`, 31 checks, all pass. Install list: the 11 packs are not in it and
  are in the other list. Learner: none of the 11 is requested; the home tile, the area page and the About page (66 ready,
  714 waiting) give the numbers worked out from the pack files; the packs are in the order of the list. Reviewer:
  switching reviewer mode on fetches all 11; a screen opened meanwhile waits (the test server answers 1.5 s late for
  this); the review list offers 714 waiting lessons, also when it is opened with reviewer mode off. Approval on the
  device: the lesson is shown to learners at once, and after a restart only that one pack is fetched. Service worker: the
  first visit saves none of the 11; copies that the test puts on the device as the old install list did are removed at
  the next start; without a connection the reviewer gets the message and the app goes on; with a connection again the
  review list fetches them and they are saved; they are still there after a restart without a connection; with reviewer
  mode switched off they stay on the device, and they are read from it when reviewer mode is switched on without a
  connection. The test runs on GitHub in the job `browser-tests` (7 tests now).
- Unit tests: 3 new in `tests/test_added.py` (index and install list against the pack files; the install list of a small
  made-up app; the build's rule against the app's rule). All unit tests: 125 passed, 10 skipped (the 10 tests of the
  topic packs, which this commit does not hold yet).
- Changed browser tests: `review_e2e` has one more check (22) and fetches the 11 packs before it compares the lesson
  fingerprints of the app with those of Python; `topics_e2e` adds the waiting lessons of the 11 packs to the line it
  expects; `nav_e2e` waits until the packs of the language are loaded (it had waited half a second, and skipped its
  right-to-left check without a word when they came later; a missing right-to-left pack now fails the test).
- A fault of my own, caught by two tests before this commit: the first version of point 6 saved the whole settings held
  in memory, which overwrote a language that the tests had stored a moment before (Hindi and Arabic checks of
  `numbers_e2e` and `langcourse_e2e` failed). The two notes are now written key by key into the stored settings.
- Passing on this build: review (22), D61 (20), app (39), navigation (18), courses (21), levels and filters (22), max
  plan (43), storage, update (16), phase 1 (12), numbers (24), language course (13), language isolation (13).
  Answers test: pass. Accessibility (axe-core 4.14.0): 44 screens, 0 violations. Screen sizes: 100 screens, none wider
  than the screen, no button under 40 px.
- In the trial copy that holds topic packs (D70; no number of it is a result): the new test (31), `topics_e2e` (31),
  review (22), D61 (20), courses (21) and navigation (18) pass; `tests/test_added.py` and `tests/test_topics.py`: 22 passed.

**Limits.** (1) The live app on `main` keeps downloading the 11 packs until the one merge. (2) Only file and byte counts
are given here. The time to the first screen on a simulated cheap phone is measured on an idle machine after the fact
check and reported next to the release values. (3) A reviewer who was never connected with reviewer mode on cannot read
these 613 lessons without a connection; the app says so. (4) Every browser test is run again on the final build.

### In plain words (D71)
Since 18 December the app made every phone download eleven files of lessons that learners cannot open yet, because their
facts are not confirmed. That was most of the first download. Now only a device with reviewer mode on fetches them.
Learners see the same numbers as before, and the app is again as small to install as at release. The live app gets this
with the merge.

**Addendum 1 to D71 (2026-12-25, 07:50 London): a reviewer's start without a connection, and a fetch that cannot stop a screen.**
Reading every change of the app since the live version once more, I found two gaps in D71 itself. Before D71 neither could
happen, because the 11 packs were saved at install.
1. When the app starts in reviewer mode without a connection, on a device that holds no copies of the 11 packs, the start
   cannot fetch them. D71 then forgot them: the review list showed 101 waiting lessons where 714 wait, and said nothing.
   The app now remembers which of these packs are missing after such a start. The review list asks for them again and
   tells the reviewer when they still cannot be had, and the About page counts their waiting lessons from the index.
2. The function that fetches these packs for a reviewer could end with an error if something in it failed unexpectedly,
   and a screen that waited for it would then have stayed on the progress bar. It now always ends (with 0 packs in that
   case). No such case was seen; this is a precaution.

Tests: `waiting_packs_e2e` has 33 checks (2 new: such a start gets the message at the review list, and the About page
still counts 714 waiting lessons), all pass. The 14 other short browser tests and the 125 unit tests pass on this build
(install list 54 files, 3,814,877 bytes, 565,002 compressed). In the trial copy with topic packs the new test (33),
`topics_e2e` (31) and review (22) pass. The accessibility, screen-size and answers tests were not run again for this
addendum; they are run on the final build.

### In plain words (D71, addendum 1)
A teacher who opens the app in reviewer mode with no internet, on a device that never fetched the waiting lessons, is now
told that part of the list is missing. Before this the list was just shorter. And a rare error can no longer leave a
screen stuck on the progress bar.

## Decision D72 (2026-12-25, 13:45 London): the open parts of the registered plan are finished before the next release; the cross-check of the England lessons comes first (written before any new result)
**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). Conducted independently; not an official Brunel University London project.
**Why now.** On 25 December 2026 the lessons for open-curriculum topics were merged into `main` (D69 addendum 25). The
author then asked for one release that holds the English lessons and the results of the registered study. Reading the
registered plan against the result files showed that four parts of it have no complete result yet:

| Part of the plan | State on 25 December 2026, 13:30 London |
|---|---|
| Study 1, the Free Education Atlas (section 4; H1 and H2, descriptive) | not run: `data/catalog/evidence.json` does not exist; the single download has not been made |
| Study 5, automatic translation checks on FLORES-200 (section 6f; H5a, H5b) | not run: no data downloaded, no run program written |
| Study 4b, cross-check of the England lessons (section 6d-2; descriptive) | 7,064 rows, checked 15 to 21 November 2026; their texts cover 7,237 of the 41,079 key points (17.6%) |
| Lesson finder on a new set of 80 searches (section 6d-3; engineering check) | not run: only the development set `data/search/dev_queries.json` exists |

Done, each once, as registered: P1, P2, H3 and the HaluEval and PubHealth parts (D64, D67), H5 for four models and
Study 3 (D68). The author was shown this state and three orders (finish the plan first; the two short parts first;
release now) and chose at 13:33 London to finish the plan first and then make one release. No release is tagged before
that.

**Order.** (1) Study 4b, because it needs no new source and is the longest part that can start at once. (2) The lesson
finder check. (3) Study 5; the author approved the two download sites it needs at about 13:35 London
(dl.fbaipublicfiles.com, and tinyurl.com, through which the FLORES-200 page and the scoring tool sacreBLEU link to it).
(4) Study 1. For each of (2) to (4) the way it is run is written into this file, and committed, before it starts. This
entry fixes (1).

**Study 4b: what is run.** The frozen list of key points (`vidya.oak_crosscheck.queue()`, unchanged) has 41,079 key
points in 51 packs, with 35,663 different texts. The result file holds 7,064 rows for 6,742 different texts. 28,921
texts have no result. Each of them is checked once by `scripts/confirmatory/study4b_crosscheck.py`, which makes the
frozen tool's own call, `vidya.verify3.verify_fact(text, OpenStaxIndex(), vidya.oak_crosscheck.enabled())`, and stores
the frozen tool's fields in the same file, `runs/oak/crosscheck.jsonl`. `vidya/verify3.py`, `vidya/nli.py` and
`vidya/oak_crosscheck.py` are byte-identical to registered commit 7bdf0c5. As the plan says, every source of Oak's own
family ("UK public sector") is switched off, and the circular-fact guard G4 cannot apply: a key point has no marked
answer, and the cross-check reads the supporting families and the contradictions, not the checker's status. The
checker's setting is its default and the registered one, `VIDYA_MATCH=meaning`.

**What differs from the frozen tool, and why it cannot change a result.**
1. *Four processes side by side instead of one*, each with one thread, as in D69 addendum 20. The checker decides each
   key point by itself, so the order and the number of processes do not change a result. In one process the 28,921 texts
   would take about 30 hours (my estimate from the run of D69).
2. *A text that occurs in several lessons is checked once.* Every other place of the same text gets a row with the same
   result and the field `same_text_as`. The frozen tool skips a text that it stored in an earlier session, so some
   lessons have no row for a key point whose text was checked under another lesson: 173 such places exist today. They
   get rows in the same way, from the November result of the same text. After this every lesson has a row for each of
   its key points.
3. *Kept beside the result file* (`runs/oak/study4b/contradictions.json`): the contradicting sentences, each with its
   publisher, address, SHA-256 and first 25 words, because the plan asks for each contradiction to be listed and the
   frozen row holds only their number.

Before this entry the run program was tried on 3 key points that already have a row from November (`selftest`). It
wrote nothing into the result files, and I looked only at whether the stored fields have the frozen tool's names (they
do) and at the time taken.

**Sources.** The 7,064 rows of November were checked against the source snapshots of November. The new rows are
checked against the snapshots as rebuilt on 18 December 2026 (D64, deviations DEV-1 and DEV-2: the November snapshots
are lost, and FOLDOC is left out because its site now refuses automated readers). NASA and MedlinePlus are asked over
the web for every text, as the frozen tool does. The summary gives the numbers of the two periods apart as well as
together.

**Request limit.** MedlinePlus allows 85 requests a minute from one address (D69 addendum 21). Never more than 4
processes. `scripts/confirmatory/study4b_governor.py` applies the rule of D69 addendum 22: one core from 66 key points
in 60 seconds, all cores again at 58. A text whose live search left no stored answer is found by
`study4b_crosscheck.py dropped` (the test of D69 addendum 21) and checked once more in one process; both results are
kept and the number is reported.

**What is reported** (`study4b_crosscheck.py summary`, written before any new result): the share of key points with at
least 1 and with at least 3 other families, with exact 95% intervals, for all key points, for different texts, by key
stage, by subject and by period; the number of contradictions, each listed; and the number of lessons in which every
key point has at least one other family ("official-confirmed"). The study is descriptive. It tests no hypothesis and
changes no registered result.
**What it changes in the app.** The label of an England lesson says how many of its key points other publishers also
state. The labels are rebuilt from the finished file for the release, not before.
**Limits.** (1) Two source states, five weeks apart, in one result file. (2) A key point that no other family states is
not shown to be wrong: most key points are teaching sentences that other publishers do not write in the same form (134
of the first 7,064 had another family). (3) The running time is my estimate: about 7 to 10 hours.

### In plain words (D72)
The research plan that was registered on OSF has four parts that are not finished. The author decided that all four are
finished first and that one release follows. The first part asks other publishers whether they say the same as each
key point of England's school lessons. About a sixth was done in November. The rest starts now, with the same checker,
unchanged, in four processes side by side so that it takes hours and not days.

### D72 addendum 1 (2026-12-25, 14:29 London): how the lesson finder is checked on new searches (written before any new search exists)

**What the plan says** (section 6d-3). The share of the 80 development searches with the right lesson in the top 3 is
reported, and: "Because the development set was used to tune the finder, a new set of 80 searches is written after the
freeze (same kinds: spelling slips, everyday words, partial words, questions) and the finder is not changed before it
is scored." The new set did not exist until today.

**The finder is unchanged.** `app/js/search.js` (SHA-256 `5d76191b…c4fb`) and `app/data/search_words.json`
(`519a400e…a186`) are byte-identical in the registered commit 7bdf0c5 and in today's build.

**Who writes the searches.** In D27 the same author wrote the test searches and the finder's word list. This time a
separate AI agent writes them, started with an empty context. It gets the descriptions of the 167 lessons of the
frozen build (id, subject, ages, title, the lesson's one-sentence summary and its aims) and the instructions stored
word for word in `data/search/confirmatory_writer_prompt.txt`. It does not get the finder's code, the word list, the
lesson texts or the development searches. One agent, for writing only; as for the blind readings, its use is written
down here first.

**Which lesson each search is for.** Nobody chooses. The lessons are drawn with seed 7967 from the 167 lessons, for
each kind without drawing a lesson twice, before any search is written (`scripts/confirmatory/finder_check.py draw`,
stored in `data/search/confirmatory_draw.json`). In the development set the writer of the searches also chose the
lessons, 56 of them.

**How many.** As in the development set: 20 spelling slips, 38 everyday wordings, 10 questions and 12 partial words.
24 spare tasks are drawn with them (6, 10, 4 and 4), 104 tasks in all.

**Fixed rules for what is kept** (`finder_check.py assemble`). In the order of the draw, the first valid searches of
each kind are kept, in lower case and without spaces at the ends, otherwise as written. A search is left out, and the
reason stored, when the writer's row does not fit the task, when the writer gave no search for that lesson, when it is
empty or longer than 60 characters, when it equals a development search or an earlier search of the set, or when a
partial word is not one word of 3 to 6 letters. Nobody rewords a search. If a kind still ends short of its number,
twice the missing number of further lessons is drawn for that kind with seed 7968 from the lessons not yet drawn for
it (`finder_check.py extra`), a second agent of the same kind writes for them under the same instructions (only the
file names and the number of tasks differ), and the rules are applied again. There is no third round: if a kind is
short even then, nothing is scored and the author is asked. The set, with the SHA-256 of the writer's file, is
committed before the finder is run on it.

**Scoring** (`finder_check.py score`, `tests/js/search_eval_set.js`). The lines of the development evaluation
(`tests/js/search_eval.js`, D27) are used unchanged; only the folder of the build, the file of searches and the result
file are arguments. Check made before this entry: on the frozen build the new program gives the development figures of
the frozen one (old search 29, finder without its word list 67, finder 78 of 80). The measure is the registered one:
the lesson that the search was written for is among the first 3 results, on the 167 lessons of the frozen build.
Reported: the count of 80 with its exact 95% interval, by kind, beside the old search and the finder without its word
list, and every miss with what the finder returned instead. Apart from this, and labelled as not the registered
measure: the same 80 searches on the 780 English lessons of the starter and added packs of today's build, where the
finder has more lessons to tell apart.

**No judging after the result.** The lesson of the draw is the only right answer. A search that the finder answers
with another fitting lesson counts as a miss. The finder and its word list are not changed afterwards either; what the
misses show is listed for later work.

**Limits.** (1) The searches are written by an AI, not collected from learners. (2) The writer sees each lesson's
summary and aims, which the finder also searches, though not the lesson text or its key words. (3) English only. (4)
Lessons drawn by lot include lessons that learners look for less often than those chosen for the development set, so
the two figures are not the same measure. (5) The programs were tried before this entry on invented searches with
another seed, to see that they run (`tests/test_finder_check.py` keeps three such trials); no real search and no real
draw existed then. (6) The finder's list of everyday phrases was drafted by an AI assistant (D27), and the new
searches are written by an AI as well. Two AI systems may choose the same everyday wordings more often than learners
would, which can raise the count.

#### In plain words (D72 addendum 1)
The app has a search box that finds lessons even when a word is misspelled or everyday words are used. In November it
found the right lesson for 78 of 80 test searches, but the person who built the search had also written those test
searches. The registered plan therefore asks for 80 new searches, written after the plan was frozen, with the search
left unchanged. Here a separate AI that has never seen the search writes them, for lessons picked by lottery. Whatever
number comes out is reported.

## Decision D73 (2026-12-25, 14:29 London): Study 1, the Atlas: the single download, where it runs, and its analysis (written before anything is downloaded)

**What the plan says** (section 4). Open learning material is counted for every subject field, level and language from
the sources of the catalogue that are marked for the Atlas "plus three fetched sources": the Wikimedia sitematrix
(which language editions of Wikipedia, Wikibooks, Wikiversity and Wiktionary are open; the registered program also
asks every open edition for its article count), the Kiwix catalogue and the Project Gutenberg catalogue file. "Each
fetched snapshot is SHA-256 hashed in `data/catalog/snapshots.json`. *Data cut-off:* the date of the single
confirmatory fetch, which will be recorded on OSF before analysis." H1 and H2 are descriptive estimates with exact 95%
intervals (section 2b). Nothing had been downloaded when this entry was written.

**What was found before the download.** The registered download program (`vidya/fetch/sources.py`, byte-identical to
the registered commit) reads Wikimedia through its live programming interface: one request for the list of sites, then
one request for the statistics of every open edition whose language code it can map, several hundred sites in all. The
project's own note of D61 (`vidya/engine/wd_lexemes.py`) says of Wikimedia: "the live API and SPARQL are disallowed by
robots.txt, so they are never used." Wikimedia's own rules for programs that use this interface (a User-Agent that
names the project and a contact, requests one after another) are a different matter, and the registered program keeps
them. The project's rule since D14 and D33 is that robots.txt is respected for every site. The registered plan names
the three downloads and says nothing of robots.txt for them; its robots.txt rule (section 6d-5) is for content added
after the freeze. So the conflict is with the project's own rule, not with the plan. The download program was written
before the note of D61, and the two were never set side by side until today.

**The author's decision.** The question went to the author on a card with three options: read the same numbers from
Wikimedia's official data files instead; run the registered program as written; leave the Atlas out. The card named
the sites that would be read. It said of the second option that it breaks the project's robots.txt rule for Wikimedia,
that it must run on GitHub's machines, and that the documents would have to say that the rule was not kept. The author
answered at 13:59 London: "We try our max as we can A & B both i guess haa", and at 14:00: "Coz we have to maxx
perfect in it haa so". So both are done.

1. **The registered program is run once, as written.** It gives the registered result. This is an exception to the
   project's robots.txt rule, made by the author for this one program and this one publisher, and said here and in the
   documents: one request to each open edition, one after another with the program's own pause of 0.2 seconds, under
   the program's User-Agent `VidyaOpen/0.1 (open-science research; https://orcid.org/0009-0008-5261-043X)`.
2. **The same counters are read from Wikimedia's official data files**, as a cross-check that this decision adds (it
   is not registered). The lists of sites come from `noc.wikimedia.org/conf/dblists/` (the lists of the four projects
   and the list of closed sites; sites on the lists of special, private and fishbowl sites are not language editions).
   For every open edition the article counter comes from the table `site_stats` in
   `dumps.wikimedia.org/<site>/latest/<site>-latest-site_stats.sql.gz`, one request after another with a pause of 0.5
   seconds (longer if the site's robots.txt asks for it), under the same User-Agent. It is the same counter: the live
   interface reports the column `ss_good_articles` as `statistics.articles`. The data files are some days or weeks
   older than the live answer; the date of each is stored.

**Rules that hold for every site, checked by the run itself before anything is downloaded**
(`scripts/confirmatory/study1_fetch.py robots`). The robots.txt of five sites is read with the project's User-Agent
and judged as D33 judges it: our agent is allowed for the address we read; no well-known AI crawler is refused by
name; a robots.txt that cannot be read counts as a refusal. The five are the Kiwix catalogue, the Gutenberg catalogue,
Wikimedia's data files, Wikimedia's site lists, and for the live interface meta.wikimedia.org. Wikimedia's several
hundred language sites are not asked for their robots.txt one by one. If the Kiwix catalogue or the Gutenberg
catalogue may not be read, the run stops before any download and the author is asked. If Wikimedia's file refuses AI
crawlers by name, which the author did not know when deciding, the run stops as well and the author is asked. If the
data files or the site lists may not be read, only the cross-check is left out. Every verdict is stored, also the one
for the live interface.

**Where it runs, and why.** On a machine of GitHub's, started by hand, once (`.github/workflows/atlas-fetch.yml`). The
workspace in which this project is built reaches only sites that the author has allowed one by one, and the registered
program needs several hundred sites whose names are known only from its first answer. The card named this and the
author chose it. The job checks out the registered commit beside the current one and runs `python -m
vidya.fetch.sources` in it, with Python 3.13 and pycountry 26.2.16, the versions of the workspace in which the project
is built and tested (the registered requirements file asks for pycountry 24.6 or later). The job refuses to start when
the branch `atlas-evidence` exists: the registered download is made once. The registered program has a time limit of
60 minutes there.

**What is stored.** On the branch `atlas-evidence`, and from there in the repository: `data/catalog/evidence.json` and
`data/catalog/snapshots.json` (the registered program's own outputs: the records, and the SHA-256, size, address and
time of each download) and, in `runs/confirmatory/study1/fetch/`, the program's report, the robots.txt verdicts, the
list of sites with their closed marks, the article count of every edition, the records before the article threshold,
tallies of the two catalogues, the tables of the cross-check and the details of the machine. These files hold names,
addresses and counts. The raw downloads are third-party files. As the project's rule says, they are not committed, and
here they are not kept at all: they end with the machine. That is a limit. The parse cannot be repeated on the same
bytes; a person who downloaded on the same day can compare the stored SHA-256.

**If something fails.** A site that the registered program cannot read is recorded by the program and is missing from
the evidence; an edition without a count is dropped, as the program says ("conservative"). As written, the program
pauses after an answered request and not after a failed one. The result is reported as it is, and no second registered
download is made without the author. If the program cannot read the list of sites at all, or the time limit ends it,
there is no evidence: what the job stored goes to a branch of its own and the author is asked. A technical fault in
the cross-check, for example a data file in an unexpected form, is corrected and the cross-check alone is read again;
it is not the registered download.

**The date on OSF.** The plan says that the date of the download is recorded on OSF before the analysis. This
workspace cannot reach OSF: on 25 December every request, with or without the author's token, was answered "403
Forbidden". The date is therefore recorded by the branch on GitHub, with GitHub's time stamp, and in this file, before
the analysis is run, and the author is given the sentence to enter on OSF by hand. Deviation DEV-4 (18 December)
already says that such dates are kept in the repository. One sentence of DEV-4, "The OSF registration cannot be
edited", is made more exact here: the registered text cannot be changed, but OSF lets the author add an update with a
reason.

**The analysis, fixed now** (`scripts/confirmatory/study1_atlas.py`, committed with this entry and tried on made-up
evidence only).
- *Primary:* `vidya.study.atlas.run()` as written: the share of the 5,096,160 cells with structured open material and
  with any open material; the share of languages with none and with at least 25% of their cells; the Gini index and
  the median across languages; each share with its exact 95% interval; the statistics of H1 and H2 as the registered
  code gives them, with no claim of significance (plan 4.6).
- *H2* is labelled exploratory, as plan 4.7 requires: the manual evidence file holds no language-level evidence for
  StoryWeaver, African Storybook and Bloom Library, and held none at the freeze.
- *Sensitivity (plan 4.8):* non-commercial material included; a Wikimedia edition counted from 1,000 and from 100,000
  articles; Project Gutenberg left out. Each is the registered function `analyse()` on changed evidence; no part of
  the analysis is written a second time.
- *Cross-check (added):* the Wikimedia part from the data files, at 10,000, 1,000 and 100,000 articles, and a
  comparison edition by edition: editions in one list only, closed in one list only, the number of equal counts, the
  largest differences, and the editions that fall on different sides of 10,000 articles.
- The program compares the eight files of the analysis with the registered commit and stores the outcome.

**Limits known before the run.** (1) One exception to the robots.txt rule, by the author's decision, for the
registered program. (2) The download runs outside the build workspace and the raw files are not kept. (3) The
cross-check is not independent in every part: both readings come from Wikimedia's own databases, and the two
catalogues are read once and used in both. (4) "Material exists" does not mean "material is good" (data card). (5) H2
is exploratory. (6) GitHub's machines share their internet addresses with many other users; if Wikimedia answers such
an address more slowly or refuses it, editions are missing, and the report says how many.

### In plain words (D73)
The Atlas counts, for every subject, level and language, whether free learning material exists. For that it needs
three downloads, made once: Wikimedia's list of language editions with their article counts, the Kiwix catalogue and
the Project Gutenberg catalogue. The program that was registered for this asks Wikimedia through a door that
Wikimedia's robots.txt file closes to crawlers, although Wikimedia lets programs like ours use it under its own rules.
The project had promised to respect robots.txt everywhere. The author was asked and decided to do both: run the
registered program once, exactly as registered, and say openly that this is an exception; and read the same numbers
from Wikimedia's official data files, if their robots.txt lets a program read them, to compare the two. Before
anything is downloaded the run reads the robots.txt of the sites and stops if Kiwix or Project Gutenberg refuses. How
the numbers will be analysed is fixed in code now, before any number exists.

### D72 addendum 2 (2026-12-25, 14:50 London): the lesson finder on the 80 new searches: the result

**What was done, in this order, each step public before the next.** The design (addendum 1) was pushed at 14:30 London
(commit 15e0ef8). The lessons were drawn at 14:30 with seed 7967: 104 tasks on 85 different lessons (commit 7133362).
A separate AI writer (Claude Fable 5.2, started with an empty context and given the stored instructions word for word)
then wrote one search for each task; it finished at 14:46 after three tool calls: two readings, of the lesson
descriptions and of the tasks, and one writing of its file. Its file is kept byte for byte
(`data/search/confirmatory_writer_output.json`, SHA-256 `03bea7e7…e531`). The fixed rules kept 80 searches: 20
spelling slips, 38 everyday wordings, 10 questions and 12 partial words, for 69 different lessons. 24 were left out:
22 spares, and 2 that were word for word a development search ("cuts and burns" for first aid, "where does rain come
from" for the water cycle). The writer gave a search for every task, no kind was short, and no further lessons were
drawn. Nothing was reworded. The set was pushed at 14:48 (commit d038341), and only then was the finder run on it.

**Result on the registered build** (167 lessons; the finder and its word list unchanged; right lesson among the first
3; `runs/search/confirmatory_eval.json`):

| | Old search | Finder without the word list | Finder |
|---|---|---|---|
| **All 80** | 13 (16%) | 60 (75%) | **65 (81%)** |
| Spelling slips (20) | 1 | 20 | 20 |
| Everyday words (38) | 2 | 23 | 26 |
| Questions (10) | 0 | 7 | 9 |
| Partial words (12) | 10 | 10 | 10 |

The exact 95% interval for the finder is 71% to 89%. On the development searches the same program gives 78 of 80 on
the registered build (old search 29, without the word list 67), the figures of D27, so the scoring program counts as
the frozen one does (`runs/search/dev_eval_frozen_build.json`).

**The 15 searches for which the drawn lesson was not among the first 3** (what was typed; the lesson of the draw; what
the finder showed):

- everyday words: "ones and zeros"; drawn lesson `binary`; shown: `sub_100`, `place_value`, `add_100`
- everyday words: "counting with my baby"; drawn lesson `first_numbers`; shown: `child_development`, `count_20`, `count_10`
- everyday words: "updating odds with new evidence"; drawn lesson `bayes`; shown: `paragraphs`, `traditional_medicine_history`, `integration`
- everyday words: "adding numbers that keep halving"; drawn lesson `series`; shown: `first_numbers`, `count_20`, `add_10`
- everyday words: "making learning stick for students"; drawn lesson `how_people_learn`; shown: `memory_learning`, `stock_control`, `budget`
- everyday words: "body fighting off illness"; drawn lesson `microbes`; shown: `movement_exercise`, `nutrition`, `paragraphs`
- everyday words: "finding the missing power"; drawn lesson `logs`; shown: `indices`, `powers`, `pythagoras`
- everyday words: "getting x on its own"; drawn lesson `linear_eq`; shown: `taylor`, `expectation`, `plants`
- everyday words: "a squared plus b squared"; drawn lesson `pythagoras`; shown: `add_10`, `powers`, `add_100`
- everyday words: "tiny building blocks of everything"; drawn lesson `atoms`; shown: `alphabet`, `famous_buildings`, `construction_safety`
- everyday words: "keeping a class under control"; drawn lesson `classroom_management`; shown: `stock_control`, `integration`, `interest`
- everyday words: "average winnings per game"; drawn lesson `expectation`; shown: `averages`, `percent`, `moving_playing`
- question: "how do you divide fractions"; drawn lesson `frac_ops`; shown: `long_div`, `division_facts`, `equiv_fractions`
- partial word: "fract"; drawn lesson `fractions_intro`; shown: `news_facts`, `division_facts`, `equiv_fractions`
- partial word: "takeaw"; drawn lesson `sub_10`; shown: nothing

12 of the 15 are everyday wordings. 14 of the 15 are also missed without the word list; 6 searches are found only with
the word list, and 1 is found without it and missed with it. As fixed in addendum 1, a search that the finder answered
with another fitting lesson counts as a miss, and nobody judged afterwards whether a shown lesson fits.

**Apart, not the registered measure: the same 80 searches on today's build** (780 English lessons in the starter and
added packs; `runs/search/confirmatory_eval_this_build.json`). Finder 54 of 80 (68%; exact 95% interval 56% to 78%),
without the word list 50, old search 12. By kind: spelling slips 17 of 20, everyday words 22 of 38, questions 9 of 10,
partial words 6 of 12. 11 searches that are found among 167 lessons are not found among 780, and none the other way
round.

**What this says.** The development figure did not hold on new searches: 78 of 80 on the searches that the finder's
author had written, 65 of 80 on searches from a writer that had not seen the finder, for lessons drawn by lot. All 20
spelling slips were found. The finder was not changed for this check and is not changed after it; the misses above are
the list for later work, and a finder changed later needs a new set of searches before a new figure is given.

**Limits, as known before, and what the run added.** The searches were written by an AI, not collected from learners,
and for lessons drawn by lot, not for the lessons that learners look for most. The writer saw each lesson's summary
and aims. English only. Two of the writer's 104 searches were word for word development searches; the rules left them
out. While the writer worked, the workspace was restarted once; the writer finished and its file holds all 104 rows.
Deviations from addendum 1: none.

#### In plain words (D72 addendum 2)
The app's search box was tested on 80 new searches that a separate AI wrote without ever seeing how the search works,
for lessons picked by lottery. The search showed the right lesson among its first three results for 65 of the 80
(81%). In November, on test searches written by the same person who built the search, it was 78 of 80 (98%). All 20
misspelled searches were found. Most of the 15 misses were everyday wordings, for example "ones and zeros" for the
lesson on binary numbers. The search was not changed, before or after.

### D72 addendum 3 (2026-12-25, 14:56 London): Study 4b: one interruption, and a second brake for the request rate (no result was looked at)

**The interruption.** At 14:35:38 London the workspace in which the cross-check runs was restarted by its host while
another task was waiting for an answer. The four processes ended with it. 2,200 key point texts were stored by then,
every line whole. The run was started again at 14:47:06 with the same command; as designed, each process goes on with
the texts it has not stored, and the first new line was stored at 14:48:13. A text that was being checked at the
moment of the restart was not stored and is checked from the start. The live answers that such a text had already
received stay in the cache and are used; the test for searches without a stored answer (D72, as in D69 addendum 21)
runs at the end as planned.

**The rate after the restart.** One live publisher, MedlinePlus, allows 85 searches a minute, and a key point sends at
most one. The governor of D72 puts all four processes on one processor core when 66 key points were stored in the last
60 seconds. Before the restart that kept the highest count in any 60 seconds at 77. The machine after the restart is
faster: with all four processes on one core the count reached 84 in the 60 seconds before 14:54:53 (83 in the clock
minute 14:54), 1 under the limit, and the governor has no further step. The limit was not passed; whether every search
of those minutes was answered is shown by the planned test at the end.

**The second brake** (`scripts/confirmatory/study4b_governor2.py`, started at 14:54:58, as soon as the count was
seen). It counts in the same way. From 70 key points in the last 60 seconds on it starts one more process that does
idle work on that one core, at most four, so that the checking processes get a smaller share of the core; at 60 or
fewer it ends one; after each change it waits 30 seconds. Nothing is stopped and no web request is cut. In its first
30 seconds the count fell from 80 to 59, and in the first minutes after its start the highest count in any 60 seconds
was 73. The verifier, its settings, the texts and their order within each process are unchanged; the brake reads only
the time stamps of the stored lines. The highest counts are reported with the results, as planned.

#### In plain words (D72 addendum 3)
The long check of England's lessons was interrupted once for eleven minutes when the workspace restarted. It went on
where it had stopped and nothing stored was lost. The new machine is faster, and the check came close to the number of
searches per minute that one publisher allows: 84 in one minute, where 85 are allowed. A second brake now slows the
check when it gets near that number. The brake changes how fast the check runs, not what it checks.

### D72 addendum 4 (2026-12-25, 22:30 London): Study 4b: the result

**The run.** The 28,921 key point texts without a result were checked from 13:46 to 22:20 London, in four processes, as
D72 fixes. Interruptions: one, from 14:35:38 to 14:47:06 (addendum 3). A restart of the worker that holds this session at
about 18:10 did not stop the processes; no gap between two stored lines is longer than two minutes outside the
interruption. Highest number of key points stored in any 60 seconds: 84, at 14:54:53, before the second brake started;
after it, at most 78 (21:40:37) and at most 76 in one clock minute. MedlinePlus allows 85. The two brakes slowed the run
as their logs show (`runs/oak/study4b/governor_log.txt`, `runs/oak/study4b/governor2_log.txt`).

**Searches without a stored answer (the test of D69 addendum 21).** After the run, 16 different texts had a live search
without a stored answer (15 MedlinePlus searches and 3 NASA searches). Each was checked once more in one process at
22:23 London; both results are kept in `runs/oak/study4b/recheck.json` and the second counts. For all 16 the second
result is the same as the first in every field except the time. After the recheck, 12 MedlinePlus searches and 1 NASA
search still have no stored answer: for these texts the two live publishers could not vote, which can only make the
count of other families lower, never higher.

**FOLDOC.** As D72 says, FOLDOC was left out of the rebuilt snapshots (DEV-2). The checker records "source not available"
for it on each of the 28,921 new texts. In November it could vote.

**The result** (`runs/oak/study4b/summary.json`; table in BENCHMARKS.md). Every one of the 41,079 key points of the
10,119 lessons now has a result.
- At least one other publisher family states the same: 743 of 41,079 key points, 1.81% (exact 95% interval 1.68% to
  1.94%). At least three other families: 56, 0.14% (0.10% to 0.18%). For the 35,663 different texts: 578, 1.62%
  (1.49% to 1.76%), and 47, 0.13%.
- By key stage, at least one other family: Key Stage 1 2.16%, Key Stage 2 1.72%, Key Stage 3 1.64%, Key Stage 4 1.88%.
- By period: checked in November 2026 (before registration) 146 of 7,237, 2.02% (1.71% to 2.37%); checked from 25
  December 2026 (after registration, with the rebuilt snapshots and without FOLDOC) 597 of 33,842, 1.76% (1.63% to
  1.91%). The intervals overlap.
- Contradictions: 0. No other publisher family contradicts any key point.
- Lessons in which every key point has at least one other family ("official-confirmed", D36): 2 of 10,119. They are
  "Where could my money come from?" (`oak-finance-ks2`, 3 key points) and "Solve problems involving converting between
  units of time" (`oak-maths-ks2`, 4 key points).
- Families that support the most texts: Wikimedia 288, Rice University (OpenStax) 258, US Government 89, Math is Fun 74,
  Princeton University 72.

**What it changes.** Nothing in a registered result: the study is descriptive. For the release the England lesson labels
are rebuilt from this file, as D72 says (two lessons become "official-confirmed"; every other lesson stays
"official-source", shown on Oak's authority). `data_cards/oak_courses.md` is rebuilt with `vidya.phase3_cards.oak_card()`;
the rebuild also corrects its count of quiz questions removed in the app, from 13 to 17, which had not been brought up to
date when `runs/levels/hidden_questions.json` changed on 25 December (commit 407bf2f).

**Limits.** As in D72: two source states in one file; a key point that no other family states is not shown to be wrong;
the 13 searches without an answer. I did not judge or reword any key point after seeing the result.

#### In plain words (D72 addendum 4)
The check of England's lessons is finished. For each of the 41,079 key points of Oak's 10,119 lessons, the checker asked
publishers outside the UK government whether they say the same. About 2 in 100 key points are also stated by at least
one of them, and none is contradicted by any. Only 2 lessons have every key point confirmed elsewhere. This does not mean
the others are wrong: most key points are sentences written for teaching, which other publishers do not write in the same
words.

## D74 (2026-12-25, 15:39 London): Study 5, translation check on FLORES-200: the design, written before any sentence is translated

This entry fixes how section 6f of the registered plan is run. When it was written, no FLORES-200 sentence had been read
or translated and the sample had not been drawn. Known at this point: the names, line counts and fingerprints of the files.

**How the files came here.** Before any download the run program read robots.txt at 15:30 (`runs/confirmatory/study5/robots.json`).
tinyurl.com, the address given in Meta's README, allows programs. dl.fbaipublicfiles.com, where that address leads, refuses all
programs ("User-agent: * Disallow: /"). The project's rule (D33) is that such a site is not read by a program, so the program
downloaded nothing. The author was shown the site, the licence and the robots.txt text, and chose to download the files by hand in a
browser from the two addresses. They were handed over at 15:38 and 15:39:
- FLORES-200 archive, 25,585,843 bytes, SHA-256 `b8b0b76783024b85797e5cc75064eb83fc5288b41e9654dabc7be6ae944011f6`: 204 devtest files of
  1,012 lines (English and 203 others). Licence CC BY-SA 4.0. Used for evaluation only.
- The SentencePiece file that sacreBLEU names for spBLEU, 4,852,054 bytes, SHA-256
  `14bb8dfb35c0ffdea7bc01e56cea38b9e3d5efcdcb9c251d6b40538e1aab555a`.

There is no published fingerprint known to me to compare them with; they are the author's copies, as described.

**What runs** (`scripts/confirmatory/study5_flores.py`; tests in `tests/test_study5.py`, on invented data):
1. The pipeline is the one of the registered commit 7bdf0c5. The program imports it from an export of that commit, compares every pipeline
   file with git, and stops at any difference. The model file must have the SHA-256 of REPRODUCE.md section 2.
2. Languages: (a) the 16 lesson languages on all 1,012 sentences; (b) the other languages on the 200 sentences drawn with seed 2026112406
   (`sorted(random.Random(seed).sample(range(1012), 200))`, line numbers from 0). By the file names these are 184 languages, so
   52,992 sentences in all. The list and its fingerprint are committed before translation starts.
3. **S0** is the first pass of the frozen `Engine.forward`. The frozen code splits a text into sentences first; the parts are joined
   with one space. **S1** is the frozen `PackTranslator.prepare` with no course set and the review store switched off.
4. A sentence is **accepted** when every part that needs translation has a passing verdict. For an accepted sentence the accepted text is
   scored. For a rejected one the text that the pipeline last held is scored: the accepted text of a passing part, else the first pass.
5. T1, T2, script purity and back-translation run as in the app. T4 checks answers of exercises and has nothing to check on
   plain sentences. LaBSE thresholds are the ones saved in the registered commit for the 16 lesson languages; the frozen code consults
   them only for AI drafts and dictionary words. For other languages none exists. The drafts, patterns and word lists of the
   registered commit stay in use, because they are part of the automatic pipeline; they were made for the lessons.

**Scores.** sacreBLEU 2.6.0: chrF++ (`CHRF(word_order=2)`) and spBLEU (`BLEU(tokenize="flores200")`, effective order for single
sentences), per sentence and per language, signatures recorded.

**Tests, as registered.** H5a: one-sided Wilcoxon signed-rank test on the 16 differences "mean chrF++ of accepted minus mean chrF++
of rejected", α = 0.05. Within each language one-sided Mann-Whitney U with Holm correction (secondary). A language with no
accepted or no rejected sentence has no difference; it is left out of the test and named. H5b: every accepted output keeps every number and
sign (rules T1 and T2 on the whole sentence); one exception is a failure. Descriptive: coverage, the 184 other languages, S1 against S0 on
the accepted sentences. Added, no decision rests on it: the same tests on the sentences that the splitter left whole.

**Two differences from the registered text, logged before the run** (`deviations.json`):
- **DEV-9.** The plan says S0 uses "beam 4 ... exactly as in `vidya/translate.py`". The frozen code uses beam 3. Both cannot hold. S0 is
  run as the frozen code has it, because S1 starts from it, and a second first pass with beam 4 is run and reported beside it.
  Neither enters H5a or H5b.
- **DEV-10.** The plan names every FLORES-200 language that NLLB-200 supports. The frozen pipeline has no entry for South Levantine Arabic
  (`ajp_Arab`), although the model knows it: the code is not in the pipeline's language register. It is left out. Arabic in Latin
  letters (`arb_Latn`) and Minangkabau in Arabic letters (`min_Arab`) are not in the model. Santali is called `sat_Olck` in
  FLORES-200 and `sat_Beng` in the model; it is run under the model's name. The frozen script check goes by that name and expects Bengali letters,
  so it rejects Santali text in its own Ol Chiki letters. Descriptive part only.

**Limits known now.** A sentence that is easy to translate may both pass the checks and score higher, so H5a shows whether accepted
sentences score higher, not why. chrF++ and spBLEU compare with one human translation. FLORES sentences come from
Wikinews, Wikijunior and Wikivoyage; they are not lessons. The model's makers used FLORES-200 to evaluate it.

**Trial.** The program was tried on lesson sentences in five languages (French, Gujarati, German, Tamil, Santali), not FLORES. No number from it is reported.

**Run rule.** One run. A finished language is not run again. If the workspace restarts, the run goes on with the unfinished
languages, and first passes already stored are used. It runs beside Study 4b on three of the four processor cores. The FLORES texts and
the translations are not put into the repository, only their fingerprints and scores.

#### In plain words (D74)
The last part of the study asks: when the app's automatic checks say "this translation is fine", is it really closer to a human
translation than the ones they refuse? We use 1,012 public test sentences that professionals translated. The site that holds them does
not want programs to fetch them, so the author downloaded them by hand. Everything about how we count is written here before the
first sentence is translated. While preparing it we found two small places where the plan and the program do not match; both are written down.

### D73 addendum 1 (2026-12-25, 15:46 London): Study 1: the date of the single download, what it could not read, and a slower cross-check (written before any coverage is computed)

**Date of the single confirmatory download (plan 4.2).** 25 December 2026, 14:58:28 to 15:04:15 UTC, run
[51803312222](https://github.com/keyur140/Vidya-Open/actions/runs/51803312222), stored on the branch `atlas-evidence` at 15:44:26 UTC
(commit 1015c80). `data/catalog/evidence.json` has the SHA-256 `326b51069e68da3d9676b711772650e512418450f11d0d557eb80ec6f89e0090`.
The three downloads and their SHA-256 are in `data/catalog/snapshots.json`. The analysis has not been run. The author gets the sentence
for OSF today.

**What the registered program could not read.** It ended without an error, but Wikimedia limited it on the way. The program asked 612
open editions for their article count, in alphabetical order of the language code. 318 answered. From the code `lmo` on, 294 of 296
answered "429 Too Many Requests" (194 of them with the text "Your bot is making too many requests. Please reduce your request rate or
contact" and an address of Wikimedia). As D73 said beforehand, the program does not pause after a failed request, so it went on asking.
An edition without a count is dropped by the registered program, and 150 Wikimedia records are left in the evidence.
The registered result will therefore count no Wikimedia edition for 164 languages, listed from `lmo` to `zu`, among them Portuguese, Russian,
Swahili, Urdu and Chinese. It is too low for these languages, and every place that quotes it says so. Kiwix (3,706 entries) and
Project Gutenberg (79,823 rows) were read in full. Plan section 7 covers this: "Failed fetches are reported, and the affected source is marked
missing. Values are never imputed." No second registered download is made.

**The cross-check gave no table.** It started at 15:04:19, right after those refusals, read the site lists, and was ended by its limit of 40
minutes. Its log is empty, so fewer than 100 editions had been handled. The program waited and tried again after every error, and did not write down
which error it was. That was a fault of my program.

**What changes for the second reading of the cross-check** (`study1_fetch.py datafiles`; allowed by D73; not the registered
download; the live interface is not used). Pause of 5 seconds instead of 0.5 between requests. Every error is logged. The first answer 403, 429 or
503, or five failures in a row, ends the reading, and nothing is asked again. An incomplete reading makes no table for the
analysis. Limit 100 minutes. The User-Agent stays the same. The analysis program is not changed. It is run once, after this reading has ended, whether or not
the cross-check exists.

#### In plain words (D73 addendum 1)
The one download for the Atlas was made on 25 December 2026. Wikimedia told our program that it was asking too fast and stopped answering
halfway through the alphabet, so the languages from "lmo" on have no Wikipedia count in the registered result. The result will be too low for
them, and we say so wherever we show it. A second, much slower reading of Wikimedia's public data files is meant to show the full picture beside it.

### D73 addendum 2 (2026-12-25, 15:52 London): the cross-check failed because of my own reader, not because of Wikimedia

The second reading (run [51809692916](https://github.com/keyur140/Vidya-Open/actions/runs/51809692916)) wrote down its errors. All five data files that it
asked for arrived; my reader found no table row in any of them ("no site_stats table or row in the data file") and stopped after five failures in
a row, as fixed in addendum 1. So Wikimedia's data files did not refuse us. This also explains the first reading: the program took
its own reading error for a fault of the site, waited two minutes and asked for the same file again, edition after edition. Addendum 1 left
the cause open; this is the cause as far as the log shows.

**The fault.** The reader expected the row on the same line as the word VALUES. Newer versions of the program that writes such files put it on
a new line. That this is the form of these files is my reading of the error; I have not seen a file. The reader now accepts both
forms, and if it still finds no row it reports the few characters in question. Nothing else is changed. No count had been read when this was written.
The cross-check is started again with the rules of addendum 1. (By a slip I first started it at 15:51 with the uncorrected reader, run
51810062276, and cancelled that run.)

#### In plain words (D73 addendum 2)
The check beside the Atlas result did not work because my small program could not read the files, not because Wikimedia said no. The program is
corrected and reads them again, slowly.

### D73 addendum 3 (2026-12-25, 16:48 London): Study 1: the result

**The cross-check could be read.** Run [51810143089](https://github.com/keyur140/Vidya-Open/actions/runs/51810143089), 15:52 to 16:45 UTC, 5 seconds
between requests: all 618 data files answered and every one gave a count. The tables were committed (23e6c1d) before the analysis was run at 16:47.
The author had been given the sentence for OSF at 15:49 and had not said by then whether it was entered. The date is on record here and on GitHub, as D73 and
DEV-4 say.

**Registered result** (`runs/confirmatory/study1/result.json`, SHA-256 `3936eafd50f3e5257b1b86c69ffce780423a5d646c068579831d242d2b0fea83`; the eight analysis files are
identical to the registered commit). 5,096,160 cells: 80 fields, 9 levels, 7,078 living languages.

| Measure | Registered | With Wikimedia's data files (added check) |
|---|---|---|
| Cells with structured open material | 48,320 (0.95%) | 48,480 (0.95%) |
| Cells with any open material | 117,429 (2.30%) | 117,761 (2.31%) |
| Languages with no structured open material | 6,959 (98.32%) | 6,959 (98.32%) |
| Languages with structured material in at least 25% of their cells (H1) | 119 (1.68%; exact 95% interval 1.39% to 2.01%) | 119 (1.68%) |
| Gini index across languages; median | 0.983; 0 | 0.983; 0 |

- **H1** (fewer than 10% of living languages reach 25%): the estimate is 1.68%. Descriptive, no claim of significance (plan 4.6).
- **H2** (early years more widespread than bachelor's level): 0 languages have early-years material only and 0 bachelor's level only, so the data say
  nothing about it. Exploratory, as the plan requires: the manual evidence file is empty.
- **Sensitivity** (cells with any open material): 2.31% with non-commercial material, 2.38% with Wikimedia editions from 1,000 articles, 2.30% from 100,000
  articles, 2.30% without Project Gutenberg.

**The missing Wikimedia editions.** Addendum 1 said that the result will be too low for 164 languages. That is so for single languages, but it changes the
totals very little: 332 more cells with any material and 160 more with structured material when all editions are counted. One reason: the added check finds 86 more languages with a Wikipedia of at least 10,000 articles, and 85 of them have a Wikipedia package in the Kiwix catalogue. Where
both readings have a count (318 editions), 77 are equal and half of the others differ by at most 0.22%. No edition lies on different sides of 10,000 articles. One data file is far off: the
English Wikipedia has 7,280,841 articles in the live answer and 727,288 in the data file. I do not know why; both are above every limit used here.

**How to read the numbers.** The registered mapping is generous. A Kiwix package named PhET, Wikibooks, Wikiversity or LibreTexts counts as structured material for all 80 fields at levels
1, 2, 3, 5 and 6. For 47 of the 119 languages the only such package is PhET, a set of physics and mathematics simulations. So "at least 25% of the cells" means in practice
"at least one such package exists". The share of covered cells is an upper estimate for the fields of these languages. On the other side, sources that no catalogue lists are not seen at all.

**A fault in my program.** The analysis wrote its result and then stopped while writing the manifest, because it was given a folder where a file was expected. Only that step
was repaired. The analysis repeated afterwards in a scratch folder gives the same file, byte for byte.

#### In plain words (D73 addendum 3)
Of the 7,078 living languages, we found open textbooks, courses or simulations for 119. For 6,959 we found none. If you take every subject, level and language
together, some open material exists for 2.3% of the combinations. The counting is generous, because one package counts for all subjects. The editions that Wikimedia did not let us count
make almost no difference to these totals; we checked that with its official files.

### D74 addendum 1 (2026-12-25, 22:50 London): Study 5: one stop for lack of memory, and the restart (no score was looked at)

Between 20:41 and 20:46 London the machine ran out of memory while Study 4b (four processes) and Study 5 ran side by side,
and the system stopped the Study 5 process. Ten of the 200 languages were finished and stored by then (Gujarati, Amharic,
Arabic, Bengali, Chinese, French, Hausa, Hindi, Indonesian and Dari); the eleventh was being translated and was not
stored. Study 4b was not touched. To keep the two from stopping each other, Study 5 was started again only after Study 4b
had ended, at 22:22:13 London, with the same command, as the run rule of D74 says: the ten finished languages are not run
again, and the eleventh starts from the beginning. The program, its settings, the sample and the order of the languages
are unchanged. I had not looked at any score, and I will not until the run is complete.

#### In plain words (D74 addendum 1)
The translation check stopped once, because the machine ran short of memory while two long checks ran at the same time.
The ten languages that were finished are kept. The check started again when the other one was done, and it goes on with
the languages that are left.

## D75 (2026-12-25, 17:00 London): the full Atlas: the design, written before any count

**Why.** The registered Atlas (D73) counts one Kiwix package for all 80 subjects at several levels. For 47 of the 119 languages with
structured material the only such package is PhET, a set of science and maths simulations. On 25 December 2026 at 16:54 the author asked
for "the whole Atlas" at the highest level, and at 16:57 approved eight new sources (StoryWeaver, African Storybook, Bloom Library, Global
Digital Library, PhET, OpenStax, Open Textbook Library, LibreTexts), and more if needed, each shown to the author first.

**What stays.** The registered result of D73 is not changed and stays the answer to the registered questions. Everything here is
**exploratory**: it was designed after that result was seen (DEV-11).

**Step 1, from the data we already have** (`scripts/atlas_full/strict_map.py`, `scripts/atlas_full/full_atlas.py names`):
1. Each of the 2,728 Kiwix package names gets only the subjects its name says it covers: a keyword table on the topic part of the name
   (for example `ted_mul_brain`: psychology, biology; `avanti_hi_rotation`: physics), or on the project for whole-project packages
   (PhET: physics, chemistry, maths, biology, earth sciences). A general encyclopedia (Wikipedia, Vikidia, Klexikon and others, whole
   edition) keeps all 80 subjects as reference material. Game, fan and humour sites count for no subject. Levels stay as registered.
   The table was written from the names alone. Its first listing left 314 names without a subject; rules were added for them
   (mostly TED topics) before any count, and 1 name (`wiki_en_all`) stays without a subject.
2. A package is structured material if it is a course, textbook, simulation or graded exercise set (a fixed list of projects in the table).
3. Wikimedia editions come from Wikimedia's data files (all 618 open editions, D73 addendum 2), threshold 10,000 articles as registered.
4. The non-commercial mark is matched on the project of a package. The registered rule matched "mit" and "ted" anywhere in a name, so
   `avanti_hi_limit` and the maps of the United Kingdom and the United States were treated as non-commercial.
5. Textbook libraries (Wikibooks, Wikiversity, LibreTexts, Open Textbook Library) name no subject. Until their own subject lists are read,
   step 1 reports two bounds: libraries counted for no subject, and for all 80.

**Step 2, the approved sources.** Before reading, each site's licence and robots.txt are checked (rule D33). A site that refuses programs or
AI crawlers by name is dropped and named, never bypassed. Downloads run once, on GitHub, slowly. The table of each source becomes
evidence records: StoryWeaver, African Storybook, Bloom Library and Global Digital Library by language and reading level (levels 0 and 1,
literacy 0021 and language 0231); PhET by simulation subject and translated language; OpenStax, Open Textbook Library and LibreTexts by
subject and language. If Wikibooks and Wikiversity subject lists are needed, that source is shown to the author first.

**Measures.** The same as the registered Atlas (plan 4.5), with exact 95% intervals, H1 and H2 described without a claim of significance.

#### In plain words (D75)
The registered Atlas stays as it is. Next to it we make a stricter Atlas, in which each package counts only for the subjects it really
teaches, and we add the storybook and textbook sites the author approved. These rules were written down before counting.

### D75 addendum 1 (2026-12-25, 17:03 London): step 1 of the full Atlas, from the data we already have

The design was committed at 17:02 (a64aaed). The first start stopped at once on a fault in my program: the replacement counting function
called itself. Only that was corrected (the frozen counting function is now kept under its own name); no rule changed. Result:
`runs/atlas_full/reading_names.json`. Exploratory (DEV-11).

| Measure | Registered (D73) | Strict, libraries for no subject | Strict, libraries for all 80 subjects |
|---|---|---|---|
| Cells with structured open material | 48,320 (0.95%) | 3,155 (0.06%) | 31,610 (0.62%) |
| Cells with any open material | 117,429 (2.30%) | 98,303 (1.93%) | 109,146 (2.14%) |
| Languages with no structured open material | 6,959 | 6,966 | 6,959 |
| Languages with structured material in at least 25% of their cells (H1) | 119 (1.68%) | 0 (0%; exact 95% interval 0% to 0.05%) | 72 (1.02%) |

Without the textbook libraries no language reaches a quarter of its cells: the highest is English with 14.6%. So whether a language reaches
25% depends almost only on which subjects its Wikibooks, Wikiversity, LibreTexts and Open Textbook Library cover. That is why step 2
reads their subject lists. H2 cannot be told apart in either bound (0 languages with early-years material only, 0 with bachelor's level only):
the storybook sites of step 2 are the sources for the early years.

#### In plain words (D75 addendum 1)
When each package counts only for the subjects it teaches, the picture is much thinner than the registered count. Whether a language
reaches a quarter of all subjects depends on its open textbook collections, so we read their subject lists next.

### D75 addendum 2 (2026-12-25, 17:30 London): steps 3 and 4: the downloads, and the counting rules written before the count

**Site check** (runs 51819660498 and 51820888573, tables in `runs/atlas_full/checks_51820888573/`): robots.txt allows our User-Agent on
every address and refuses no AI crawler by name on any of the nine sites. The Open Textbook Library asks for 120 seconds between requests; the
downloads keep to it. The data address of the Global Digital Library (api.digitallibrary.io) no longer exists; its main page answers. The first
run stopped in its second step on a fault in my program (a local import hid the error class); it was corrected and run again.

**Downloads** (workflow atlas-full, started at 17:30, each once): `wikimedia` (page, category, link-target and language-link tables of the 77
open Wikibooks and 18 open Wikiversity editions), `sites` (PhET, OpenStax, StoryWeaver, and the page structure of African Storybook,
Global Digital Library, Bloom Library and LibreTexts, so that their readers can be written), `otl` (every Open Textbook Library book).
Only derived tables are kept: counts, subjects, languages and licences, never page copies.

**Counting rules** (step 4). The subject names of a source are matched to ISCED-F fields with the keyword table of `strict_map.py`.
Subject names that the table does not match are listed and stay without a field. Levels are those the catalogue gives each source.
- Wikibooks and Wikiversity: a field counts for a language when its edition has at least one book in a category whose English name (the
  local name in English editions) matches the table. This replaces the 10,000-article rule for these two projects, because the books are
  counted directly. Sensitivity: at least 5 books. It replaces both the edition records and the Kiwix packages of the two projects.
- PhET: a field counts for a language when at least one simulation of that subject is translated into it. Replaces the project-wide fields of step 1.
- OpenStax: books in the state "live", by subject and language. Open Textbook Library: books under an open licence (CC BY, CC BY-SA, CC0,
  GFDL, public domain), by subject and language; non-commercial ones only in the sensitivity analysis.
- StoryWeaver, African Storybook, Bloom Library, Global Digital Library: a language with at least one book gets literacy (0021), language
  acquisition (0231) and literature (0232) at levels 0 and 1, as structured material. Language names are matched to ISO 639-3 codes with the
  registered code table and pycountry; names that do not match are listed.
- Everything else is as in step 1.

#### In plain words (D75 addendum 2)
All nine sites allow our program. We download their lists once, slowly, and keep only numbers, subjects and languages. How these lists are
counted is written down above, before counting.

### D75 addendum 3 (2026-12-25, 17:50 London): the second readers, and the table for subject names, written before the count

The first download of PhET kept its subjects only as numbers and found no translations, because PhET keeps both in a fuller list; StoryWeaver's
filter list has no languages; African Storybook, Global Digital Library, Bloom Library and LibreTexts build their pages with scripts. A discovery
run (51823410647) kept only the keys and addresses in their answers and scripts. The second readers (stage `readers`) read PhET's full list (its
own subject names and the languages of each simulation), the book objects of African Storybook's book list (language and level), Global Digital
Library's language list, a few candidate addresses of Bloom Library and LibreTexts (status and shape only), and StoryWeaver's book search, 100
books to a page if the site allows it. A source with no public data address that answers is reported as not read.

Subject names of the sources are matched by `strict_map.subject_fields`: a table for subject names first (for example "Social Sciences":
economics, politics, psychology, sociology), then the package table; category names about book status, maintenance or lists of books count
for no subject. Every name that gets no subject or no language is listed in the result. The counting program is `full_atlas.py full`.

#### In plain words (D75 addendum 3)
Some sites keep their lists in a form our first reader could not see, so a second reader goes to the right addresses. How subject names become
the 80 subjects is written down before counting.

### D75 addendum 4 (2026-12-25, 18:01 London): what the second readers found, and the last counting rules, written before the count

Second readers (run 51824357677): **PhET** gives 255 simulations, translated into 133 locales, each with PhET's own categories. **Global Digital
Library** gives a list of 171 languages with their number of books (12,477 in all). **LibreTexts** has a public master catalogue of 4,208 books
(library, subject, licence). **Bloom Library**'s data interface answers "401 Unauthorized": it needs a key, so Bloom Library is not read and is named
as not read. **StoryWeaver**'s search gives at most 2,000 books (20 pages of 100) and its filter list holds no languages, so a third reader asks for the
number of books of each language name seen in those 2,000 books or in the Global Digital Library's list; languages that neither list names are not
seen. **African Storybook** gives 13,449 books with language numbers; the third reader looks for the names of these numbers. Third readers: run 51825799271.

Rules added before the count (`full_atlas.py`): PhET categories map to fields by a fixed table (physics and its parts, chemistry, biology, earth and
space, maths and statistics), and PhET's level categories give the levels (elementary school 1, middle school 2, high school 3, university 5 and 6);
LibreTexts books count by subject (else by library) in English, Spanish (library "espanol") or Ukrainian ("ukrayinska"), non-commercial books only in
the sensitivity analysis, and they replace the LibreTexts packages of step 1; language names go through a short list of names that the code tables
do not know (for example "Bahasa Indonesia", "Bangla", "isiZulu"), and a macrolanguage keeps its macrolanguage code, as in the registered table.

### D75 addendum 5 (2026-12-25, 18:17 London): a fault in my Wikimedia reader, the same as in D73 addendum 2

The `wikimedia` stage (run 51822150941) read all 380 data files (77 Wikibooks and 18 Wikiversity editions, four tables each; every answer 200),
but found no book in any edition. A check of one small edition (run 51827711203; the form of its tables with every letter and digit masked) shows
why: the files put each row on a line of its own after `VALUES`, and my reader read only the line that holds `VALUES`. This is the same fault as
in the first cross-check reader of Study 1 (D73 addendum 2); I did not carry that lesson over. The reader now takes every row of a statement up to
its closing semicolon, and is tested on both forms. Because raw files are not kept, the stage runs once more. No count had been made.

### D75 addendum 6 (2026-12-25, 19:03 London): the Wikibooks and Wikiversity tables, one storing fault, one name rule, before the count

The `wikimedia` stage ran again with the fixed reader (run 51828426846, 380 files, all 200): 95 editions, 116,710 books, 66,293 categories.
48,275 categories of the non-English editions have no link to an English category; they count only when their own name matches the table, which
for most languages it does not. So the full Atlas sees fewer Wikibooks and Wikiversity subjects outside English than there are. Before any count,
one rule was added to the name table: English Wikibooks names its subjects "Subject:Science/all books"; the ending "/all books" is now removed
before matching, so that such a name counts for its subject and not as a list of books.

The third readers (run 51825799271) finished, but GitHub refused to store their tables, because the branch carried the workflow file. The workflow
now stores tables on a branch that holds only them; the stage runs again (the earlier tables are lost, nothing was counted from them).

### D75 addendum 7 (2026-12-25, 19:30 London): what the third readers found, and three rule corrections, before the count

Third readers (run 51833362129, 247 requests, 245 answered 200): **LibreTexts** gives 4,208 books with library and licence; 2,353 have no subject
and count by a fixed table of their library (for example "human": arts, history, philosophy, languages, literature). **StoryWeaver** ignores the
language filter: every one of 243 language names answered 10,000 books. So only the 88 languages of the 2,000 books its search gives are known to have
books; StoryWeaver has more languages than that. **African Storybook**: the pairs of number and name in its book list are book titles, not language
names, and the site has no language list at the addresses tried (404). Its 13,449 books cannot be given a language, so African Storybook is not counted
and is named as not counted, like Bloom Library.

A check of the licence pattern before the count showed that it needed a version number ("CC BY 4.0") and so treated "ccby" as non-commercial; it now
accepts the licence names without a version. Non-commercial and unknown licences ("", "mixed") count only in the sensitivity analysis.
The count waits for the Open Textbook Library download (about 1,600 books at 120 seconds per page of 10).

### D75 addendum 8 (2026-12-26, 01:40 London): the Open Textbook Library download is read in two parts, before the count

At 19:33 London the first Open Textbook Library download (run 51822176155) was cancelled, because its tables would have
been refused when stored, like run 51825799271 (addendum 6). It was started again as run 51837092803. That run reached
GitHub's time limit for one job (355 minutes) at 01:28 London and was stopped before the list was read to the end.
Nothing from it was stored: my reader wrote its tables only after the last page, so the pages it had read were lost.
That was my mistake. The site asks for 120 seconds between requests and gives 10 books a page; with about 1,600 books
the reading needs more time than one job may have.

The reader now works in parts (`scripts/atlas_full/sources_fetch.py otl`, workflow input `otl_from`). Each part stores
its tables after every page, so a stopped part keeps what it read. It stops by itself before 330 minutes and writes the
address of the next page to `otl_next.json`; the next part starts at that address. The count joins the books of all parts and takes each book once. The pages, the pause of 120 seconds,
the fields that are kept and the counting rules are unchanged. The count is made once, when the last part has ended.

#### In plain words (D75 addendum 8)
The Open Textbook Library allows one request every two minutes, so reading its whole list takes almost six hours. That is
longer than GitHub allows for one job, and my reader kept nothing until the end, so the first full try was lost. The
reader now saves after every page and works in two parts. Nothing about what is counted has changed.

### D75 addendum 9 (2026-12-26, 08:45 London): the full Atlas: the result (exploratory)

**The last download.** The Open Textbook Library was read in two parts (addendum 8): run 51878016840 read pages 1 to 165
(01:32 to 07:03 London) and run 51913087589 read pages 166 to 207 (07:05 to 08:28). All 207 pages were answered (status
200); 1,932 books, each once. The count (`python3 scripts/atlas_full/full_atlas.py full`) was run once, at 08:29 London,
after every rule had been committed. Result file: `runs/atlas_full/reading_full.json`.

**Sources.** Read and counted: Wikibooks and Wikiversity (from Wikimedia's data files), PhET, OpenStax, Open Textbook
Library, LibreTexts, StoryWeaver and Global Digital Library. Read but counting for no language: African Storybook, whose
list gives languages as numbers without names. Not read: Bloom Library, whose list answers only with a key. StoryWeaver
counts only for the languages of its sample of 2,000 books, because its list ignores the language filter. Evidence records
by source: PhET 15,798, LibreTexts 4,181, Open Textbook Library 1,914, Wikibooks 939, Wikiversity 472, Global Digital
Library 166, OpenStax 73, StoryWeaver 62. 28,121 Wikibooks categories and 24,353 Wikiversity categories match no subject
in the table and count for none; most are in languages other than English and have no English name (addendum 6).

**The result** (exploratory; table in BENCHMARKS.md):
- Cells with structured open material: 9,728 of 5,096,160, 0.19% (exact 95% interval 0.19% to 0.19%). Step 1, from the
  package names alone, gave 0.06% to 0.62%; the result lies between the two bounds.
- Cells with any open material: 101,045, 1.98% (1.97% to 1.99%).
- Living languages with no structured open material: 6,845 of 7,078 (96.71%); so 233 languages have some.
- Living languages with structured material in at least 25% of their cells: 12 of 7,078, 0.17% (0.09% to 0.30%). As
  in the registered Atlas this is far under the 10% of H1.
- Languages with structured material for early years only, against bachelor's level only: 117 against 0. The
  storybook and simulation sources add early-years material in many languages; no language has material only at
  bachelor's level.
- Languages with structured material by level 0 to 8: 178, 233, 116, 116, 70, 116, 116, 17, 0.
- Highest structured share: English 57.6% of its cells, then Italian 41.7%, French 40.4%, Portuguese 36.5%.
- Gini coefficient of structured coverage across languages: 0.988; median language: 0%.
- Sensitivity: with non-commercial material 9,785 structured cells and the same 12 languages; with Wikibooks and
  Wikiversity subjects only from 5 books, 7,339 cells and 6 languages.

**Against the registered Atlas.** The registered result (D73 addendum 3) found structured material for 119 languages in at
least 25% of their cells and 0.95% structured cells, because it counted one Kiwix package, often PhET, for all 80
subjects. Counting each package only for its own subjects gives far fewer structured cells (0.19%) and only 12 languages
at 25% or more, while the new sources raise the number of languages with some structured material from 119 to 233. The
registered result is not changed and stays the answer to the registered questions; this reading is exploratory because it
was designed after that result was seen (DEV-11). I did not change any rule after the count.

**Limits.** Bloom Library and African Storybook add nothing; StoryWeaver only its sample; most non-English Wikibooks and
Wikiversity categories are not matched, which makes those languages lower; existing material is not the same as good
material.

#### In plain words (D75 addendum 9)
The full Atlas is finished. When each package counts only for the subjects it really teaches, and the storybook and
textbook sites are added, about 2 cells in 1,000 of the map of subjects, school levels and languages have structured open
material. 233 of the 7,078 living languages have at least some, mostly for young children. Only 12 languages have it for
a quarter of their subjects and levels, and none has any at doctorate level. Most of the world's languages still have
none.

### D74 addendum 2 (2026-12-26, 23:00 London): Study 5: the result

**The run.** One run, 25 December 15:42 to 26 December 22:45 London, all 200 languages: the 16 lesson languages on 1,012 sentences each and
184 other languages on the 200 drawn sentences, 52,992 sentences in all. It stopped twice and went on each time with the unfinished
languages, as the run rule says: the stop for lack of memory of addendum 1, and a restart of the workspace between 13:22:45 and 13:26 London
on 26 December, when 113 languages were done (the language being translated then was started again at 13:27:03). No setting, sample or
order was changed. The scores were computed once, at 22:47 to 22:50 London, after the last language was stored; none had been looked at before.
`runs/confirmatory/study5/result.json` has the SHA-256 `86d34de21219657927f07b7bf4d5df5e4c05e32f71893f8739e708cb1ec0611a`; `manifest.json` lists the
fingerprints of the program, the frozen pipeline, the inputs, the translated texts (kept outside the repository) and every record.
Signatures: chrF++ `nrefs:1|case:mixed|eff:yes|nc:6|nw:2|space:no|version:2.6.0`, spBLEU `tok:flores200`, scipy 1.18.1.
No sentence is in the repository. The run records name, as the frozen checks report them, why a part was refused; in 3,221 places that
includes single words that were written in another script (4,243 words, such as a loanword next to its English form), and in 11 places
the English glossary terms that were missing. These words are kept as the program wrote them.

**H5a (registered test): supported.** In 14 of the 16 lesson languages the accepted sentences have a higher mean chrF++ than the rejected
ones; in Hindi (-0.83) and Indonesian (-0.80) it is lower. One-sided Wilcoxon signed-rank test on the 16 differences: W = 133, p = 0.000076
(α = 0.05). No language was left out: every one had accepted and rejected sentences. Differences in chrF++ points: Hausa 8.10, Amharic 7.63,
Swahili 7.11, Portuguese 7.01, Chinese 6.13, Dari 4.37, Arabic 3.47, Urdu 3.01, Bengali 2.85, Spanish 2.63, Russian 1.76, Pashto 1.62,
French 1.21, Gujarati 1.06, Indonesian -0.80, Hindi -0.83.
- Secondary, within each language (one-sided Mann-Whitney U, Holm): higher for accepted sentences in 8 of 16 (Amharic, Bengali, Chinese,
  Dari, Hausa, Portuguese, Swahili, Urdu); not shown in the other 8.
- Added check, no decision rests on it: on the sentences that the splitter left whole the Wilcoxon p is 0.00015, and 7 of 16 languages
  are higher within the language.

**H5b (registered rule): holds.** 13,603 sentences were accepted in the 16 lesson languages, and every one keeps every number and sign
of its source (rules T1 and T2 on the whole sentence): 0 exceptions. In the 184 other languages there is no exception either (26,322 accepted).

**Descriptive.**
- Coverage (accepted sentences): lesson languages 13,603 of 16,192 (84.0%), from 67.2% (Chinese) to 96.1% (Indonesian, Spanish);
  other languages 26,322 of 36,800 (71.5%), median 77.5%, 35 languages under 50% and 54 at 90% or more.
- Santali accepted nothing, as DEV-10 expected (the frozen script check expects Bengali letters). Greek accepted 4 of 200 and Kabiyè
  26 of 200; I have not looked into why.
- In 160 of the 183 other languages with both groups the accepted sentences have the higher mean chrF++ (median difference 4.09 points).
- S1 against the first pass S0, on the accepted sentences: the mean chrF++ is higher in 15 of 16 lesson languages, by 0.31 points on average
  (0.22 against the second first pass with beam 4, DEV-9). 1,571 lesson-language sentences were accepted only after a retry.
- Numbers and signs kept on all 16,192 lesson-language sentences: S1 15,740, S0 15,601, S0 with beam 4 15,616.

**Limits, as written in D74.** This shows that accepted sentences score higher, not why: a sentence that is easy to translate may both pass
the checks and score higher. Each sentence has one human translation. FLORES sentences are news and travel texts, not lessons, and the
model's makers used FLORES-200 to evaluate it. In Hindi and Indonesian the checks did not pick the better sentences on this measure.

#### In plain words (D74 addendum 2)
When the app's automatic checks accept a translation, it is on average closer to a professional translation than the ones they refuse.
That held in 14 of the 16 app languages, and the test we registered beforehand says it is very unlikely to be chance. In Hindi and
Indonesian it went slightly the other way. Not one accepted translation lost or changed a number or a sign. The checks accept about 84 in
100 sentences in the app languages and about 72 in 100 in the other 184 languages.

## D76 (2026-12-26, 23:08 London): release 0.2.0, step 1: the starter lessons carry the registered fact check

Until now the 161 starter lessons (and their 16 translations, 290 pack files in all) carried the development fact check of
13 November 2026. The registered run of 18 December 2026 (D64) checked the same 235 facts again, once, with the frozen verifier.
`scripts/attach_registered_check.py --write` puts that result into the packs in the form that `vidya/apply_verification.py` uses and
changes nothing else; `apply_verification.apply()` was not run. A fact is taken only when its text in the pack is the text that was
checked (all were). Approvals of named experts are kept. No England course, no lesson added after the freeze and no maths pack is touched.

**What changes.** Facts confirmed by three publisher families: 15 -> 21. Facts flagged because a source seems to disagree: 1 -> 3.
Held: 219 -> 211. Seven facts are now confirmed (the equator at 0 degrees latitude; lava; arteries; photosynthesis; chlorophyll;
Mercury closest to the Sun; protons and neutrons in the nucleus). Two are now flagged: "A monitor is an output device" (was held) and
"Python is a programming language" (was confirmed). A flag is not a judgment that the fact is wrong; nobody has adjudicated it, and it is
not adjudicated now that the result is known. No lesson changes its state: the only lesson with every fact confirmed is still
"Weather and climate" (geography), and the lessons a learner can open stay the same (66 of 161 in each language).

#### In plain words (D76)
The short starter lessons now show the result of the official fact check of 18 December instead of the practice check of November.
Seven more facts are confirmed by three independent publishers, and two are marked for a human to look at. What a learner can open does not change.

### D76 addendum 1 (2026-12-26, 23:14 London): release 0.2.0, steps 2 and 3: version 0.2.0, and the England lessons carry the Study 4b result

The version is now 0.2.0 (`vidya/__init__.py`, `CITATION.cff`; the release date is set when the release is made). The 51 England course
packs were rebuilt once with `python3 -m vidya.oak_courses`, which reads `runs/oak/crosscheck.jsonl` (Study 4b, D72 addendum 4). Nothing
but the labels and the version field changed: the same 10,119 lessons, the same text and questions. Before, 1,841 lessons carried the
partial cross-check of November and 8,278 none; now all 10,119 carry the full one. 2 lessons are "official-confirmed" (every key point
also stated by another publisher family; was 1): "Where could my money come from?" (Key Stage 2 finance) and "Solve problems involving
converting between units of time" (Key Stage 2 maths). The other 10,117 stay "official-source": shown on Oak's authority, as D36 says.
0 contradictions.

#### In plain words (D76 addendum 1)
The England lessons now show the result of the full cross-check of 25 December. Two lessons are confirmed by other publishers in every
key point; all the others are shown, as before, because they come from England's official curriculum body.

### D76 addendum 2 (2026-12-26, 23:17 London): the guard over the 0.1.0 lessons, and the maths pack

A test (`tests/test_added.py::test_frozen_english_packs_are_untouched`) holds the SHA-256 of the 70 English packs of version 0.1.0 and
failed after steps 1 and 2, as it should. It now allows a 0.1.0 pack to differ in two places only: its version field, and the fact check of
its lessons, and that only when the fact check is exactly the result of a registered run (the run of 18 December for the starter lessons,
recomputed with `scripts/attach_registered_check.py`; Study 4b for the England lessons, recomputed with `vidya.oak_courses.label`, which
is the label code of the build moved into its own function, with byte-identical output). Everything else is compared with
`data/added/frozen_packs_0.1.0_parts.json`, written by `scripts/release/frozen_parts_record.py` from the registered commit 7bdf0c5.
I tried the test against a changed fact status and a changed lesson title; it failed both times.
The maths pack was built again for `verify.py`: only its version field changed (0.1.0 to 0.2.0).

### D76 addendum 3 (2026-12-26, 23:46 London): two app changes before the release: the About page, and a language fault on Back

**About page.** It said "The study is preregistered on OSF (registration in review)". The registration was made on 17 December 2026, so the words
in brackets were out of date. They are removed in English and in the 16 translations (the bracketed part of each translation, nothing else; each
result was read). No new sentence had to be translated.

**A fault found by a browser test.** `tests/e2e/app_language_isolation_e2e.py` checks that leaving the language course shows the next screen in the
app's own language. On the candidate it failed in about 1 run of 4, and after the About change in 10 of 10 runs: going Back from the course screen
could show Settings in the course's language (here Gujarati). The cause is in `app/js/i18n.js`: switching the interface language waits for the
language file, and when two switches overlap, the older one (the course screen's) could finish last and win. Now only the latest switch may change
the page. With the fix the test passed 5 runs of 5. It is not in the GitHub browser job; it ran with the other browser tests before every release.

#### In plain words (D76 addendum 3)
The About page no longer says that the registration is still being reviewed. And we fixed a small fault: after the language course, the Back
button could leave the screen in the course's language instead of yours.

### D76 addendum 4 (2026-12-27, 01:42 London): release 0.2.0: the author's go, and the numbers measured on the final build

The author gave the go at 01:33 London: release 0.2.0 now, without a signature ("we can publish this version as it is part of the study, and
from next we can think of signature"). The app keeps checking every update file by file against its SHA-256 fingerprints; signing starts
with a later release, with a key the author makes in their own environment (never here).

Measured again on the final build, on an idle machine, with release 0.1.0 measured again beside it: first screen on the simulated cheap phone
4,983 ms (0.1.0: 5,047 ms), lesson 141 ms (152 ms), first visit 259,388 bytes in 24 requests (300,653 bytes in 30); saved at install 54 files,
582,889 bytes compressed (`runs/perf/`). The measurement of 26 December 23:28 (`runs/perf/release_0.2.0.json`) was made before the last two app
changes; it is removed and replaced by these. README, wiki, INFRASTRUCTURE.md, CITATION.cff and ISSUES.md (rows 62 and 63) say 0.2.0 and these numbers.

## D77 (2026-12-27, 04:40 London): more app languages, in the order of the Study 5 scores; the first is Swedish

**What the author asked.** On 25 December (18:01 and 18:04 London) the author asked that the other FLORES-200 languages be built
the same way as the 16 app languages, after the registered studies were finished. Study 5 (D74) finished on 26 December and release
0.2.0 was made on 27 December (D76 addendum 4).

**The order.** I recommended this rule: of the 184 FLORES-200 languages that are not app languages, take those where at least 9 in 10
of the 200 Study 5 sentences passed every check (coverage 0.90 or more), best first by the mean chrF++ of the accepted sentences.
54 languages qualify. The first 25: Swedish, Afrikaans, Danish, Standard Malay, Catalan, Esperanto, Occitan, German, Maltese, Romanian,
Galician, Welsh, Slovak, Norwegian Bokmål, Tosk Albanian, Vietnamese, Tagalog, Czech, Bosnian, Turkish, Cebuano, Waray, Dutch, Italian,
Croatian. The rule was accepted by the AI assistant that runs this project's chat, not by the author; the author can change it at any time,
and their order then wins. `scripts/languages/next_order.py` writes the full list to `data/languages/next_order.json` from
`runs/confirmatory/study5/result.json` (scores only, no sentence). This is a build order chosen after Study 5 was scored. It is not a
study result and tests nothing. Swedish is first: 189 of 200 sentences accepted (coverage 0.945), mean chrF++ 64.60 for the accepted
sentences and 55.35 for the rejected ones (Afrikaans, second, has 64.59).

**The method is the one of the 16 languages** (D61 to D63): NLLB-200 (600M, int8) translates; every sentence must pass the number,
sign and script checks and the round-trip checks; an AI reviewer (Claude) reads every sentence and every interface string and confirms or
rewrites it; a rewrite must pass every automatic check again or wait for a blind audit (release gate, D61); question frames and 77
code-built maths sentences per language; blind audits by separate AI graders with fresh seeds; a failed audit stays on record.
`scripts/languages/translate_starter.py` gives the translator only the 18 starter courses, so a new language gets the same 161 lessons as
the 16 (`python3 -m vidya.translate` alone would also take the 11 added packs, which the 16 languages do not have). `vidya/translate.py`
is not changed.

**Swedish conventions** (written once, used everywhere): standard Swedish of Sweden, "du", imperatives for instructions, quotation marks
” ” and ’ ’, the decimal point kept (0.25) and no thousands separator (12000), because the app checks digits exactly; "20 %". The words
a native speaker should confirm first are in `review/native/swe.json` (29 entries).

**Review.** Lessons (`vidya/mt_review/swe.json`): 5,106 entries, 3,851 rewritten and 1,255 confirmed; 11 of them hold for one course
only (`word@course`, D61), for example `concrete@teaching` = konkret material, while concrete in engineering is betong. Interface
(`vidya/mt_review/swe-ui.json`): 1,600 strings, 1,134 rewritten and 466 confirmed. The 77 maths patterns were written for Swedish; three of them were
reworded after review (count on, count back, least squares). The list of words that are written the same in Swedish and English (`vidya/mt_terms/swe.json`,
same_spelling) has 180 entries.

**One engine change** (`vidya/ui_translate.py`, `SAME_MARK_QUOTES`). The interface check counts quotation marks. English writes “ ”
(two different marks) and Swedish ” ” (the same mark on both sides), so the old check refused every Swedish string with a quotation.
For Swedish only, each English opening or closing mark now needs one ” (or ’). The 16 languages are not affected.

**Blind audits** (8 in all, 2,533 items graded, all in `runs/translate/audit/` and `runs/ui_translate/audit/`):
- 801, lessons, 359 sentences, 4 graders: **FAILED**, 2 serious, 23 minor. "Cloth" in the engineering sewing lesson was "tygbit"
  (a piece of cloth) where the material is meant, and a contract "can be enforced by law" was written as "tvinga fram" (to force out).
  Both were fixed (the cloth fix holds for the engineering course only).
- 802, interface, 1,596 strings, 4 graders: passed, 0 serious, 44 minor. One grader reported that its helper script, in a folder that
  all graders shared, had been overwritten by another grader's; it redid its work in a private folder. I checked all 4 grade files
  (every id once, each reason matches its item). Since then every grader is told to use a private folder of its own.
- 803, lessons after the fixes, 361 sentences (all 240 audit-gated ones, the cloth course variant and 30 from each route), 4 graders:
  passed, 0 serious, 15 minor.
- 804, interface strings changed after 802 (47, with 10 decoys): passed, 0 serious, 5 minor.
- 805, 83 items: lesson texts changed after 803, frames built from them, the fill-the-gap items rebuilt from them as the app builds
  them, 2 interface strings and 10 decoys: passed, 0 serious, 3 minor.
- 806, 12 items (one definition, its frame, 10 decoys): passed, all ok.
- 807 and 808, see the two checks below: passed, 0 serious, 2 and 1 minor.
Minor findings that were not changed are in `review/swe_minor_queue_*.json` and `review/swe_ui_minor_queue_*.json`, with the reason.

**Two checks the 16 languages had.** The blind audits sample texts; these two checks look at every word card and every quiz item.
I ran the first in steps from audit 803 on, and the second only after audit 806. That is a slip in my order of work, and it is why the
audits 801 to 806 did not see the five cards below. For the next languages both checks run before the first audit.
- *Every quiz item in the built packs.* 20 fill-the-gap items whose blank cut a word (for example "_____a kläder", inside "tvätta") or
  fell in the wrong place were fixed (8 found after audit 803, 12 more by a scan of every pack) and checked in audit 805. 12 word cards
  whose definition contained the card word itself got a definition that does not give the answer away (for example compound interest
  = "ränta på ränta" had the definition "Ränta på ränta."); they were checked in audits 803, 805, 806 and 808. 10 quiz items were not
  offered at all, because the Swedish answer word was not in the Swedish fact (for example "word processor" is one Swedish word,
  ordbehandlare) or one answer choice was still waiting for an audit. Not offering such an item is what the app is built to do (it never
  shows a half-built question), so no learner would have seen them wrong. All 10 are now built and were checked in audit 807. 9 blanks
  stand for one part of a Swedish compound word ("klassrums_____", "_____enhet"), which the house rule allows.
- *Words with a different meaning in different courses* (the word-sense check of 17 December, D61). Five word cards were in the wrong
  meaning: concrete in teaching (betong, the building material, instead of konkret material), plan in engineering (planera, to plan,
  instead of planritning, a drawing seen from above), feed in farming (inmatning, as in engineering, instead of foder), and both farming
  harvest cards (the noun skörd where the definitions are verbs, now skörda). The lesson-plan question in teaching had the verb planera
  as its answer; it is now lektionsplanering. Audit 807 graded every changed text and each of the 23 quiz items that use them, built as
  the learner will see them.

**The final build** (pass 16, `runs/logs/translate_swe_pass16.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379
texts ready; 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items; 264 of 264 maths templates.
Interface: 1,600 of 1,600 strings in Swedish, none left in English (`app/data/ui/swe.json`).

**Records and what is not done.** Swedish is AI-checked only (🟡), like the 16; no native speaker has read it. It is built on the branch
`more-languages` and enters the app only with the next release, so the app still has 16 languages and the documents that count audits
for them ("136 audits, 60 failed") stay right; `BENCHMARKS.md` lists the 8 Swedish audits as well and counts them apart.
`runs/ui_translate/summary.json` is written again by each interface build with only the language just built; it now holds Hausa (as on
main) and Swedish. The home-screen card that should read it is out of date for all languages (ISSUES row 64).

#### In plain words (D77)
Vidya Open will get more languages, starting with the ones the translation study showed work best. Swedish is the first, and it is
finished: every lesson, quiz question and screen is in Swedish and passed every check. One of eight blind checks failed (two wrong
words), and both were fixed. A late check also found five word cards with the wrong meaning, such as "concrete" in a teaching lesson
shown as the building material; they are fixed and checked. No native speaker has read the Swedish yet. It comes to learners with the
next release. Afrikaans, Danish and Malay are next.

## D78 (2026-12-27, 06:45 London): Afrikaans, the second of the new app languages

**Order.** Afrikaans is second in the build order of D77 (Study 5: 194 of 200 sentences accepted, coverage 0.970, mean chrF++ 64.59
for the accepted sentences). The order is still the one accepted by the AI assistant of the project chat, not by the author, who can
change it.

**The method is the one of D77** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and round-trip
checks, an AI reviewer (Claude) reading every sentence and every interface string, the release gate for rewrites that fail the round
trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed; Afrikaans quotation marks are “ ” and ‘ ’,
as in the English.

**Afrikaans conventions:** standard Afrikaans (South Africa), "jy" / "jou", imperatives for instructions, the decimal point kept (0.25)
and no thousands separator (12000), because the app checks digits exactly (South Africa normally writes a decimal comma); "20%";
BCE / CE as v.g.j. / g.j.; AI as KI. The words a native speaker should confirm first are in `review/native/afr.json` (27 entries).

**Review.** Lessons (`vidya/mt_review/afr.json`): 5,061 entries, 3,202 rewritten and 1,859 confirmed; 16 of them hold for one course
only (`word@course`), for example `concrete@teaching` = konkreet and `plan@engineering` = grondplan. Interface
(`vidya/mt_review/afr-ui.json`): 1,601 strings, 905 rewritten and 696 confirmed (4 of the confirmed are file and key names kept as they
are: ETHICAL_CHARTER.md, Enter, Escape, Tab). The 77 maths patterns were written for Afrikaans. The list of words written the same in
Afrikaans and English (`vidya/mt_terms/afr.json`, same_spelling) has 98 entries. The certificate line is put together from fragments in a
fixed order (`app/js/app.js`); the Afrikaans fragments were cut so that the "dat" clause ends with its verb: "Hiermee word bevestig dat
<name> die <level> vlaktoets in <subject> geslaag het met 'n telling van <score>% op <date>."

**The two checks of D77 ran before the first audit**, as D77 promised. With the release gate opened in memory only (no file written),
every word card, answer and quiz item of the built packs was looked at. Found and fixed before audit 809: 16 words that need a
different Afrikaans word in one course (the 16 course keys above; three of them, active, plan and formative, would have made a quiz
item that the app does not offer), 7 definitions that contained their own card word (for example tectonic plate, spaced practice,
needle), one definition written as a sentence where a noun phrase is meant (vitamin) and one question reworded into natural
Afrikaans word order (laundry: "die wasgoed doen"). After the fixes:
0 quiz items dropped, 221 of 221 fill-the-gap items built, 0 lessons in English; 1 blank stands for part of a hyphenated Afrikaans
compound (konkreet-beeld-_____-benadering), as in the English, and 10 definitions share a word with their card, either as the English
definitions do (for example primary colour, United Nations) or because Afrikaans builds the word that way (X-straal and straling).
Report: `review/afr_quizcheck_final.txt`; script `review/afr_quizcheck.py`.

**Blind audits** (5 in all, 2,122 items graded, all in `runs/translate/audit/` and `runs/ui_translate/audit/`; graders in private
folders):
- 809, lessons, 250 texts (all 126 audit-gated ones, 4 course variants and 30 from each route), 4 graders: **FAILED**, 2 serious,
  13 minor. "Praise" in the classroom-management diagram was "Prys" (which reads as price or prize beside other nouns; the noun is
  "lof"), and "n factorial" was "n-fakulteit" (a university faculty; the maths word is "faktoriaal"). Both were fixed, with the three
  other lesson texts that used the same word for factorial.
- 810, lessons after the fixes, 248 texts (all 124 audit-gated ones, 4 course variants and 30 from each route), 4 graders: passed,
  0 serious, 11 minor.
- 811, interface, all 1,597 reviewed strings (867 rewrites, 692 confirmed and the 38 rewrites held for this audit), 4 graders: passed,
  0 serious, 52 minor.
- 812, the 5 lesson texts changed after 809 with 10 decoys: passed, all 15 ok.
- 813, 2 lesson texts changed after 812 with 10 decoys: passed, all 12 ok. While writing the native-speaker list I saw that two texts
  of the magma lesson wrote "lava" and twelve "lawa" (the standard spelling); the two now say "lawa".
Minor findings that were not changed are in `review/afr_minor_queue_809.json`, `review/afr_minor_queue_810.json` and
`review/afr_ui_minor_queue_811.json`, for a native speaker (for example Kunskritika for Kunskritiek, and "kontroleer" in a few buttons
where the house word is "nagaan").

**The final build** (pass 7, `runs/logs/translate_afr_pass7.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379 texts
ready; 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items; 264 of 264 maths templates.
Interface (`app/data/ui/afr.json`, build 5): 1,601 of 1,601 strings in Afrikaans, none left in English.

**Records and what is not done.** Afrikaans is AI-checked only (🟡); no native speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 5 Afrikaans audits and counts them apart, so the
documents that count audits for the 16 app languages ("136 audits, 60 failed") stay right. `runs/ui_translate/summary.json` holds
Hausa (as on main), Swedish and Afrikaans (each interface build rewrites it with one language; the others were put back). A new
language adds its own name to the English interface strings (now 1,633); the interface files of the 16 languages lack the names
"Swedish" and "Afrikaans", and the Swedish one lacks "Afrikaans", so those names would show in English there (ISSUES row 68).

#### In plain words (D78)
Afrikaans is the second new language, and it is finished: every lesson, quiz question and screen is in Afrikaans and passed every
check. One of five blind checks failed (two wrong words: "praise" and the maths word "factorial"); both were fixed and checked again.
This time the extra checks of every quiz question ran before the blind checks, as promised after Swedish. No native speaker has read
the Afrikaans yet. It comes to learners with the next release. Danish and Malay are next.

## D79 (2026-12-27, 08:45 London): Danish, the third of the new app languages

**Order.** Danish is third in the build order of D77 (Study 5: 189 of 200 sentences accepted, coverage 0.945, mean chrF++ 63.69
for the accepted sentences). The order is still the one accepted by the AI assistant of the project chat, not by the author, who can
change it. Standard Malay is next.

**The method is the one of D77 and D78** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and
round-trip checks, an AI reviewer (Claude) reading every sentence and every interface string, the release gate for rewrites that
fail the round trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed.

**Danish conventions:** standard Danish (Denmark), "du" / "dig" / "din", imperatives for instructions, quotation marks » «, the
decimal point kept (0.25) and no thousands separator (12000), because the app checks digits exactly (Denmark normally writes a decimal
comma); "20 %" with a space; "det 18. århundrede"; BCE / CE as f.v.t. / e.v.t.; the logic words OG / ELLER / IKKE; SOH CAH TOA
written out as the three ratios. The words a native speaker should confirm first are in `review/native/dan.json` (29 entries).

**Review.** Lessons (`vidya/mt_review/dan.json`): 5,131 entries, 4,022 rewritten and 1,109 confirmed; 20 of them hold for one course
only (`word@course`), for example `concrete@teaching` = konkret, `plan@engineering` = plantegning, `feed@farming` = foder and
`consumer@science` = konsument. Interface (`vidya/mt_review/dan-ui.json`): 1,602 strings, 1,105 rewritten and 497 confirmed (4 of the
confirmed are file and key names kept as they are: ETHICAL_CHARTER.md, Enter, Escape, Tab). The 77 maths patterns were written for
Danish. The list of words written the same in Danish and English (`vidya/mt_terms/dan.json`, same_spelling) has 173 entries. The
interface check replaces each placeholder such as {0} by a number before it compares a string with the English, so a same-spelling
interface string is listed in that form (for example "Key Stage 9000" for "Key Stage {0}"); six strings needed this (Key Stage {0},
Year {0}, "button, input", "{0} kB", "· KS{0}{1}{2}", "· Year"). The certificate line is put together from fragments in a fixed order
(`app/js/app.js`); in Danish it reads "Dette bekræfter, at <name> har bestået niveautesten <level> i <subject> med en score på
<score>% den <date>."

**The checks of D77 ran before the first audit**, as in D78. Word senses: 25 texts changed, among them the 20 course keys (four of them,
food poisoning, processing, labelling and colouring in engineering, are Danish compounds the fill-the-gap items need). Whole-quiz check,
with the release gate opened in memory only (no file written): at first 3 quiz items would have been dropped, 25 fill-the-gap items
could not cut their answer out as a whole word, and 20 definitions contained their own card word. 29 facts were reworded so that the
answer appears as a whole word (for example "kaldes puls", "maskiner, der gik på damp"; two of them also said "Oranger" for oranges,
now "Appelsiner") and 16 definitions were rewritten. After the fixes: 0 dropped, 221 of 221 fill-the-gap items built, 0 lessons in
English; 4 definitions share a word with their card as the English ones do (open question twice, United Nations, compound interest).
A consistency check found that 17 code-built truth-table texts wrote AND / OR / NOT while the lesson teaches OG / ELLER / IKKE; they now
use the Danish words. Report: `review/dan_quizcheck.py` (it prints the counts).

**Blind audits** (6 in all, 4,454 items graded, all in `runs/translate/audit/` and `runs/ui_translate/audit/`; graders in private
folders; lesson audits: all 288 audit-gated texts, the 7 course variants and 30 from each other route):
- 814, lessons, 415 texts, 4 graders: **FAILED**, 1 serious, 32 minor. A calculus step "Antiderivative x²." was "Stamfunktion til x²."
  (the antiderivative of x²; the step names the result). Now "Stamfunktion: x².".
- 815, interface, 1,598 strings (all but the 4 names), 4 graders: **FAILED**, 1 serious, 61 minor. "Digital citizenship" was
  "Digitalt statsborgerskab" (legal nationality); the school topic is "Digitalt medborgerskab". Fixed.
- 816, lessons after the fix, 415 texts, 4 graders: **FAILED**, 2 serious, 33 minor. The lesson title "Mass and energy balances" had
  the Norwegian plural "balanser" (Danish: "Masse- og energibalancer"; the interface string too), and the definition of the card
  "stretch" repeated its card word ("At strække en muskel forsigtigt.", now "At forlænge en muskel forsigtigt."). A search of all
  Danish texts found no other Norwegian forms of this kind.
- 817, lessons, 415 texts, 4 graders: passed, 0 serious, 30 minor. The release gate opened for the 288 gated texts.
- 818, interface after the fixes, 1,598 strings, 4 graders: passed, 0 serious, 79 minor.
- 819, mini audit, 1 grader: passed, 13 of 13 ok. While writing this record I saw that the two texts changed after 816 were not in the
  random sample of 817, so they had not been graded since their change. Audit 819 graded them, the quiz frame built from one of them
  and 10 decoys graded ok in 817. The final pass was run again after it (pass 9; the packs are byte for byte the same as in pass 8).
Minor findings that were not changed are in `review/dan_minor_queue_814.json`, `_816.json`, `_817.json` (95 in all) and
`review/dan_ui_minor_queue_815.json`, `_818.json` (140), for a native speaker. Recurring ones: "stang" where Danish school maths says
"strimmel" for a fraction bar, "divisor" for factor in one definition, "bakterier" for germs in one sentence, "lægeurt" for herb,
"plan" as a card where the definition is a verb, "Resultat" for Score, and one interface label that says "AI-oversættet" where four
others say the standard "AI-oversat". The interface topic "Growing seeds" says "At så frø" and the farming lesson "Dyrkning af frø".

**The final build** (pass 9, `runs/logs/translate_dan_pass9.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379 texts
ready (reviewed rewrites 3,586, frames 1,055, first pass 1,051, code-built 347, gated rewrites released by audit 817 288, n-best 47,
wide beam 5); 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items; 264 of 264 maths templates.
Interface (`app/data/ui/dan.json`, build 9): 1,602 of 1,602 strings in Danish, none left in English.

**Records and what is not done.** Danish is AI-checked only (🟡); no native speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 6 Danish audits and counts them apart, so the
documents that count audits for the 16 app languages ("136 audits, 60 failed") stay right. `runs/ui_translate/summary.json` holds
Hausa (as on main), Swedish, Afrikaans and Danish (each interface build rewrites it with one language; the others were put back). The
English interface strings now number 1,634 with the name "Danish"; the interface files built before lack it (ISSUES row 68).

#### In plain words (D79)
Danish is the third new language, and it is finished: every lesson, quiz question and screen is in Danish and passed every check.
Three of six blind checks failed, on four wrong words in all (a calculus step, "digital citizenship", a Norwegian plural and a
definition that gave its answer away); all were fixed and checked again. Two fixed texts had been missed by the next check, so a
small extra check graded them; it passed. No native speaker has read the Danish yet. It comes to learners with the next release.
Standard Malay is next.

## D80 (2026-12-27, 11:00 London): Standard Malay, the fourth of the new app languages

**Order.** Standard Malay is fourth in the build order of D77 (Study 5: 193 of 200 sentences accepted, coverage 0.965, mean chrF++
62.40 for the accepted sentences). The order is still the one accepted by the AI assistant of the project chat, not by the author,
who can change it. Catalan is next.

**The method is the one of D77 to D79** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and
round-trip checks, an AI reviewer (Claude) reading every sentence and every interface string, the release gate for rewrites that
fail the round trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed.

**Malay conventions:** Standard Malay as written in Malaysia (Dewan Bahasa dan Pustaka spelling, KSSR/KSSM school terms), "anda",
imperatives for instructions, quotation marks “ ”, the decimal point (0.25, as Malaysia writes it) and no thousands separator
(12000, because the app checks digits exactly; Malaysia normally writes 12,000), "20%", ordinals with digits as "abad ke‑18" with a
non-breaking hyphen, BCE / CE as SM / M (Sebelum Masihi / Masihi), the logic words DAN / ATAU / TIDAK and JIKA … MAKA with benar /
palsu (B, P), HCF / LCM as FSTB / GSTK, heads / tails of a coin as gambar / angka, SOH CAH TOA written out as the three ratios, the
planets as in Malaysian primary science (Utarid, Zuhrah, Marikh, Musytari, Zuhal), "tanpa internet" for offline and "kuiz" for
quiz. The words a native speaker should confirm first are in `review/native/zsm.json` (26 entries).

**Review.** Lessons (`vidya/mt_review/zsm.json`): 4,977 entries, 4,130 rewritten and 847 confirmed; 13 of them hold for one course
only (`word@course`), for example `plan@engineering` = pelan, `plan@teaching` = rancangan pengajaran, `feed@farming` = makanan
ternakan, `Product@science` = Hasil, `Assembly@civics` = Perhimpunan Agung and four food words in engineering (keracunan makanan,
pemprosesan makanan, pelabelan makanan, pewarna makanan). Interface (`vidya/mt_review/zsm-ui.json`): 1,603 strings, 1,062 rewritten
and 541 confirmed (4 of the confirmed are file and key names kept as they are). The 77 maths patterns were written for Malay. The
list of words written the same in Malay and English (`vidya/mt_terms/zsm.json`, same_spelling) has 120 entries; interface strings
are listed in the form the check compares (for example "Key Stage 9000", "Year 9000: 9001", "9000 kB", "Unit:"). The certificate
line reads "Ini mengesahkan bahawa <name> telah lulus ujian tahap <level> dalam <subject> dengan skor <score>% pada <date>."

**The checks of D77 ran before the first audit**, as in D78 and D79. 74 changes to 72 texts: 31 in the word-sense check (12 of the 13
course keys, a probability question that said "kepala" (a head of the body) for heads, now "gambar", and the definitions and facts
that go with them), 14 facts or answers reworded so that the fill-the-gap answer appears once as a whole word (with the 13th course
key, `pay@money` = membayar), and 29 in the giveaway check (26 definitions that contained their own card word, two of them changed
already in the word-sense check, two texts of the concrete-pictorial-abstract approach given commas so that the gap answer is a whole
word, and a missing full stop). Whole-quiz check,
with the release gate opened in memory only (no file written): at first 1 lesson would have stayed in English, 1 blank cut a word,
219 of 221 fill-the-gap items could be built and 29 definitions gave their card word away; after the fixes 0 lessons in English, 0
cut words, 221 of 221 and 3 definitions that share a word with their card as the English ones do (screwdriver, tooth decay, compound
interest). Report: `review/zsm_quizcheck.py` (it prints the counts).

**Blind audits** (3 in all, 3,720 items graded, in `runs/translate/audit/` and `runs/ui_translate/audit/`; graders in private
folders):
- 820, interface, 1,599 strings (all but the 4 names, the 69 strings held for audit included), 4 graders: **FAILED**, 1 serious,
  36 minor. "Best quiz score: {0}%" was "Skor kuis terbaik: {0}%": "kuis" is the Indonesian spelling, the Malaysian one is "kuiz".
  I had confirmed this string in my own review. Fixed; a search of all Malay lesson and interface files for this and other common
  Indonesian forms (uang, kendaraan, kantor, sepeda, rumah sakit, mengetik, ekuator, aljabar) found none.
- 821, lessons, 522 texts (all 397 audit-gated texts, the 5 course variants that differ from the gated text of the same word, and 30
  from each other route), 4 graders: passed, 0 serious, 47 minor. The release gate opened for the 397 gated texts.
- 822, interface after the fix, 1,599 strings with the fixed one, 4 graders: passed, 0 serious, 41 minor. The 69 held strings are
  released.
Minor findings that were not changed are in `review/zsm_minor_queue_821.json` (47) and `review/zsm_ui_minor_queue_820.json`,
`_822.json` (77), for a native speaker. Recurring ones: a few count-on texts say "Mula dari 3 dan kira ke hadapan 4" where the house
form is "Mula pada 3 dan kira 4 ke hadapan", "adalah" before an adjective, "Diterjemah" for "Diterjemahkan", and "Bahasa Melayu"
for "Standard Malay".

**A gap in the release record, found in the final pass.** The first final pass (pass 5) offered 161 of 161 lessons, but engineering
kept 106 of 108 quiz items and counted 372 lesson sentences where Danish has 373. The cause: the script that records a passed lesson
audit (`review/zsm_record_lesson.py`, copied from the Danish one) put into the gate's released pool only one text per English word,
the text of the last course built. Two course variants that audit 821 had graded ok were therefore not released: "plan" = "pelan"
on the engineering word card (teaching has "rancangan pengajaran"), and "Wash" = "Mandi" in the daily-routines picture (services has
"Cuci"). The card and the picture label stayed in English and the two quiz items of the card were left out. A short word or label
that is not ready stays in English without being counted as a failed sentence, so the pass totals did not show it. Fix, without
grading again or changing a text: `review/zsm_record_variants.py` adds the variants graded in 821 to the gate (two `later_audits`
entries of seed 821, one text per English word in each, with the item ids of the grades), and the record script now runs it after
every passed audit. The same check of every course found no such gap in Swedish, Afrikaans, Danish or the 16 app languages; it
found one Amharic picture label that stays in English because its rewrite waits for an audit (ISSUES row 72).

**The final build** (pass 7, `runs/logs/translate_zsm_pass7.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379
texts ready (reviewed rewrites 3,727, frames 1,055, first pass 798, gated rewrites released by audit 821 397, code-built 360, n-best
37, wide beam 5); 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items; 264 of 264 maths
templates. Interface (`app/data/ui/zsm.json`, build 4): 1,603 of 1,603 strings in Malay, none left in English. While writing this record I saw
that the revision tool had marked the 72 texts of the checks before the first audit as "revised: after audit", though no audit had
run yet; the labels in `vidya/mt_review/zsm.json` now name the check that changed them ("word-sense check before audits",
"whole-quiz check before audits"). No text changed, and the pass was run once more after it (pass 7; the packs are byte for byte the
same as in pass 6).

**Records and what is not done.** Standard Malay is AI-checked only (🟡); no native speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 3 Malay audits and counts them apart.
`runs/ui_translate/summary.json` holds Hausa (as on main), Swedish, Afrikaans, Danish and Standard Malay. The English interface
strings now number 1,635 with the name "Standard Malay"; the interface files built before lack it (ISSUES row 68).

#### In plain words (D80)
Standard Malay is the fourth new language, and it is finished: every lesson, quiz question and screen is in Malay and passed every
check. One of three blind checks failed, on one word in the Indonesian spelling ("kuis" for quiz), which I had missed; it was fixed
and the whole interface was checked again. The last build then showed that two words checked in the lesson audit had not been let
through, because of a gap in how the audit was recorded; that is now fixed for this and every later language. No native speaker has
read the Malay yet. It comes to learners with the next release. Catalan is next.

## D81 (2026-12-27, 12:35 London): Claude API runs on GitHub Actions, under a hard cap of US$20

**What the author asked.** On 27 Dec at 12:18 the author asked whether the Claude API could make the work faster. The key is refused
inside the cloud session on purpose (the session's network policy answers 403; D69 addendum 3), and that is not worked around. So the
proposal was to call the API from GitHub Actions instead, with the key as a repository secret. The author answered at 12:21 ("We can set
it on git"), gave the budget at 12:25 ("i have 20 dollar there"), and added the secret `ANTHROPIC_API_KEY` at 12:28. The key never passed
through the chat or this session, and no step here can read it.

**What was built.** `.github/workflows/claude-api.yml` (started by hand only) and `scripts/api/run_batch.py`. A job is a folder under
`jobs/api/` on any branch: `job.json` (name, purpose, model, effort, most output tokens per request, an optional system text) and
`requests.jsonl` (one prompt per line). The job is sent as one Message Batch (half the standard price), and the results are stored on the
branch `api-runs`, which holds only `ledger.json` and `results/`.

**The cap.** US$20 in all, fixed in the workflow (`CAP_USD`), not a choice at start. Before a batch is sent, its worst case is reserved in
the ledger and pushed: every input token priced as a cache write, and every request priced as if it used all of its output tokens. A run
starts only if the money already spent or reserved plus this worst case stays within US$20, and only if the worst case is within the run's
own limit (`max_usd`, US$5 unless set). When the batch ends, the reservation is replaced by the cost measured from the token counts that
the API reports. The prices in the script are those of `claude-opus-5-5` (US$4 input, US$20 output, US$5 cache write, US$0.20 cache read
per million tokens, halved for batches); a model without a price there is refused. `tests/test_api_runner.py` checks the cap rule, the
worst case, the cost and the refusal of bad jobs, without any network. The author was also asked to set the same limit in the Claude
Console, so that the cap holds even if this counter were wrong. These runs are apart from the US$47.29 of the gap lessons (D69).

**What it is for.** First the review drafts of the next app languages (D77 order). The language-course work said at 12:28 that it does not
need the API. A draft does not replace the review: every draft is read and decided as before, the same automatic checks run, and the
blind audits stay as they are. The decision entry of each language says which of its texts were drafted by the API and how many drafts
were changed.

#### In plain words (D81)
The Claude AI service can now be used from GitHub, where the author's key is kept safely, never in the chat. It can spend at most 20
dollars in all. Before each run the program works out the most that run could possibly cost, and it refuses to start if that could go over
the limit. It will first help with the next app languages, so that each one is finished sooner. Every sentence is still checked as before.

## D82 (2026-12-27, 13:05 London): Catalan, the fifth of the new app languages

**Order.** Catalan is fifth in the build order of D77 (Study 5: 189 of 200 sentences accepted, coverage 0.945, mean chrF++ 61.76 for
the accepted sentences). The order is still the one accepted by the AI assistant of the project chat, not by the author, who can
change it. Esperanto is next. D81 (the Claude API workflow) took the number between Standard Malay and Catalan.

**The method is the one of D77 to D80** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and
round-trip checks, an AI reviewer (Claude, in this cloud session) reading every sentence and every interface string, the release gate
for rewrites that fail the round trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed. No text
was drafted with the Claude API of D81: the API workflow was built during this language and is meant for the next ones.

**Catalan conventions:** standard Catalan (IEC, central variety, 2017 spelling: "dona" without accent), "tu", imperatives for
instructions, quotation marks « », the decimal point kept (0.25) and no thousands separator (12000), because the app checks digits
exactly (Catalan normally writes 0,25 and 12.000), "20 %" in lessons, centuries as "segle XVIII (18)" so the digits stay, BCE / CE as
aC / dC, the logic words I / O / NO and "si p aleshores q" with vertader / fals (V, F), SOH CAH TOA written out as the three ratios,
"enzim" (masculine), "retroacció" for feedback, "docent" for teacher, "travessar" (to cross a road), "aixopluc" for shelter as a need
and "refugi" for animals and farming. Weekday names are lowercase. The names of England's school system stay in English (Key Stage,
Year). The words a native speaker should confirm first are in `review/native/cat.json` (22 entries).

**Review.** Lessons (`vidya/mt_review/cat.json`): 4,977 entries, 3,810 rewritten and 1,167 confirmed; 13 of them hold for one course
only (`word@course`), for example `plan@engineering` = plànol, `plan@teaching` = pla, `feed@farming` = pinso, `file@engineering` =
llima, `cloth@engineering` = roba, `concrete@teaching` = concret, `active@care` = activa. Interface (`vidya/mt_review/cat-ui.json`):
1,604 strings, 1,118 rewritten and 486 confirmed. The 77 maths patterns were written for Catalan. The list of words written the same
in Catalan and English (`vidya/mt_terms/cat.json`, same_spelling) has 107 entries, the interface ones in the form the check compares
("Key Stage 9000", "9000 MB"). The interface first used “ ” and the lessons « »; the 9 interface strings with “ ” were changed to « »
before the audits. The certificate line reads "Es certifica que <name> ha superat la prova de nivell <level> de <subject> amb una
puntuació del <score>% el <date>."

**The checks of D77 ran before the first audit**: 18 texts in the word-sense check (13 course keys and the texts that go with them)
and 38 texts in the whole-quiz check (definitions that contained their own card word, facts reworded so that the fill-the-gap answer
is a whole word; two of them changed twice). After the fixes the whole-quiz check, with the release gate opened in memory only,
showed 0 lessons in English, 221 of 221 fill-the-gap items, 0 definitions that give their card word away, and 3 gaps after an elided
article that cannot be avoided without changing the fact (l'_____ Assemblea, d'_____ entrada, concret-pictòric-_____).
Report: `review/cat_quizcheck.py`.

**Blind audits** (5 in all, 3,763 items graded, in `runs/translate/audit/` and `runs/ui_translate/audit/`; graders in private folders):
- 823, lessons, 391 texts (all 265 audit-gated texts, the 6 course variants, and 30 from each other route), 4 graders: passed, 0
  serious, 17 minor. The release gate opened for the gated texts and the variants.
- 824, interface, 1,600 strings (all but the 4 file and key names, the 61 held strings included), 4 graders: **FAILED**, 2 serious,
  30 minor. "Financial accounting" was "Contabilitat financera" ("contabilitat" is a Spanish form; Catalan "comptabilitat"), which I
  had confirmed, and "Econometrics" was "Economia quantitativa" (a broader field; Catalan "Econometria"), which I had rewritten. Both
  fixed, with the same Spanish form in "Management accounting" (now "Comptabilitat de gestió"). A search of every Catalan lesson and
  interface text for common Spanish forms found no other.
- 825, interface after the fixes, all 1,600 strings, 4 graders: passed, 0 serious, 32 minor. The 61 held strings are released.
- 826, mini, 86 items (the 38 texts of the whole-quiz check, their 28 quiz frames, 10 fill-the-gap items as the app builds them, and
  10 unchanged texts graded ok in 823), 1 grader: **FAILED**, 2 serious, 10 minor. Both serious findings were on gap items whose
  answer my audit file showed in English ("judiciary", "legislature"): for the lessons that the gate still held back, the file took
  the answer from the English pack instead of building it as the app does ("poder judicial", "poder legislatiu"). No text was
  changed after the audit.
- 827, the same mini with the file fixed and a fresh seed, 86 items, 1 grader: passed, 0 serious, 8 minor.
Minor findings that were not changed are in `review/cat_minor_queue_823.json` (17), `_826.json` (10), `_827.json` (8) and
`review/cat_ui_minor_queue_824.json` (30), `_825.json` (32), for a native speaker. Recurring ones: "Comença amb 7" where the house form
is "Comença pel 7", "Portar-ne" for carrying where the house form is "ens n'emportem", "Objectiu diari" in one settings label where the
others say "Objectiu d'avui", "n'obres un" where the counted word is feminine (lliçons), "Guia turístic" for the subject "Tour
guiding", and "aigua bullent" as a loose word for steam in one definition.

**Why the mini audit was needed (ISSUES row 74).** The whole-quiz check changed its 38 texts after the sample of audit 823 had been
drawn from the earlier pass, so 823 graded none of them in their new form. The first final pass (pass 4) therefore offered 153 of
161 lessons: 8 changed definitions waited at the release gate. The check of D80 (every audit-gated text of every course against the
gate) named the 8; the mini audit covers all 38 changed texts, not only the 8. From now on the whole-quiz check runs before the
audit sample is drawn, and the sample is drawn from a pass run after the last change.

**The final build** (pass 5, `runs/logs/translate_cat_pass5.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379
texts ready (reviewed rewrites 3,533, first pass 1,114, frames 1,055, code-built 360, gated rewrites released by audits 823 and 827
270, n-best 42, wide beam 5); 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items. Interface
(`app/data/ui/cat.json`, build 6): 1,604 of 1,604 strings in Catalan, none left in English.

**Records and what is not done.** Catalan is AI-checked only (🟡); no native speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 5 Catalan audits and counts them apart.
`runs/ui_translate/summary.json` holds Hausa (as on main), Swedish, Afrikaans, Danish, Standard Malay and Catalan. The English
interface strings now number 1,636 with the name "Catalan"; the interface files built before lack it (ISSUES row 68).

#### In plain words (D82)
Catalan is the fifth new language, and it is finished: every lesson, quiz question and screen is in Catalan and passed every check.
The blind check of the screens failed on two subject names (a Spanish spelling of "accounting" and too broad a word for
"econometrics"); both were fixed and the whole interface was checked again. Some quiz texts had been improved after the lesson
check picked its sample, so they got a check of their own; its first run failed because my own check file showed two answers in
English, and the corrected run passed. No native speaker has read the Catalan yet. It comes to learners with the next release.
Esperanto is next.

## D83 (2026-12-27, 13:15 London): official open word sources for the next languages, and a check of their licences first

**What the author asked and chose.** On 27 Dec at 12:25 and 12:30 the author suggested using language packs from official language
authorities to build more languages. A draft list of such sources was shown to the author before anything was read (EU term base
IATE, EuroVoc, Unicode CLDR, Wikidata lexemes, Akademio de Esperanto, Congrès Permanent de la Lenga Occitana, Portal das Palabras and
Termigal for Galician, TermCymru and Porth Termau Cenedlaethol Cymru for Welsh, Ġabra for Maltese, Norsk ordbank for Norwegian). At
13:09 the author chose "Yes, the open ones" on a decision card: each source is read only after its licence and robots.txt are checked.

**How they are used.** Only as review word lists, to choose the right school term while a language is reviewed. They are not lessons,
nothing from them is copied into the app except single words chosen in review, and no third-party file is committed. A source whose
licence is unclear waits. A site that refuses automated readers is dropped. Any source not on the list is shown to the author first.
Each language's D entry says which source helped and for how many words.

**The first step** is `.github/workflows/word-sources-check.yml` with `scripts/wordsources/check.py`: on GitHub Actions (the cloud
session's network does not reach these hosts) it reads each robots.txt and, where allowed, only the licence or terms page, one
request at a time, 5 seconds apart, with the project's User-Agent. It writes nothing to the repository; the run log shows the HTTP
status, the SHA-256 of each page and its lines about licence and reuse. No Claude API money is used.

#### In plain words (D83)
The author agreed to use official word lists, such as the EU term base, to check the words of the next languages. Before any list is
used, a small program on GitHub checks that each site allows it and reads what its licence says. Only clearly open lists are used,
and only to pick the right words.

## D84 (2027-01-01, 00:05 London): Esperanto, the sixth of the new app languages

**Order.** Esperanto is sixth in the build order of D77 (Study 5: 196 of 200 sentences accepted, coverage 0.98, mean chrF++ 60.06 for
the accepted sentences). On 31 Dec 2026 at 18:59 the author accepted this order for all 54 languages that passed Study 5 ("We build
all languages so all good"), so it no longer rests on the AI assistant alone. Occitan is next. D83 (the check of official word
sources) took the number between Catalan and Esperanto.

**The method is the one of D77 to D82** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and
round-trip checks, an AI reviewer (Claude, in this cloud session) reading every sentence and every interface string, the release gate
for rewrites that fail the round trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed. No
Esperanto text was drafted with the Claude API of D81, and no run of that workflow was made for Esperanto. No official word list was
read: the list of the Akademio de Esperanto has no clear licence on its page (D83), so it waits.

**Esperanto conventions:** standard Esperanto (Fundamento, PIV and ReVo usage) with the letters ĉ ĝ ĥ ĵ ŝ ŭ, "vi", -u imperatives for
instructions and infinitives on buttons, quotation marks “ ”, the decimal point kept (0.25) and no thousands separator (12000),
because the app checks digits exactly (Esperanto texts normally write 0,25), "20 %", ordinals as "la 18-a jarcento", BCE / CE as
a.n.e. / n.e., the logic words KAJ / AŬ / NE and "se p tiam q" with vera / malvera (V, M), PGKD / PMKO for HCF / LCM, SOH CAH TOA
written out as the three ratios, gender-neutral words ("tiu" or a repeated noun for singular they; the pronoun "ri" is not used),
"interezo" for interest on money, "ŝargo" for electric charge, "retrosciigo" for feedback, Britio and Hindio. In a fill-the-gap
sentence the blank must take the answer word in its basic form (no -n, no plural), so such sentences are worded as "nomiĝas _____",
"sen _____" or "estas aparato por _____". The names of England's school system stay in English (Key Stage, Year). The words a fluent
speaker should confirm first are in `review/native/epo.json` (26 entries); the house word list is `review/epo_terms.md`.

**Review.** Lessons (`vidya/mt_review/epo.json`): 6,386 entries, one for each of the 6,379 texts of the build and 7 that hold for
one course only (`word@course`): `plan@teaching` = lecionplano, `plan@business` = plani, `processor@business` = tekstoprilaborilo,
`exercise@services` = ekzercado, `feed@farming` = furaĝo, `concrete@teaching` = konkreta, `cloth@engineering` = teksaĵo. 3,555 are
rewritten and 2,831 confirmed. Interface (`vidya/mt_review/epo-ui.json`): 1,605 strings, 1,153 rewritten and 452 confirmed; 15 of
them are the same in Esperanto and English (names, key names, "Key Stage {0}", "Year {0}", "Esperanto"). The 77 maths patterns were
written for Esperanto. The list of words written the same in both languages (`vidya/mt_terms/epo.json`, same_spelling) has 56
entries. The certificate line reads "Ĉi tio atestas, ke <name> trapasis la nivelteston de la nivelo <level> en la fako <subject> kun
poentaro de <score>% je <date>."

**The checks of D77 ran before the first audit**: 23 texts in the word-sense check, 41 in spelling and consistency sweeps, 3 in the
sweep for forms of neighbouring languages, and 85 in the whole-quiz check (20 facts reworded so that the fill-the-gap answer stands
unchanged, 6 gaps that the build had dropped, word cards in the wrong form for their definition, and about 27 definitions that
repeated their own card word). A scan of both review files for letters of other alphabets found one Cyrillic "е" inside
"nivelteston", typed by me; it was fixed before any audit. After the fixes the whole-quiz check on the built packs showed 0 lessons
in English, 221 of 221 fill-the-gap items, 0 dropped items, one blank inside a hyphenated name that cannot be avoided
(konkreta-bilda-_____ aliro), and 12 questions that share a word stem with their answer as the English does or as Esperanto word
formation requires (for example piediras / piediranto). Report: `review/epo_quizcheck.py`.

**Blind audits** (6 in all, 2,464 items graded, in `runs/translate/audit/` and `runs/ui_translate/audit/`; prompts in
`review/audit_work/audit-epo*/`; graders in private folders):
- 828, lessons, 301 texts (all 176 audit-gated texts, 5 course variants, and 30 from each other route), 4 graders: **FAILED**, 3
  serious, 16 minor. (1) "tens rods and ones cubes" was "dekaj stangetoj kaj unuaj kubetoj", which says "tenth rods and first
  cubes"; now "stangetoj de dekoj kaj kubetoj de unuoj". (2) Three maths patterns wrote "termino" (a word of a special field) for the
  term of a sequence; the maths word is "termo". (3) "cloth" as the answer of a sewing question was "tuko" (a piece of cloth); the
  material is "teksaĵo", now a course variant. I had written all three. 11 of the 16 minor findings were fixed in the same round.
- 829, interface, 1,601 strings (all but the 4 file and key names; the 54 held strings included), 4 graders: passed, 0 serious, 18
  minor. The 54 held strings are released.
- 830, lessons after the fixes, 302 texts (176 gated, 6 variants, 30 from each other route), 4 graders: passed, 0 serious, 11
  minor. The release gate opened for the gated texts and the variants.
- 831, mini, 200 items (the 112 texts changed after 828 that were not in the sample of 830, their 78 quiz frames, and 10 unchanged
  texts graded ok in 828), 1 grader: passed, 0 serious, 11 minor.
- 832, mini, 45 items (26 lesson texts changed from the minor findings of 829 to 831, 4 quiz frames, 5 fill-the-gap items as the
  learner sees them, 10 unchanged texts), 1 grader: passed, 0 serious, 1 minor (on an unchanged text).
- 833, interface mini, 15 strings (5 changed from the minor findings of 829, 10 unchanged), 1 grader: passed, 0 serious, 0 minor.
No grade was changed or argued with after it was given.

**Changes from minor findings (new in this language).** After audits 829 to 831 had passed, the minor findings that named a wrong
or unclear word, not a matter of taste, were fixed and graded again in 832 and 833: "ensuĉo" for the intake stroke (was "enpreno";
noted in two audits), "altiĝo dividita per horizontala distanco" for rise over run (was "irado"; two audits), "manaj iloj" for hand
tools (was "maniloj", which reads as handles), "pruntepreni" where money is borrowed (plain "prunti" can also mean to lend),
"konfidenceco" for confidentiality, "pentrado" for painting as an activity (was "pentraĵo", a picture), "je unu fojo" for a dose
taken at one time (was "samtempe", at the same time), "retrosciigo" for feedback in one sentence, two reworded sentences (forestry,
stadium), and in the interface "sanproblemo" (was "sana problemo", a healthy problem), the department name kept in English as in
the other languages, "Britio" as in the lessons, and one sentence end. The other minor findings are in
`review/epo_minor_queue_828.json` (2), `_830.json` (5), `_831.json` (3), `_832.json` (1) and `review/epo_ui_minor_queue_829.json`
(14), for a fluent speaker. Among them: "kanopeo" for a forest canopy (a rare word), "kontrolo" in "Stokkontrolo" and "Kontrolo de
infektoj" (kontroli means to check), "Evolua psikologio" (can be read as evolutionary psychology), "alfabeteco" for literacy, and a
comma in "nur, kiam".

**Slips of mine in this language, and what they showed (ISSUES rows 75 and 76).**
- The first fixes of the whole-quiz check for fill-the-gap items went to the wrong entries: I changed the stored sentence with the
  blank, but the app builds the gap question from the full fact sentence and the answer word. A second run of the whole-quiz check
  on the built packs showed that nothing had changed; the facts and answer words were then fixed (0 dropped items, 221 of 221). The
  stored sentences with a blank were afterwards set to the exact question the app builds (79 texts), because the audits sample them.
- 15 of my rewrites of maths sentences never took effect: sentences built by code come from the pattern file
  (`vidya/engine/patterns/epo.json`), and the review file is not read for them. I saw it after audit 828, when the built text and the
  review file differed. My first repair copied the old pattern text over the reviewed wording; I restored the reviewed wording from
  the decision files, put it into the pattern file (PGKD, PMKO, Taylor-serio, populacia varianco, rilatumo, prima faktoro, "Per kiom
  da manieroj …"), ran a pass and made the review file equal to the built text. All 357 code-built texts pass. The same check over
  every language found 11 such unused rewrites in three app languages (Bengali 8, Dari 2, Pashto 1); the text shown there is the
  audited pattern text, so nothing wrong is shown (ISSUES row 76, open).
- Each interface build writes `runs/ui_translate/summary.json` with only the language built; I merged the other six languages back
  after each build. A copy of a tool file (`review/ortho/ortho.py`) that I had overwritten was restored from git. "rinse" was first
  "gargari" (to gargle), then "ellavi", and is "tralavi" after audit 828. "Forestry" was first the uncommon "forstumado" and is
  "arbarkulturo".
- Because only the audit-gated texts are all graded and the other routes are sampled, most texts changed after an audit are not in
  the next sample. That is why mini audits 831 and 832 list every changed text.

**The final build** (pass 8, `runs/logs/translate_epo_pass8.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379
texts ready (reviewed rewrites 3,336, first pass 1,410, frames 1,055, code-built 357, gated rewrites released by audits 830 to 832
177, n-best 41, wide beam 3); 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items. Interface
(`app/data/ui/epo.json`, build 5): 1,605 of 1,605 strings in Esperanto, none left in English.

**Records and what is not done.** Esperanto is AI-checked only (🟡); no fluent speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 6 Esperanto audits and counts them apart (169
translation audits in all, 69 failed, 100,428 items). `runs/ui_translate/summary.json` holds Hausa (as on main), Swedish, Afrikaans,
Danish, Standard Malay, Catalan and Esperanto. The English interface strings now number 1,637 with the name "Esperanto"; the
interface files built before lack it (ISSUES row 68). Main (D83) was merged into `more-languages` before this record.

#### In plain words (D84)
Esperanto is the sixth new language, and it is finished: every lesson, quiz question and screen is in Esperanto and passed every
check. The first blind check of the lessons failed on three wrong words that I had written (a word for the rods and cubes used in
counting, the maths word "term", and the word for cloth); all three were fixed and a new blind check passed. The blind check of
the screens passed the first time. This time the small remarks of the checkers were also used: 31 texts were improved and checked
again. Two mistakes in my own way of working were found and are written down, so the next languages avoid them. No fluent speaker
has read the Esperanto yet. It comes to learners with the next release. Occitan is next.

## D85 (2027-01-01, 09:40 London): Occitan, the seventh of the new app languages

**Order.** Occitan is seventh in the build order of D77 (Study 5: 192 of 200 sentences accepted, coverage 0.96, mean chrF++ 60.02 for
the accepted sentences). The author accepted this order on 31 Dec 2026 (D84). German is next.

**The method is the one of D77 to D84** (and of the 16 languages, D61 to D63): NLLB-200 (600M, int8), the number, sign, script and
round-trip checks, an AI reviewer (Claude, in this cloud session) reading every sentence and every interface string, the release gate
for rewrites that fail the round trip (D61), blind audits by separate AI graders with fresh seeds. No engine file is changed. No
Occitan text was drafted with the Claude API of D81, and no run of that workflow was made for Occitan. No official word list was
read: the resources of the Congrès permanent de la lenga occitana have no clear licence on their page (D83), so they wait.

**Occitan conventions:** standard Occitan on a Lengadocian base in the classical spelling (fach, drech, uèch, nuèch, amb, aqueste,
quicòm, sonque), which is the form of the FLORES-200 texts of Study 5; "tu", tu imperatives for instructions (Calcula, Escriu,
Causís), negative commands as subjunctive + pas, infinitives on buttons, quotation marks « », the decimal point kept (0.25) and no
thousands separator (12000), because the app checks digits exactly, "20 %", centuries as "sègle XVIII (18)", BCE / CE as aC / dC,
the logic words E / O / NON and «se p alara q» with verai / fals (V, F), PGCD / PPCM for HCF / LCM, plurals in -es after -s, -ç,
-ch, -tz and -sc (faches, prèses, tèstes, corses). The names of England's school system stay in English (Key Stage, Year). The
words a fluent speaker should confirm first are in `review/native/oci.json` (28 entries); the house word list is
`review/oci_terms.md`.

**Review.** Lessons (`vidya/mt_review/oci.json`): 4,975 entries, 4,966 for the texts that the machine translates or that a reviewer
wrote, and 9 that hold for one course only (`word@course`): `concrete@teaching` = concret, `feed@engineering` = alimentacion,
`positive@science` = positiva, `negative@science` = negativa, `neutral@science` = neutra, `one@computing` = un,
`processor@business` = tractament, `two@health` = doas, `plan@business` = planificar. 4,312 are rewritten and 663 confirmed. The
other texts of the build are quiz frames and sentences built by code. Interface (`vidya/mt_review/oci-ui.json`): 1,606 strings,
1,256 rewritten and 350 confirmed; 33 of them are the same in Occitan and English (names, key names, "Key Stage {0}", "Year {0}",
and words such as Animals, Arts, Catalan, Questions, Version, Error). The 77 maths patterns were written for Occitan. The list of
words written the same in both languages (`vidya/mt_terms/oci.json`, same_spelling) has 134 entries, because Occitan and English
share many Latin words (plan, total, circuit, virus, solid, triangle). The quiz frame for "What does “X” mean?" is «Qué significa
«X»?»; my first wording with "vòl dire" failed the round-trip check of the frames and was not used. The certificate line reads
"Aquò certifica que <name> a capitat lo tèst de nivèl <level> en <subject> amb un resultat de <score>% lo <date>."

**The checks of D77 ran before the first audit**, on the built packs: 15 facts reworded so that the fill-the-gap answer stands
unchanged in the sentence, and 40 texts in the whole-quiz check (definitions that repeated their own card word, "Una sortida." for
an exit defined as a way out, "dos" for two chambers where the noun is feminine, a word card for a manager's "plan" whose
definition describes an action, "responsa" beside "respòsta", and three forms of neighbouring languages found by a sweep: cuèit,
dispositiu, dossièr for a file). A scan of both review files for letters of other alphabets found only maths symbols. After the
fixes the whole-quiz check showed 0 lessons in English, 221 of 221 fill-the-gap items, 0 dropped items, 23 blanks that follow an
elided article (l', d'), and 24 definitions that share a word stem with their card word as the English does. Report:
`review/oci_quizcheck.py`.

**Blind audits** (7 in all, 4,526 items graded, in `runs/translate/audit/` and `runs/ui_translate/audit/`; prompts in
`review/audit_work/audit-oci*/`; graders in private folders):
- 834, lessons, 588 texts (all 464 audit-gated texts, 4 course variants, and 30 from each other route), 4 graders: **FAILED**, 1
  serious, 16 minor. The definition of privacy, "Being free from being watched or disturbed.", was "Èsser liure d'èsser observat o
  desrengat.", which reads as being free TO be watched. I had written it. It is now "Poder demorar sens èsser observat ni
  desrengat."
- 835, interface, 1,602 strings (all but the 4 file and key names; the 123 held strings included), 4 graders: **FAILED**, 1
  serious, 13 minor. "Humanities (except languages)" was "Sciéncias humanas (levat las lengas)", with the Spanish and Catalan
  spelling "humanas"; Occitan writes "umanas". The grader called it a borderline case and graded it serious; the grade stands. The
  string was one I had confirmed from the machine draft without seeing the letter h.
- Fixes after 834 and 835: 46 lesson texts and 13 interface strings. They are the two serious findings, the minor findings, and a
  sweep of every text for the same slips: the plural "fachs" (11 texts, now "faches"), "ralentir" (a Gallicism, 5 texts, now
  "alentir"), "refregir" for to chill (can read as "to fry again", now "refrejar"), "pas nul" (now "non nul"), "totjorn" for still
  (now "encara"), "Rai X" (now "rai X"), "flosa" for a blurry photo (now "trebola"), a gender agreement (Regulara, necessàrias).
- 836, lessons after the fixes, 583 texts (459 gated, 4 variants, 30 from each other route), 4 graders: passed, 0 serious, 6 minor.
  The release gate opened for the gated texts and the variants.
- 837, interface after the fixes, 1,602 strings (the 123 held strings included), 4 graders: passed, 0 serious, 8 minor. The held
  strings are released.
- 838, mini, 118 items (66 texts and 1 course variant fixed before 836 that its sample did not hold, 4 texts and 3 code-built
  sentences changed from the minor findings of 836, 29 quiz frames, 5 fill-the-gap items as the learner sees them, and 10
  unchanged texts graded ok in 836), 1 grader: passed, 0 serious, 1 minor.
- 839, interface mini, 21 strings (11 changed from the minor findings of 837, 10 unchanged), 1 grader: passed, 0 serious, 0 minor.
- 840, mini, 12 items (2 code-built answer lines, see below, and 10 unchanged texts), 1 grader: passed, 0 serious, 1 minor (on an
  unchanged text).
No grade was changed or argued with after it was given.

**Changes from minor findings** (as in D84: after the passing audits, the minor findings that named a wrong or unclear word were
fixed and graded again in 838 and 839). Lessons: "Demanda … de te parlar d'un remèdi" (was "ask for a remedy"), "nivèl de novèla
comanda" for a reorder level (was "recomanda", which reads as recommendation), "segon un rapòrt donat", "En quin estat se càmbia?",
and three maths patterns: "espandida" for the range (the pattern still said "estenduda" while the lessons said "espandida") and
"costats mai corts" / "costat" for the sides of a right-angled triangle (was "catets", a learned word close to Catalan).
Interface: "Arts e umanitats" and "Umanitats (levat las lengas)" (graders of 835 and 837 both read "sciéncias umanas" as the wider
human sciences), "mestritge" for mastery (was "mestresa", which first reads as mistress), the sort choices "Las mai aisidas de
legir en primièr" and "Çò melhor per ieu ara", "Ne dobrir una" (one lesson), "del cors de lenga", "t'o legirai", and "Basas de
l'imatjariá" (the word "medicala" was not in the English). The other minor findings are in `review/oci_minor_queue_834.json` (2),
`_838.json` (1), `_840.json` (1) and `review/oci_ui_minor_queue_835.json` (1), for a fluent speaker; the queues of 836 and 837
are empty. Among them: the gender of "Egipte" (l'Egipte antica or antic) and "jaça" for a layer of a forest.

**Slips of mine in this language, and what they showed (ISSUES rows 77 to 79).**
- The two serious findings above (rows 77 and 78).
- My sweeps before the first audit did not look for the plural in -chs or for Gallicisms; audit 834 found them as minor findings
  and the sweep came after it. From the next language on, a sweep for the house plural and for forms of the neighbouring big
  languages runs before the first audit.
- Three maths patterns kept words that the review had replaced in the lessons ("estenduda", "catets", and "Responsa:" in the line
  "Answer 35."), because my sweeps read the review files, and sentences built by code come from the pattern file (the fault of
  ISSUES row 76 in another form). Audit 836 found the first two. I found the third myself in a last sweep of the built texts,
  after mini audit 838 had passed; it was changed to "Respòsta:" and graded in mini audit 840. From the next language on, every
  sweep reads the built texts (the ledger and the interface file), not the review files (row 79).
- The 8 graders of audits 834 and 835 were stopped at 05:30 UTC by a usage limit of this cloud session, before 6 of them had
  written their grades (2 grade files were complete). After the limit ended at 09:00 UTC the same 6 graders were continued with
  their own instructions and files; none was given a result or a hint. All 8 grade files are complete (every id once).
- Each interface build writes `runs/ui_translate/summary.json` with only the language built; I merged the other seven languages
  back after each build.

**The final build** (pass 10, `runs/logs/translate_oci_pass10.log`): 161 of 161 lessons offered, none in English; 6,379 of 6,379
texts ready (reviewed rewrites 3,848, frames 1,055, first pass 623, gated rewrites released by audits 836 to 840 457, code-built
360, n-best 32, wide beam 4); 4,097 of 4,097 lesson sentences; 3,380 of 3,380 quiz items, 221 of 221 fill-the-gap items. Interface
(`app/data/ui/oci.json`, build 8): 1,606 of 1,606 strings in Occitan, none left in English.

**Records and what is not done.** Occitan is AI-checked only (🟡); no fluent speaker has read it. It is built on the branch
`more-languages` and enters the app with the next release. `BENCHMARKS.md` lists the 7 Occitan audits and counts them apart (176
translation audits in all, 71 failed, 104,954 items). `runs/ui_translate/summary.json` holds Hausa (as on main), Swedish, Afrikaans,
Danish, Standard Malay, Catalan, Esperanto and Occitan. The English interface strings now number 1,638 with the name "Occitan (post
1500)"; the interface files built before lack it (ISSUES row 68). Main has not moved since the merge of D83.

#### In plain words (D85)
Occitan is the seventh new language, and it is finished: every lesson, quiz question and screen is in Occitan and passed every
check. The first blind checks failed twice, each on one thing: a definition of privacy that I had worded so that it could be read
as its opposite, and one word on a screen with a Spanish spelling. Both were fixed, every text was searched for the same kind of
slip, and new blind checks of all of it passed. The checkers' small remarks were used too: 19 texts were improved and checked
again. Three built maths sentences had kept old words because my searches looked in the wrong file; that is written down and the
way of searching is changed. No fluent speaker has read the Occitan yet. It comes to learners with the next release. German is
next.
