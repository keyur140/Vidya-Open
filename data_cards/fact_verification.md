# Data card: 3-source fact verification (`runs/verify3/fact_verification.json`)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

For every fact in every lesson, a program searches several independent publishers and checks whether each one says the
same thing, in a single sentence, with the key word and all numbers present. A fact passes only if **3 different publishers**
agree and **none** contradicts it. To prove the checker is not too easy, we also feed it 1,397 false facts on purpose (like a fire
drill); none of them may pass. In the last development run (13 November 2026) 1 did (a circular sentence), so the checker failed its own rule by one and a guard was added. In the registered run (18 December 2026, once) 2 of 1,405 new false facts passed; see the last section. The file stores only the web address of each supporting page and a fingerprint (SHA-256) of the
supporting sentence, not the publishers' text.

| | |
|---|---|
| Publishers | Wikimedia Foundation (Wikipedia, via api.wikimedia.org), Rice University (OpenStax textbooks, CC BY), NASA, US National Library of Medicine (MedlinePlus). Library of Congress is supported but off by default (slow). |
| Rules (checker v7, D24) | G0 real sentence (4–60 words); G1 key answer and all required numbers present; G2 same polarity (a negation word in one requires one in the other); G3 ≥ 80% of the fact's context words; J three open NLI judges (DeBERTa-v3-base MNLI/FEVER/ANLI, DeBERTa-v3-large MNLI/FEVER/ANLI/LING/WANLI, RoBERTa-large MNLI) each ≥ 0.95 entailment. Verified = 3+ publisher families, no contradiction. Contradiction = ≥ 80% overlap, judged contradiction ≥ 0.98, and supports a named rival answer. G4 (circular facts go to a human) is added for the confirmatory run |
| Test sets | Tuning 259; held-out traps 654 (used for diagnosis after run 6); fresh traps 484 (never seen before run 7). Accepted: 0 / 0 / **1** (a circular sentence). Earlier checkers v3–v6 accepted false facts and were replaced; all in DECISIONS.md |
| Judgments cache | `data/_cache/nli/<model>.json`, keyed by SHA-256 of (sentence, fact); not bundled (source text is not redistributed) |
| Pass rule | ≥ 3 independent votes support and 0 contradict. Independence (D43): strict publisher families, and national curriculum bodies together count as one vote |
| Outside tests (D44, D44b) | Claims written and labelled by others: ARC school science (CC BY-SA 4.0, in domain), PubHealth, HaluEval, with true-claim controls; 20% practice, 80% sealed by SHA-256 until the freeze. Practice: ARC 0/95 false and 1/91 true verified; see `data_cards/external_validation.md` |
| Re-checking | Continuous: every release build, on demand, and when a source changes; source pages re-read if older than 24 h; lessons not re-checked for 30 days are flagged "re-check due" |
| Order of asking | Publishers without request limits first; Wikipedia last and only when decisive (≥ 2 other publishers already support the fact), key-term article before search. `VIDYA_WIKIPEDIA_ALL=1` asks it for every fact. |
| Etiquette | Honest User-Agent naming the project and the author's ORCID; ≥ 1.1 s between Wikimedia requests; `Retry-After` obeyed; only successful responses cached |
| Known limits | Strict sentence matching misses true facts that sources phrase differently; some subjects (grammar, music, money) have few covering publishers; the shared network was rate-limited by Wikimedia during development (D9); two of the four reachable publishers are specialists (space, health), so for most other subjects only two remain and three confirmations are impossible until more publishers are added (D13) |

## Registered run (18 December 2026, run once)

This card describes the checker and its development runs. After the research plan was frozen and registered, the checker
was run once on new material, with 30 publishers enabled (`runs/confirmatory/study4/plan.json`) and copies of the
publishers' pages made on 18 December 2026 (deviation DEV-1). Files: `runs/confirmatory/results_confirmatory.json`,
`runs/confirmatory/study4/`; record: DECISIONS.md D64 and its addendum.

| | |
|---|---|
| Planted false facts confirmed | 2 of 1,405 (both made by swapping two words, which left the sentences scrambled; both are quoted in DECISIONS.md, addendum to D64) |
| Sealed false exam answers confirmed (ARC) | 0 of 349 |
| Registered safety hypothesis P1 (fewer than 1% of false facts confirmed, on both sets) | holds (p = 0.030) |
| Strict engineering target of the plan (zero) | missed by 2 |
| Planted false facts never seen in development | 2 of 546 confirmed |
| True facts confirmed | 36 of 378 |
| True facts with a contradiction flag | 3 |

### In plain words

After the rules were frozen, the checker was given 1,405 new false facts once. Two got through, both of them sentences
with two words swapped. That is fewer than 1 in 100, which is what the registered safety test asks for, but it is not
the zero that the plan also names as its strict target. Of 378 true facts the checker confirmed 36, so most true facts
still wait for a named expert.
