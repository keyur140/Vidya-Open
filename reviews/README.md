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
