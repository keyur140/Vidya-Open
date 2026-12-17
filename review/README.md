# review/: working files of the AI translation review

**Author:** KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · KP26 Research Lab, London
*Conducted independently; not an official Brunel University London project.*

> **In easy words:** this folder holds the notes and small tools used while an AI assistant (Claude, by Anthropic) checked
> every translated sentence and button text. They are kept so that anyone can see what was changed and why. They are working
> files, not polished software: many scripts expect the folders of the computer they were written on.

| What | Where |
|---|---|
| Word choices a native speaker should look at first, one list per language | `native/<language>.json` |
| Review decisions for every batch, per language (the reviewed text for each English sentence) | `decisions/` |
| Audit findings that were kept as they are, each with a written reason | `<language>_kept_<seed>.json`, `<language>_ui_kept_<seed>.json` |
| Minor findings of the last passing audit, queued for the native speaker | `<language>_minor_queue_<seed>.json` |
| Findings of each audit, as recorded | `<language>_findings_<seed>.json`, `<language>_ui_findings_<seed>.json` |
| Answer keys of the blind audit samples | `<language>-seed<seed>-*key.json` (the samples and grades are in `runs/translate/audit/` and `runs/ui_translate/audit/`) |
| Word senses by course (17 Dec 2026) | `sense/` |
| Grader instructions and audit samples as given to the blind graders | `audit_work/` |
| Spelling, look-alike letter and maths-word checks | `traps/`, `ortho/` and the sweep scripts |
| The script that ran one full translation pass per language | `harness_run15.sh` |

All grades in this folder are by AI (label 🟡). No native speaker has checked any language yet.
The results are summarised in `BENCHMARKS.md`; what changed, by date, is in `CHANGES.md`.
