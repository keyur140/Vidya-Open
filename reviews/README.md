# Expert and native-speaker reviews

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

Computers check a lot, but people still matter. This folder is where a **named human expert** can approve things the automatic
checks could not confirm:

- a **subject expert or teacher** can approve the facts of a lesson that is still waiting for 3 independent publishers;
- a **native speaker** can approve a machine-translated lesson in their language.

Nothing here is filled in by a machine. The file `approvals.json` starts empty. An approval only counts if it names the reviewer,
their role, the date, and the exact fingerprint (SHA-256) of the lesson they read, so an approval cannot silently carry over to
changed text. The app then shows "approved by an expert reviewer: NAME" instead of the automatic badge.

## How an expert approves a lesson

On 25 December 2026, 18,428 English lessons wait: 101 starter lessons, the 613 lessons added on 18 December and 17,714 of the 17,715 topic
lessons. In 27 of them a source disagrees with a fact; the app does not let these be approved.

1. Open the app, go to Settings and turn on **Reviewer mode**.
2. On the home screen choose a subject area. For topic lessons, open the set for your field and level once, so that it is downloaded.
3. In Settings open the review list and choose your subject. Open a lesson, read all of it, and check each fact against a source you trust.
   The topic lessons were drafted by an AI model. In the project's own sample check about 1 in 8 still had a small fault.
4. Tick each fact, write your name and your role, and approve. The lesson is then visible to learners on that device.
5. Choose **Export my approvals** and send the file to kp26.research.lab@gmail.com or attach it to an issue. Your name is then public,
   in the app and in this repository.
6. The project adds the entries to `approvals.json` and builds the packs again. The build accepts an entry only if its fingerprint
   is that of the lesson text now in the pack.

The lists of waiting lessons by field and level are made with `python3 scripts/review_lists.py OUT_DIR` (two CSV files).

## Format of `approvals.json`

```json
[
  {"pack": "science-en", "lesson": "plants", "kind": "facts",
   "reviewer": "Full name", "role": "Secondary science teacher, 12 years", "orcid_or_link": "optional",
   "date": "2026-12-01", "lesson_sha256": "<from: python -m vidya.apply_verification --fingerprints>", "notes": "optional"},
  {"pack": "science-hin", "lesson": "plants", "kind": "translation",
   "reviewer": "Full name", "role": "Native Hindi speaker, teacher", "date": "2026-12-03", "lesson_sha256": "..."}
]
```

Rules: `kind` is `facts` or `translation`. A `facts` approval on an English lesson also applies to its translations (the facts
are the same); a `translation` approval applies only to that language. Reviewers are credited in AUTHORS.md (CRediT: Validation).
Approving a lesson never overrides a **contradiction** found by the fact check: a lesson with a conflicting source stays held
until the conflict is resolved and logged in DECISIONS.md.
