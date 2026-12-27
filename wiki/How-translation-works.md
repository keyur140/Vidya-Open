# How a translation reaches a learner

## In easy words
A lesson sentence is shown in your language only after it has passed every check. If one sentence of a lesson has not passed, you see the whole lesson in clean English with a label, never a half-translated lesson.

## The steps

```mermaid
flowchart LR
  A[English lesson] --> B[Open machine translation<br/>NLLB-200]
  B --> C{Automatic checks<br/>numbers, signs, meaning,<br/>word list, alphabet}
  C -->|fail| D[AI review of every sentence<br/>and every button]
  C -->|pass| D
  D --> E{Blind AI audit<br/>fresh random sample}
  E -->|any serious error| F[Fix all findings,<br/>keep the fail on record] --> E
  E -->|0 serious| G[Shown to learners, AI-checked]
  G -.-> H[Native-speaker check<br/>still to do]
```

1. **First draft.** The open model NLLB-200 (distilled, 600M) runs on the build computer. No text is sent to a translation service.
2. **Automatic checks.** Numbers and signs must match the English, the meaning is compared by two small open models (LaBSE and an NLI model), the text must use the right alphabet, and subject words must follow the word list of that language.
3. **AI review.** An AI reviewer (Claude) read every lesson sentence and every interface text and rewrote the ones that were wrong. Decisions are kept in [review/decisions/](https://github.com/keyur140/Vidya-Open/tree/main/review/decisions).
4. **Release gate.** A text changed by the reviewer is held back until a blind audit that includes it finds 0 serious errors.
5. **Blind audits.** Separate AI graders get a fresh random sample and do not know which texts were changed. An audit passes only with 0 serious errors. Results are never re-judged after they are seen.
6. **Word senses by course.** English words with several meanings ("concrete", "plan", "feed") get a separate translation per course, and a fill-the-gap blank always sits on a whole word (decision D63 in [DECISIONS.md](https://github.com/keyur140/Vidya-Open/blob/main/DECISIONS.md)).

![What the audits checked](https://raw.githubusercontent.com/keyur140/Vidya-Open/main/docs/figures/f12_audits_by_kind.png)

## What the labels mean
- 🟡 AI-checked: passed the automatic checks, the AI review and a blind AI audit. This is the level of every translation in versions 0.1.0 and 0.2.0.
- 🔵 Checked by a native speaker: not reached yet for any language.

## Where the records are
- Every audit's sample, answer key and grades: [runs/translate/audit/](https://github.com/keyur140/Vidya-Open/tree/main/runs/translate/audit) and [runs/ui_translate/audit/](https://github.com/keyur140/Vidya-Open/tree/main/runs/ui_translate/audit)
- Findings kept with a written reason, grader prompts, builders: [review/](https://github.com/keyur140/Vidya-Open/tree/main/review)
- The history, language by language: [CHANGES.md](https://github.com/keyur140/Vidya-Open/blob/main/CHANGES.md)
