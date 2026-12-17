# Preregistration: Vidya Open: measuring free, open, offline education for every language, and testing a verified tutor

**Status:** DRAFT v0.1, not yet frozen on OSF. To be registered with the OSF Preregistration template. The OSF DOI will be added here after freezing.

**Author:** KEYUR SHAILESHKUMAR PATEL
ORCID: https://orcid.org/0009-0008-5261-043X
Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK
*Conducted independently; not an official Brunel University London project.*

## In plain words

This is the research plan, written down before the final tests are run, so the rules cannot be changed after seeing
the results. It says exactly what we will measure, how, and what counts as success or failure. No people take part: all tests
are done by computer. (The detailed method sections follow; they are written formally on purpose, because other scientists
need to repeat them exactly.)

The two main questions are: does the fact checker keep false facts out, and does it avoid blocking true ones? It is tested on
mistakes we planted ourselves **and** on false claims that other people wrote and professional fact-checkers caught. Most of that
outside test set is locked away now, with a fingerprint, and only opened after this plan is frozen, so the checker cannot be
adjusted to pass it. After the freeze, new courses can be added, but only by the same frozen rules, and their results are always
reported separately.

We also lock away true claims, so we can show the checker does not simply say "no" to everything. And when two countries teach
the same topic, we keep both lessons, show what is the same and what differs, and never quietly drop or merge anything.

Co-authors: three slots reserved; to be added before freezing, with CRediT roles (see AUTHORS.md).

**Human participants:** none. All studies are computational. No personal data is collected; the app stores learner data only on learners' own devices, and none of it is used in this research.

---

## Related work (background, not a method)

*Search protocol (stated so it can be repeated):* a targeted search on 21 Nov 2026 (web search, arXiv, ACL Anthology, publishers'
own pages) for five threads: offline education platforms, multi-source truth discovery, automated fact verification and its
benchmarks, factuality of model-written text, and preregistration in machine learning. It is a scoped review, not a systematic one;
a systematic review is planned before any claim of novelty in a paper. Figures about other projects are their own, with the date read.

1. **Offline open education already works at scale.** Kolibri (Learning Equality) is an open-source, offline-first platform; its
   website reports installations in more than 220 countries and territories (read 21 Nov 2026). UNICEF's Learning Passport, powered
   by Microsoft Community Training, works online, on mobile and offline, and UNICEF reported more than 10 million registered users in
   47 countries (press release, 25 Mar 2025). Kiwix, RACHEL and Internet-in-a-Box distribute offline copies of open collections. Vidya
   Open does not claim priority for the goal; publishing its checked packs into these systems (for example as a Kolibri channel) is a
   natural next step.
2. **Small offline AI tutors.** Hevia, Arredondo and Kumar (2025, arXiv:2510.06255) pair a small language model with retrieval so a
   tutor answers without an internet connection; they note that small models struggle to use retrieved context that contains noise or
   irrelevant material, and call for evaluation beyond standard benchmarks. Vidya Open's tutor is restricted to quoting verified lesson
   text and is checked by code (Study 2).
3. **Agreement of independent sources.** Truth discovery estimates which of many conflicting web claims are true from how many and
   how trustworthy the providers are (Yin, Han and Yu, KDD 2007; IEEE TKDE 2008). Later work showed that sources which copy each other
   must not be counted as independent (Dong, Berti-Equille and Srivastava, PVLDB 2009). Vidya Open's "three independent publisher
   families" rule (Study 4, D43) is a deliberately simple, conservative version of this idea: copies and sister bodies share one vote.
4. **Automated fact verification and its benchmarks.** The external sets used in section 6d-4 come from this literature: ARC
   (Clark et al., 2018, arXiv:1803.05457), PubHealth (Kotonya and Toni, EMNLP 2020) and HaluEval (Li et al., EMNLP 2023). FActScore
   (Min et al., EMNLP 2023) splits model-written text into atomic facts and checks each against one knowledge source; Vidya Open applies
   the same "support, not truth" framing but requires support from three independent families before a learner sees a fact.
5. **Machine translation checks.** Translations come from NLLB-200 (NLLB Team, 2022, arXiv:2207.04672). Round-trip translation scored
   with surface metrics such as BLEU is a poor quality signal, but with meaning-level similarity it correlates much better with human
   judgement (Moon, Cho and Park, EAMT 2020). This is why the translation gate (A3, D49) uses meaning similarity and treats a pass as
   necessary, not sufficient: no native-speaker review has been done yet.
6. **Preregistration in machine learning.** Preregistration is common in medicine and psychology and has been piloted for machine
   learning (NeurIPS 2020 and 2021 pre-registration workshops; PMLR volume 181). This study follows that model with a computational,
   no-human-data design and a frozen analysis script (section 8).

**What this project adds, stated narrowly.** As far as this scoped search found, the following are rarely combined in one open system:
a three-family fact gate tested on every build with planted false facts and on sealed externally written claims; code-verified
answers; a tutor limited to verified text; a never-half-translated rule; and a preregistered, hash-reproducible evaluation with the
analysis code frozen and dry-run before the data. These are known techniques combined carefully, not a new invention, and no claim to
be the first is made.

## 1. Research questions

- **RQ1 (Study 1, Free Education Atlas).** For each of the 80 UNESCO ISCED-F 2013 detailed fields × 9 ISCED 2011 levels × 7,078 living ISO 639-3 languages (5,096,160 cells), is openly licensed, offline-capable learning material publicly available?
- **RQ2 (Study 2, Verified tutor).** Can a deterministic verifier stop unsupported claims in tutor answers without blocking genuine ones? How accurate are small, free, on-device language models across education levels?
- **RQ3 (Study 3, AI-written lessons).** What share of lessons written by a small open model can pass a strict verbatim-citation gate and so become fit to ship?

## 2. Hypotheses

| ID | Study | Hypothesis | Test | Decision rule |
|---|---|---|---|---|
| H1 | 1 | Fewer than 10% of living languages have structured open learning material in at least 25% of their field × level cells. | One-sided exact binomial, H0: p ≥ 0.10 | **Descriptive** with exact 95% interval (see 2b) |
| H2 | 1 | Across living languages, early-years (ISCED 0–1) structured coverage is more widespread than bachelor's-level (ISCED 6) coverage. | Exact one-sided McNemar on paired language indicators (early-only vs tertiary-only) | **Descriptive** with exact 95% interval (see 2b) |
| H3 | 2A | The verifier detects more than 95% of planted errors in seven detectable categories (number swap, fabricated quote, wrong source, drift, chat with number, short quote, invented source), pooled. | One-sided exact binomial vs 0.95 | **Secondary**: Holm within the secondary set (2b) |
| H4 | 2A | The verifier falsely rejects fewer than 5% of genuine lines (exact and one-sentence quotes). | One-sided exact binomial vs 0.05 | **Primary P2**: tested only if P1 holds (fixed order, 2b) |
| H5 | 2C | For each small model, exercise accuracy declines with ISCED level. | Logistic regression of correct (0/1) on ISCED level; one-sided Wald test of slope < 0 | **Secondary**: one Holm family with H3 and HaluEval (2b) |

Study 3 is **estimation only**: shippable-lesson rate and line pass rate, each with exact 95% Clopper–Pearson intervals, overall and by level. There is no hypothesis test.

### 2b. Primary and secondary hypotheses (added before the freeze, in response to external review, D45)

An external academic reviewer (20 Nov 2026) advised that the number of confirmatory tests
should be reduced. Rather than drop studies, the hypotheses are ranked. **Two primary hypotheses** carry the headline claim of
the project — that the verification layer keeps false facts out without blocking true material:

| ID | Hypothesis | Test | Decision rule |
|---|---|---|---|
| **P1** (safety) | The fact verifier (Study 4, checker v7 + D43) verifies fewer than 1% of false facts, on **both** (a) the confirmatory set of planted false facts made after the freeze and (b) the **sealed externally written, in-domain** false claims of section 6d-4 (ARC). PubHealth is reported as an out-of-domain scope result. | Two one-sided exact binomial tests vs 0.01 | P1 holds only if **both** reject (intersection–union test, so no further correction is needed within P1). Tested **first**, at α = .05 |
| **P2** (usability) | The tutor verifier (Study 2A) wrongly rejects fewer than 5% of genuine lines (= H4). | One-sided exact binomial vs 0.05 | Tested at α = .05 **only if P1 holds** (fixed order, D52) |

P1 and P2 are tested in a **fixed order** (D52): P1 at α = .05, then P2 at α = .05 only if P1 holds. This keeps the family-wise error at .05 with
no further correction. (The earlier Holm rule was replaced before the freeze: a dry run of the analysis on simulated counts showed that even
0 of 349 sealed ARC claims gives p = 0.030 > .025, so under Holm the safety claim could pass only if the tutor claim passed first.) **Secondary**
hypotheses — H3, H5 for each model and the HaluEval part of section 6d-4 — form **one** Holm family at α = .05 (at least as strict as Holm
across models and then within the set). The **PubHealth** part is **descriptive** (count with exact 95% interval, no test): even 0 of 242
admitted gives p = 0.088 against 1%, so a test could never succeed. **H1 and H2 (Study 1) are reported as
descriptive estimates with exact 95% intervals and no significance test**, because the Atlas is a census of available material, not
a sample from which to generalise. Nothing is removed: every analysis listed in this document is still run and reported.

## 3. Design overview

All code, data rules and thresholds are in the repository and fingerprinted (Section 9). Each study runs with `python run_all.py`; Study 1 adds `--fetch` and Studies 2C/3 add `--model ollama:<name>`. The master seed is 20261111.

## 4. Study 1: Free Education Atlas

**4.1 Units.** Cells c = (field f, level L, language ℓ). There are 80 fields (ISCED-F 2013 detailed), 9 levels (ISCED 2011, 0–8), and 7,078 languages (ISO 639-3 type "living", via `pycountry`).

**4.2 Evidence sources.** These are the sources in `data/catalog/catalog.yaml` marked `uses: atlas`, plus three fetched sources:
- the Wikimedia sitematrix (Wikipedia, Wikibooks, Wikiversity, Wiktionary; open projects only);
- the Kiwix OPDS catalogue;
- the Project Gutenberg catalogue CSV.

Each fetched snapshot is SHA-256 hashed in `data/catalog/snapshots.json`.
*Data cut-off:* the date of the single confirmatory fetch, which will be recorded on OSF before analysis.

**4.3 Mapping rules (fixed).**
- Language codes are mapped to ISO 639-3 (639-1, 639-2/B and a listed Wikimedia exception table). Unmapped codes are reported, never guessed.
- Field "all" expands to all 80 fields.
- Gutenberg Library of Congress classes are mapped to ISCED-F by the table `LOCC_TO_ISCED`. Gutenberg books count at levels 3–6, or at level 1 if they are on a children's bookshelf.
- A Wikimedia project counts only if its edition has ≥ 10,000 articles (sensitivity analyses at 1,000 and 100,000).
- Kiwix archives whose name contains khan, ted, mit, crashcourse or ck12 are classed as non-commercial.

**4.4 Outcome definitions.**
- A cell is *covered-structured* if ≥ 1 open record of kind "structured" exists for it (textbooks, courses, graded readers, Wikibooks/Wikiversity). It is *covered-any* if any open record exists.
- Open = licence class fully_open, or mixed / terms with item-level licence judged open by the rules above.
- Non-commercial (NC) material is excluded from the primary outcomes.
- For each language: C_ℓ = covered-structured cells / 720.

**4.5 Primary estimands.**
- Share of all cells covered-structured.
- Share of all cells covered-any.
- Share of languages with C_ℓ = 0.
- Share with C_ℓ ≥ 0.25.
- Gini of C_ℓ across languages.
- Median C_ℓ.

All proportions are reported with exact 95% CIs.

**4.6 Tests.** H1 and H2 are reported as descriptive estimates with exact 95% intervals (section 2b). The exact test statistics
named in Section 2 are printed for transparency, but no significance claim is made from them.

**4.7 Conditions for H2 to count as confirmatory.** H2 needs language-level evidence for early-literacy sources that list "many" languages (StoryWeaver, African Storybook, Bloom Library). If, at freeze time, this evidence is not available through a fetcher or the documented manual-evidence file, H2 will be reported as **exploratory** and labelled as such.

**4.8 Sensitivity analyses.**
- Including NC material.
- Wikimedia thresholds of 1,000 and 100,000 articles.
- Excluding Gutenberg.

**4.9 Validation already done (disclosed).** The pipeline was tested on synthetic worlds with planted coverage:
- W1: exact cell counts;
- W2: planted early-years advantage detected;
- W3: false-positive rate of H2 under a null of 3.5% over 200 runs;
- W4: an empty world gives zero coverage.

No real fetched evidence had been analysed when this draft was written.

## 5. Study 2: Verified tutor

**5.1 System under test.** Verifier `verifier/3` (app/js/verifier.js, with a mirror in vidya/verifier.py; parity is tested on 600 cases). Rules:
- R1: the source must exist.
- R2: the quote must appear verbatim in the source and be ≥ 4 words or one whole sentence.
- R3: numbers in the learner-facing sentence must appear in the quote with at least the same multiplicity.
- R4: ≥ 50% of the content words must appear in the source.
- R5: chat lines must be approved phrases, contain no digits, and number at most 2.

**5.2 Part A (planted errors).** For every quotable passage of the maths pack (facts, lesson paragraphs, worked examples; 315 passages), the deterministic generator `planted_cases` creates:
- genuine lines: exact quotes, and one-sentence quotes where available;
- corrupted lines in eight categories: the seven listed for H3, plus non-numeric chat claims.

Outcome: per-category correct-verdict rates. H3 and H4 as defined.

**5.3 Part B (retrieval).** Top-3 retrieval of the correct lesson using BM25. Queries are (i) the lesson title and (ii) a random 50% of the words of the lesson's first fact. Estimation only.

**5.4 Part C (small models).** Models are run locally through Ollama at temperature 0 with seed 20261111. Each model's digest is recorded.
- Planned models (all openly licensed): SmolLM2-1.7B-Instruct, Qwen2.5-1.5B-Instruct, OLMo-2-1B-Instruct, Phi-3.5-mini-instruct.
- Items: 60 per ISCED level, randomly sampled with seed 20261111 from the maths pack.
- Answers are parsed from the last "ANSWER:" line and checked by `check_answer`: exact for whole numbers and fractions, within the stated tolerance for decimals.
- Picture-based items are flagged in the prompt as unseeable and are included (pre-stated choice). A sensitivity analysis excludes them.
- Also reported: the tutor-answer valid-JSON rate and the share of lines blocked, by rule.

**5.5 Validation already done (disclosed).** Mock models with known behaviour:
- an oracle scores 100%;
- a noisy model with a 30% error rate scores 63%, inside the expected band;
- every line from a hallucinating model is blocked;
- no line from an oracle tutor is blocked.

The development results for Part A (after decisions D1–D3) are in reports/RESULTS.md. Because the verifier was tuned on these same planted cases, **Part A's confirmatory test will use a fresh planted set generated with seed 20261112 on the frozen pack**. The development seed will not be reused for the confirmatory test.

## 6. Study 3: AI-written lessons

The same models as Part C each write one lesson per skill (60 skills) for the skill's age band. Each lesson is a list of fact lines, and each fact line carries a verbatim quote from that skill's sources. A lesson is *shippable* if every line passes verifier/3 and it has ≥ 3 fact lines. Estimands: the shippable rate and the line pass rate, overall and by level, each with an exact 95% CI.

## 6b. Exploratory analysis E1: synthetic learners (already run, disclosed)

**Purpose.** Check whether the app's mastery rule (last 5 correct, or ≥ 8 of the last 10) declares mastery too early.

**Simulated learners.** No humans are involved. Learners are simulated with Bayesian Knowledge Tracing:
- p_init ~ Beta(2,8), p_learn ~ Beta(2,8), slip ~ Beta(1,9);
- the guessing rate comes from the real item formats in the pack (typed 0.01, 4-choice 0.25, 2-choice 0.5);
- up to 40 attempts per learner; 4,000 learners per format.

**Rules compared.** App rule v1, "8 of last 10", "3 in a row", and a guess-aware rule. The guess-aware rule was adopted as app rule v2 by decision D5, together with typed-answer versions of the yes/no and true/false exercises.

**Outcomes.**
- False-mastery rate among declared masteries.
- Share of learners declared mastered.
- Median attempts.

**Validation.** A perfect learner gives zero false mastery. For a pure guesser, the simulated declaration rate matches an exact dynamic-programming value within 4 standard errors.

This analysis is **exploratory**. Any rule change it motivates is logged in DECISIONS.md.

## 6c. Exploratory analyses E2 and E3 (already run, disclosed)

**E2: readability.** Flesch-Kincaid grade of each lesson's text (paragraphs + worked example), computed with a documented vowel-group syllable counter. It is compared with the expected school grade (typical starting age − 5).
- Outcomes: share of lessons more than 2 grades above age; Spearman correlation of grade with ISCED level.
- 7/65 lessons were flagged and rewritten (decision D6). After the rewrite, 0/65 are flagged.

**E3: whole-course journey.**
- 1,000 simulated learners (BKT) take all lessons in the app's order, with mastery rule v2 and one spaced review per lesson. A failed review withdraws mastery.
- Learning-rate means fall with level: 0.35 → 0.12. Each learner also has an individual ability factor.
- Outcomes: questions per level, lessons mastered, false mastery before and after review.

Both analyses are exploratory and will not be presented as confirmatory.

## 6d. Study 4 (planned, confirmatory): 3-source fact verification

**Aim.** Estimate how many lesson facts can be confirmed automatically by three independent publishers, and confirm that the
checker accepts (almost) no false facts.

**Materials.** All fact sentences in the frozen packs (subjects and maths), plus a **new confirmatory set of planted false facts made
after this preregistration is frozen** (seed 20261115, never used in development), with the same kinds as the development sets:
curated swaps and number changes; key answers from another fact or subject; antonym swaps; sibling-term swaps; unit swaps; negation
added or removed (several forms: not, never, cannot, no longer); role swaps of two terms. A planted fact whose text equals a true
fact, or any earlier planted fact, is discarded at creation.

**Procedure.** For each fact, every enabled publisher is asked: dated local snapshots (Simple English Wikipedia, English Wiktionary
via kaikki.org, WordNet 3.0, FOLDOC, MDN glossary, Math is Fun, and public-sector pages from the UK, US, Canada, EU, UN system, ESA,
ICRC and Tate; and, added in development decision D33, open-licence government sources read through their own sitemaps: Oak National Academy, NHS, Met Office, NASA science pages, USGS, CDC, EIA, CFPB, US National Park Service and the EU Learning Corner, with every country or union counted as one family and sites that block AI crawlers excluded), the OpenStax textbook index, NASA and MedlinePlus, with the honest User-Agent and robots.txt respected. Publishers are
grouped into **families by owner** (all US government agencies are one family; all Wikimedia projects are one family; D14).
**National curriculum bodies share one vote between them** (D43): each family gives at most one vote; a family supported by a
non-curriculum source votes freely; families supported only by curriculum bodies (Oak National Academy, and any curriculum body
added later such as Eduscol, NCERT/NROER or Singapore MOE) share a single vote, because they restate the same school canon.
A publisher **supports** a fact if one sentence passes checker **v7** (D24): (G0) a real sentence of 4–60 words; (G1) the key answer
and every required number present; (G2) the same polarity as the fact (a negation word in one requires one in the other);
(G3) at least 80% of the fact's context words present; (G4, added for this confirmatory run after development run 7) a fact whose key answer
also appears in the rest of the fact (a circular sentence such as "the average climate of a place ... is its climate") is never
verified automatically; it goes to a named human reviewer (D18); and (J) **three open NLI models** (DeBERTa-v3-base MNLI/FEVER/ANLI; DeBERTa-v3-large
MNLI/FEVER/ANLI/LING/WANLI; RoBERTa-large MNLI), pinned by revision and run locally, **each** give entailment ≥ 0.95.
A publisher **contradicts** if a sentence with ≥ 80% context overlap is judged a contradiction (≥ 0.98) and supports a named rival
answer. A fact is **verified** if it has ≥ 3 independent votes under these rules and no family contradicts it. The threshold is not changed after this freeze.

**Run settings fixed now.** The confirmatory run uses `VIDYA_MATCH=meaning` and `VIDYA_G4=1` (guard G4 on); the corpus snapshots are the ones whose SHA-256 values are listed in the frozen manifests (`corpora_manifest.json`, `govsources_manifest.json`).

**Hypotheses.** H4.1: the share of planted false facts verified is < 1% (one-sided exact binomial, α = 0.05; upper 95% bound
reported); the strict engineering target remains **zero**, and every accepted false fact is listed. H4.2 (descriptive): share of
true facts verified, with 95% Clopper–Pearson interval, overall and per pack.

**Re-checking.** Continuous (every release build, on demand, and on source change); for the confirmatory analysis, the single
run on the frozen packs at the registered date is used.

**Disclosure.** Development runs 1–7 (decisions D8, D9, D12–D15, D22, D24) were done before freezing and are exploratory only.
Checker versions v3–v6 accepted planted false facts and were replaced; v7 accepted 1 of 484 fresh traps (a circular sentence),
which is why guard G4 is added. All of this is reported in full in DECISIONS.md and RESULTS.md.

## 6d-2. Study 4b (descriptive): cross-check of official-curriculum lessons (decision D36)

Lessons from Oak National Academy (England's national curriculum body, Open Government Licence) are shown to learners on that
body's authority, with a label. They are **not** counted in Study 4's "verified" figures. For each Oak key point the same checker
(v7) is run (G4 cannot apply: Oak key points have no marked key answer, so this is stated rather than silently assumed) with every source of Oak's own family ("UK public sector") switched off, and the number of **other** families that
support it is recorded. Reported: the share of key points with ≥ 1 and with ≥ 3 other families (95% Clopper–Pearson intervals),
overall and per key stage and subject; the number of contradictions, each listed. A lesson is called "official-confirmed" only if every
key point has ≥ 1 other family. This study is descriptive; it tests no hypothesis.

## 6d-3. Engineering checks reported with the results (not hypotheses)

- **Lesson finder (D27, D38).** Share of the 80 development searches (`data/search/dev_queries.json`, written before the finder) with
  the right lesson in the top 3. Because the development set was used to tune the finder, a **new set of 80 searches** is written after
  the freeze (same kinds: spelling slips, everyday words, partial words, questions) and the finder is not changed before it is scored.
- **Numbers in every language (D31).** Every maths answer formatted and parsed back in every language with number data (Unicode CLDR
  48.2.0); the count of failures is reported (target: zero).
- **Answer marking (F5) and app flows.** The automated browser tests and their pass counts, as run on the frozen build.

## 6d-4. External validation on false claims written by others (D44)

**Why.** Every planted false fact above is written by this project's author, so it can only show that the verifier catches errors
its author can imagine. This section tests the verifier on false statements written and judged false by other people.

**Materials.** (a) **PubHealth** (Kotonya and Toni, 2020; MIT licence): public-health claims rated *false* by professional
fact-checkers. These claims come from fact-checking and news sites, not from any corpus the verifier reads. (b) **HaluEval QA**
(Li et al., 2023; Apache-2.0 mirror): plausible wrong answers written by another research group; a seeded sample of 1,000
full-sentence answers (seed 20261111). HaluEval has **weaker independence**, because its questions come from HotpotQA, which is
built from Wikipedia, one of the verifier's families; it is therefore secondary and reported separately.

(c) **ARC** (Clark et al., 2018; AI2 Reasoning Challenge, Easy and Challenge, all splits; CC BY-SA 4.0): grade 3–9 science
exam questions written by others, **in the domain the application teaches** (added 21 Nov 2026, after the development part of
(a) and (b) showed those claims are outside the verifier's sources, and before any ARC claim was run). Construction rule, fixed
before running: only questions that are a sentence to complete (no question mark); questions or choices containing negation,
comparison or hedging (not, except, least, best, most, likely, probably, usually, often, considered, because, might, may, could,
should, all/none of the above, both) are dropped, because a wrong exam choice there may be only "less good", not false. Each
question yields one claim: a salted hash decides whether it becomes a true claim (stem + keyed answer) or a false claim (stem +
one wrong choice drawn with seed 20261111), so no stem appears twice. 19 items were further removed by the
reported-speech rule below. The development part is spot-checked by eye for false claims that are not clearly false; this
spot-check is reported and never used to change the rule.

**Exclusions, fixed before any result was seen.** A fact-checker's *false* label concerns the claim inside a sentence, not always
the sentence itself: "X says Y" is literally true when X did say Y. Items containing reported speech (says, said, claims, according
to, tweeted, posted, alleged, suggests, warns, reports) and items that are questions are excluded and counted
(76 PubHealth and 3 HaluEval items).

**Sealing.** Each source is split by a salted SHA-256 of the claim text (salt `vidya-open-D44-2026-11-21`) into a 20% development part, run
before the freeze and reported as exploratory, and an 80% **sealed confirmatory part**, which is run once, after the freeze, unchanged:

| Sealed set | Items | SHA-256 of the file |
|---|---|---|
| `runs/external/sealed_pubhealth.jsonl` | 242 | `5ba4a03c883e39bfc0cbfaa16e5834c3d214ef980ef3b7b8bd2af0e3fb1df6ce` |
| `runs/external/sealed_halueval_qa.jsonl` | 818 | `99bf19887d30a6bb4d1b98c54a096489227f17bf1e7832c834b72d9072dc55e1` |

| `runs/external/sealed_arc_false.jsonl` (in-domain, false) | 349 | `cc636b540e9d3f009f52d1ed258b9f10a9d22b2667dc26474c5a0206fb5baa05` |
| `runs/external/sealed_arc_true.jsonl` (in-domain, true, control) | 349 | `0be6d89e8ee79324fa1208a19da6670a0322606de52471ba23d5d8b21fee7231` |
| `runs/external/sealed_pubhealth_true.jsonl` (true, control) | 419 | `5a32af74b04c0e2131a6a1045387fbac57ef24c3ce1502c2db46e4689b3baede` |
| `runs/external/sealed_halueval_true.jsonl` (true, control) | 20 | `7a3cf8d9b8883b37c3eacc9e166f51345a49cf8e2fdf52e2b9a3c47a3281e1ce` |

The confirmatory script refuses to run if any file's hash differs from the value above.

**True-claim controls (added 21 Nov 2026, before any true claim was run).** A checker that verifies nothing would pass the
false-admission test perfectly, so the safety result alone is not informative. Claims rated *true* by the same fact-checkers
(PubHealth) and the correct full-sentence answers of HaluEval are sealed the same way and the same exclusion rule is applied
(70 and 2 excluded). Their admission rate (sensitivity) is reported with a two-sided 95%
Clopper-Pearson interval. It is **descriptive, not a pass/fail test**: real-world news and health claims are mostly outside the
school-level corpora the verifier reads, so a low rate is expected and will be reported as such. HaluEval-true is small
(20 sealed items) and is reported only as an illustration.

**What the development part already shows (exploratory, disclosed).** On the 247 development false claims, 0 were verified;
but 246 were held because *no* independent source supported them, and none was actively contradicted. The false-admission
result therefore mostly measures "no support found", not "recognised as false". This is reported in the results in exactly
these words. The true-claim development sets confirm it: 0 of 110 PubHealth true claims and, in the domain the app teaches,
1 of 91 ARC true claims were verified (82 had no support at all), while 0 of 95 ARC false claims were. A probe shows why: a short
claim ("Plants make their own food by photosynthesis") is verified by three families, but a long exam sentence carrying the
same kind of knowledge rarely matches any single source sentence closely enough. The verifier is therefore **very
conservative by design**: high safety, low sensitivity on text it did not help to write. The sealed sensitivity will be reported
next to every safety result, and the safety result will not be described without it.

**Outcome and scoring.** Only the false-admission direction is tested: a false claim must not be *verified*. A claim that is *held*
(fewer than three independent votes) counts as correctly kept out. Reported separately: the number actively *contradicted*, the
number held with no support at all, and the number held with partial support, so a reader can see how much of the result is "no
support found" rather than "recognised as false". Every admitted false claim is listed in full. Test: P1(b) above for ARC; a secondary
one-sided exact binomial test vs 0.01 for HaluEval; PubHealth descriptive (D52). Note on power, stated in advance: with 349 sealed ARC false
claims, the test against 1% at α = .05 rejects only if **no** false claim is admitted (0.99^349 = 0.030; one admission gives p = 0.136).

**Pass-rule table (written 21 Nov 2026, before the sealed test; arithmetic only, no sealed claim read).** For the 349 sealed ARC
false claims, each candidate rule allows this many admitted false claims, and passes with this probability if the checker's real
false-admission rate is *p* (exact binomial; `vidya/strictness.py`, output `runs/external/strictness.json`):

| Rule (one-sided 95% upper bound) | False claims allowed | Pass chance if p = 0.1% | p = 0.25% | p = 0.5% | p = 1% |
|---|---|---|---|---|---|
| < 1% | 0 | 0.71 | 0.42 | 0.17 | 0.03 |
| < 2% | at most 2 | 0.995 | 0.94 | 0.75 | 0.32 |
| < 3% | at most 5 | 1.00 | 1.00 | 0.99 | 0.86 |
| < 5% | at most 10 | 1.00 | 1.00 | 1.00 | 1.00 |

The rule used for P1(b) is the one stated in section 2b; this table is here so a reader can see exactly what that rule demands and how
often a good checker could still fail it by chance.

**Support curve (exploratory, development part only; the frozen checker is unchanged).** How many claims would be admitted if the
rule needed 1, 2 or 3 independent publisher families: ARC false 0, 0, 0 of 95; ARC true 9, 2, 1 of 91; PubHealth false 0, 0, 0 of
68; PubHealth true 0, 0, 0 of 110; HaluEval false 1, 0, 0 of 179. Reading: on these sets the strictness comes mainly from finding
*any* matching source text, not from the number of families required; even a one-family rule admitted no ARC false claim on the
development part. This does not change the method.

**Honest limit, stated in advance.** Neither source contains school-curriculum claims (for example Key Stage 2 history or early-years
counting). These sets test the verifier's general behaviour on real-world false statements, not its behaviour on the curriculum
content the application ships. No public benchmark of curriculum claims across school and university levels was found.

## 6d-5. Rule for adding content after the freeze (D45)

The study registers a **method**, not a fixed amount of content. Sources and courses may be added after the freeze only if:
(1) the source's open licence is checked and recorded with the date; (2) robots.txt and any refusal of AI crawlers are respected, with
the honest User-Agent; (3) the frozen verifier (v7 + G4 + D43, same thresholds) is applied unchanged; (4) a curriculum body is added to
the shared curriculum vote (D43) before any of its material is checked; (5) every addition is logged with its date and fingerprint in
`DECISIONS.md`. Results on content added after the freeze are reported **separately** from the confirmatory run and never pooled with
it, so later additions cannot be chosen to flatter the frozen results.

## 6d-5b. Easier and deeper lesson views (D54) — not a hypothesis; rule fixed here

**What it is.** Each lesson has three views: Standard (unchanged), "Easy words" (sentences rewritten by a free open model and kept only if
they pass a fixed gate), and "Go deeper" (pointers to the lesson's own key words, mistakes and questions; no new text).
**Gate, fixed at the freeze (code: `vidya/easy_level.py`, model Qwen2.5-1.5B-Instruct, greedy decoding).** A rewrite is kept only if the
three NLI judges agree both ways (≥ 0.95, no contradiction), numbers are identical, subject words are kept, it is easier (reading grade
≥ 1.0 lower, at/below the age band's target, or not higher with mean word frequency +0.25 Zipf), it is at most 4 words longer, every new
word is common (Zipf ≥ 4.0) or at least as common as the word it replaced, and no casual word is added for learners aged 9+. Otherwise
the original sentence is shown. **Shown with the exact words (D58):** an audit of 50 accepted rewrites found 6 clear changes of meaning
(12%, 95% interval 4.5%–24.3%) that the judges did not separate, so every simpler sentence is shown with the lesson's exact checked
words directly under it; the simpler version is a reading help, never a replacement.
**After the freeze.** Rewrites not finished by the freeze (the England lessons run takes about a day of computer time) are produced by the
frozen code and gate, unchanged; any change to the gate or model is a disclosed deviation (section 10). Easy sentences are not used in any
hypothesis test. Reported descriptively: sentences already easy, rewritten and kept as written, by age group, with the reasons, and the
audit result above.
**Easy words:** the simpler sentences follow a fixed rule written down before anything is frozen, and they are never used to score the
research.

## 6d-6. One topic, many curricula (D48)

**Why.** When two curricula teach the same topic (now: Vidya Open's own international lessons and England's Oak lessons; after
the freeze, others under 6d-5), the learner must lose nothing, and no disagreement may be hidden or silently merged.

**Rule (code: `vidya/curriculum_merge.py`; thresholds fixed here).** Lessons of different curricula are linked when they share
an ISCED broad field, their levels differ by at most one and their TF-IDF similarity is at least 0.30 (at most 3 links per lesson per
other curriculum). Each curriculum keeps its own lesson (a "country view"); texts are never merged. Every pair of key points with
word similarity at least 0.15 is judged by the three NLI judges in both directions: *same* only if all three entail at least 0.95 both
ways and any numbers agree; *conflict* if any one judge gives contradiction at least 0.50 or numbers disagree between points about
the same thing (word overlap at least 0.60 once numbers are removed). Conflicts are sorted: *convention* (units that convert
within 2%, spelling variants) is shown as a country variant; *contested* (ISCED 0221, 0222, 0223, 0312, 0421 or territorial/religious
wording) is shown as perspectives and never adjudicated; everything else is *factual*: both points shown with their sources and held
for review. A difference of level is never treated as a "simpler model" automatically (fail-safe).

**Revision before the freeze (disclosed).** The first run (180 topic links, 41,314 key points, 0 lost) held 139 pairs; reading
them showed that every one was two compatible facts about different things (for example "protons have a positive charge" and
"neutrons have no charge"): NLI judges often call two definitions of different terms a contradiction. The rule was therefore
revised, and the revision is fixed here: a held pair is shown to learners as "countries teach this differently" (**strong**) only if
numbers that count the same thing differ (numbers written as words included), or two or three judges see a contradiction **and**
the two points share at least 50% of their content words. Every other held pair (**weak**) stays held and listed for reviewers,
strongest first; nothing is shown as agreed and nothing is deleted. After the revision: 139 held, 0 strong, 0 points lost.
Because this revision was made after seeing the first run, the curriculum comparison is reported as **descriptive**, not as a test.

**Measures and targets (engineering checks, reported with the results).** (a) **Points lost = 0**: every key point of every lesson
ends in exactly one of same, adds, variant, conflict or unique; the build fails otherwise. (b) **Silent merges of planted conflicts
= 0**: a planted set (units, spelling, numbers that differ, one judge contradicting, judges disagreeing) in `tests/test_merge.py`.
(c) Descriptive: links, outcomes per point, and items held by type.

**Default view.** The learner first sees the curriculum of the country set on their phone, with one tap to the others.

## 6e. Planned exploratory extension E4: curriculum views for other countries (decision D37)

After the freeze, the same lessons may be re-ordered by the curriculum of India (NCERT), the USA (Common Core, NGSS),
Singapore (MOE) and France (Ministère de l'Éducation nationale). For India, the USA and Singapore only a topic map is
used (topic, grade, official code where the licence allows), written in Vidya Open's own words; no text is copied.
French lesson text (Eduscol, Licence Ouverte / Etalab 2.0, third-party content excluded) may be added with its own
"official source" label, like Oak under D36. The International Baccalaureate is excluded (private body, no licence for
public websites). A curriculum view adds no facts and does not change the fact-checking rule. E4 is **exploratory**:
it is reported separately and is not part of any confirmatory hypothesis.

## 6f. Study 5 (planned, confirmatory): do the automatic translation checks pick out the better translations? (FLORES-200)

### In plain words
We translate a public, held-out set of sentences (FLORES-200) with the same open model and the same automatic checks the app uses.
Then we compare, with standard scores, the translations our checks accept with the ones they reject. If the checks work, accepted
translations should score higher. We also report how many sentences each language gets through, and whether numbers and signs
always survive. No human review is used here, so this measures the automatic part of the system only.

### Question
RQ5: Among machine translations made by the app's pipeline, do the sentences that pass the automatic checks have higher reference-based
quality than the sentences that fail them?

### Data
- **FLORES-200 devtest**, the original Meta release (`flores200_dataset`, linked from github.com/facebookresearch/flores, flores200/README; 1,012 English sentences with professional translations; licence CC BY-SA 4.0; evaluation only, never training). Not FLORES+ (chosen by the author on 2026-11-25: fixed forever, no login, and the same set NLLB-200 was evaluated on). The archive's SHA-256 is recorded when it is downloaded. It is not used anywhere in
  building the app, its dictionaries, patterns or thresholds. Before any download the source list (site, licence, robots.txt) is shown
  to the author, as for every new source.
- **Languages:** (a) the 16 lesson languages, all 1,012 sentences; (b) every other FLORES-200 language that NLLB-200 supports, on one
  fixed random sample of 200 sentences (seed 2026112406, drawn once, list of sentence IDs and its SHA-256 recorded before translation).

### Systems (fixed before the run)
- **S0:** NLLB-200-distilled-600M first pass (CTranslate2 int8, beam 4), exactly as in `vidya/translate.py`.
- **S1:** the full automatic pipeline of the frozen build (retries, patterns, checks T1–T4, script purity, dictionary terms,
  transliteration, LaBSE thresholds as calibrated per language). The review store, the audit-gated route and any human or AI review are
  **not** used: FLORES sentences are new text.

### Measures
- chrF++ and spBLEU (sacreBLEU, FLORES-200 SentencePiece; the full sacreBLEU signature is recorded), per sentence and per language.
- Number and sign preservation (the T1/T2 rules) on every output.
- Coverage: share of sentences S1 accepts, per language.

### Hypotheses and tests (confirmatory)
- **H5a (main):** for each language, mean sentence-level chrF++ of S1-accepted sentences is higher than that of S1-rejected sentences.
  Test across the 16 lesson languages: one-sided Wilcoxon signed-rank on the per-language difference, α = 0.05.
  Within each language: one-sided Mann–Whitney U, Holm correction across the 16 languages (reported, secondary).
- **H5b:** 100% of S1-accepted outputs keep every number and sign of the source (deterministic; any exception is reported as a failure).
- **Descriptive (no hypothesis):** coverage per language; the same comparison for the ~200-language sample (reported with its smaller
  sample size, no claims beyond description); S1 vs S0 on the sentences S1 accepts.

### What would count against us
H5a not supported (accepted sentences not better than rejected ones) means the automatic checks do not select better translations,
and the release gate's reliance on human/AI review is the only safeguard. This result is reported in full either way.

### Excluded from this study (stated so they are never mixed)
- The internal blind AI audits (seeds 61–64, Easy words, interface) are **exploratory quality checks** of the app's own lessons, graded by
  an AI, not by native speakers. They are reported separately and never as confirmatory results.
- No learning-outcome claim is made from this study.

### Run rule
Run once on the frozen build; inputs, outputs, scores and the sacreBLEU signature are hashed into the run manifest. Any deviation is
written to `deviations.json` before results are looked at.

*Added 2026-11-25 with the author's approval (decision D61), before the freeze and before any FLORES-200 data was downloaded or seen.*

## 7. Data exclusion and missing data

- **Atlas.** Records with unmapped language codes or unknown licence classes are excluded and counted. Failed fetches are reported, and the affected source is marked missing. Values are never imputed.
- **Models.** A reply with no parsable "ANSWER:" line is scored incorrect, and the parse-failure rate is reported. A model that fails to load is reported, never replaced.

## 8. Inference criteria

α = .05; primary hypotheses in the fixed order of section 2b; Holm within each other family as stated. Exact tests throughout.
**Analysis code frozen in advance:** `vidya/study/confirmatory.py` turns the confirmatory counts into every registered decision. Before
the freeze it was run on simulated counts in seven scenarios (good checker, one false claim admitted, leaky checker, over-strict tutor,
no level effect, missing data); all reached the decision written in advance (`runs/confirmatory/dry_run.json`, test
`tests/test_confirmatory.py`). The same code, unchanged, is run once on the real counts. All estimates are reported with 95% CIs. Null results are reported in full.

## 9. Frozen artefacts (to be filled automatically at freeze)

At freeze, `python run_all.py` writes `SHA256SUMS.txt` and `MERKLE_ROOT.txt`. The Merkle root, together with the SHA-256 of this file, will be entered on the OSF form. Files covered include:
- the verifier (JS and Python);
- the curriculum and generators;
- the maths pack;
- the catalog;
- the taxonomy;
- the atlas, tutor_eval and content_eval code;
- the confirmatory analysis `vidya/study/confirmatory.py` and its dry run;
- the Easy-words gate `vidya/easy_level.py` with its model identifier, and the Go deeper map `vidya/levels.py` (section 6d-5b);
- the sealed external validation sets and `runs/external/sealed_manifest.json` (section 6d-4).

**Reproduce test before the freeze (D53).** The build was unzipped into an empty folder and rebuilt from scratch: 5,072 of 5,086 files
were byte-identical, and the other 14 differ only in clock times, run durations, folder paths and one font-server error message
(`runs/reproduce/report.json`). The same test is repeated on the frozen build.

**Licences.** Code: AGPL-3.0-only; original content: CC BY-SA 4.0; other material keeps its own licence; the Ethical Charter
(`ETHICAL_CHARTER.md`) governs use of the name (D47). The licence does not change any method above.

## 10. Deviations

Any change after freezing is recorded in `DECISIONS.md` and `deviations.json` with its date and reason, and reported in the paper.

## References

- Clark, P., et al. (2018). Think you have solved question answering? Try ARC, the AI2 Reasoning Challenge. arXiv:1803.05457.
- Dong, X. L., Berti-Equille, L., and Srivastava, D. (2009). Truth discovery and copying detection in a dynamic world. *PVLDB* 2(1), 562–573.
- Hevia, J. S., Arredondo, F., and Kumar, V. (2025). Towards an efficient, customizable, and accessible AI tutor. arXiv:2510.06255.
- Kotonya, N., and Toni, F. (2020). Explainable automated fact-checking for public health claims. *Proceedings of EMNLP 2020*.
- Li, J., et al. (2023). HaluEval: A large-scale hallucination evaluation benchmark for large language models. *Proceedings of EMNLP 2023*.
- Min, S., et al. (2023). FActScore: Fine-grained atomic evaluation of factual precision in long form text generation. *Proceedings of EMNLP 2023*, 12076–12100.
- Moon, J., Cho, H., and Park, E. L. (2020). Revisiting round-trip translation for quality estimation. *Proceedings of EAMT 2020*, 91–104.
- NLLB Team (2022). No language left behind: Scaling human-centered machine translation. arXiv:2207.04672.
- Albanie, S., Henriques, J. F., Bertinetto, L., Hernández-García, A., Doughty, H., and Varol, G. (eds.) (2022). *NeurIPS 2021 Workshop on Pre-registration in Machine Learning*, PMLR 181.
- UNICEF (2025, 25 March). The Learning Passport, UNICEF's digital learning programme, reaches over 10 million (press release).
- Yin, X., Han, J., and Yu, P. S. (2007). Truth discovery with multiple conflicting information providers on the web. *Proceedings of KDD 2007*, 1048–1052; extended in *IEEE TKDE* 20(6), 796–808 (2008).
