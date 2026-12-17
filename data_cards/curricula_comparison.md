# Data card: one topic, many curricula (`runs/merge/`, decision D48)

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

When two curricula teach the same topic, both lessons are kept and compared point by point. Nothing is merged into one
text and no key point may be lost; possible disagreements are kept for teachers to review.

| | |
|---|---|
| Curricula | england, vidya |
| Lessons compared | 10,221; topic links between curricula: 180 |
| Key points | 41,314; outcomes: adds 59, conflict 139, same 13, unique 41,103; **lost: 0** |
| Held for review | 139 (contested 1, factual 138); shown to learners as a real difference: 0 |
| Thresholds (fixed) | CONTRA_ANY 0.5, ENTAIL_MIN 0.95, POINT_MIN 0.15, TOPIC_MIN 0.3, TOP_K 3; same-claim rule (rev. 2): content-word overlap ≥ 0.50 for a judges' contradiction to be shown |
| Files | `topics.jsonl` (sha256 `39c01cb67037cdf8…`), `review_queue.json` (sha256 `4d6517eb04873482…`), `summary.json` |
| Reproduce | `python -m vidya.curriculum_merge` (NLI judgments are cached) |
| Known limits | Only two curricula so far; the rule was revised after the first run (disclosed), so results are descriptive; NLI judges over-flag definitions of different terms as contradictions |
