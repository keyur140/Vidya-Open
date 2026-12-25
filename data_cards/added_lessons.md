# Data card: English lessons added after registration, `packs/plus*-en.json` and `packs/topics-*.json`

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

After the research plan was registered, 18,328 more English lessons were written by AI models: 613 so that every box of the
subject map has a first lesson, and 17,715 so that every topic of the open curricula we could read has a lesson. AI readers
checked them many times and corrected what they found. Then the fixed fact checker looked for every fact in trusted sources.
Learners can open a lesson only when three independent publishers confirm all its facts, or when a named teacher or expert
approves it. Today that is 1 of the 18,328. The others wait in the app, where reviewers can read them. Waiting does
not mean wrong. No teacher or subject expert has read these lessons yet.

| | 613 starter lessons (decision D65) | 17,715 topic lessons (decisions D69, D70) |
|---|---|---|
| Files | `packs/plus00-en.json` to `packs/plus10-en.json`, one for each broad field | 409 files `packs/topics-<field>-<level>.json` (172.1 MB), list in `data/topics/` |
| What it is | One lesson for each of the 613 boxes (field and level) that release 0.1.0 left empty | One lesson for each topic of 21 open topic lists that no lesson taught: 19,534 topics, joined where they mean the same |
| Levels (ISCED 0 to 8) | 71, 55, 57, 61, 58, 80, 73, 78, 80 | 104, 812, 799, 2,690, 1,536, 1,998, 4,284, 1,005, 4,487 |
| In a lesson | Title, objectives, body, example, common mistake, activity, summary, easy and deeper text, word list, questions, a picture, and facts written as gap sentences (1,226 facts) | The same parts; two facts for each lesson (35,430 facts) |
| Language | English (`eng`); not translated | English (`eng`); not translated |
| Licence | CC BY-SA 4.0 (text and pictures) | CC BY-SA 4.0 (text and pictures) |
| Drafted by | Claude Opus 5.5 (`claude-opus-5-5`) through the Message Batches API on the author's laptop, 758 drafts, about 12.32 US dollars | 2,964 by `claude-opus-5-5` through the Message Batches API (47.29 US dollars); 14,751 by writer runs of the cloud session: 11,027 state `claude-opus-5-6`, 405 state `claude-fable-5-2`, 3,238 were written before 19 Dec 07:10 UTC, when the session ran on `claude-opus-5-5` (the model is not stored with these), and 81 carry no model name |
| Topic lists | The subject map (80 ISCED-F fields, 9 levels) | England national curriculum and Scotland Curriculum for Excellence (OGL v3), Norway LK20 (NLOD), Alberta, South Africa CAPS, Sweden, US Common Core, Singapore, India NCERT, ESCO knowledge (CC BY 4.0), OpenStax section titles (CC BY 4.0), MIT OpenCourseWare course titles, OpenAlex topics (CC0). Maps in `data/curricula/`. Where reuse of the official wording is not confirmed, only codes, levels and short names are in the repository |
| What was taken from the topic lists | Nothing | The topic (code, level, short name or outcome text given to the writer). Every lesson text was newly written; no lesson text is copied from a source |
| Read and corrected by | The AI assistant read every text field; 7 blind AI gradings (6 failed and are kept, the last passed with 0 serious findings in 90 lessons); every one of the 613 graded at least once | 8 blind AI readings (every lesson read at least once; first reading: 11,424 without a finding, 4,949 minor, 1,342 serious; all findings corrected, changed lessons read again); every accepted answer read in its sentence by two readers (1,087 of 19,431 removed); 14 lessons corrected by the author by hand |
| Sample audits | Counted above | Seed 795 **failed** (4 serious findings in 703 lessons, kept); seed 796 passed (0 serious, 92 minor in 689 lessons). In its random part 56 of 450 lessons had a small fault |
| Pictures | 3 blind audits of all 613 pictures: seeds 792 and 793 failed (30 and 3 serious), seed 794 passed (0 serious, 147 minor) | Drawn by the app from a short description in the lesson (kind, three icons, labels, caption). The readers saw this description as text, not the drawing. A gate refuses a caption with a number the lesson does not state (7 captions corrected, `ISSUES.md` row 53) |
| Three-source fact check (frozen verifier) | 3 of 1,226 facts confirmed; 0 of 613 lessons with every fact confirmed; 0 of 600 planted wrong facts confirmed (`runs/verify3_added/`) | 92 of 35,430 facts confirmed, 23 flagged; 1 of 17,715 lessons with every fact confirmed; 0 of 600 planted wrong facts confirmed (`runs/verify3_gaps/`) |
| Shown to learners | 0 | 1 |
| In the app | Fetched only by a reviewer's device (decision D71) | The one pack with the confirmed lesson (`topics-0511-1`) is fetched when a learner opens it; the 408 packs in which every lesson waits are fetched only by a reviewer's device (decision D71); held lessons are shown in reviewer mode only |

## Known limits

- Written, read, corrected and audited by AI models of one family. No teacher or subject expert has read them.
- In the last sample audit of the topic lessons about one lesson in eight still had a small fault; lessons outside the sample can
  carry such faults.
- 55 topic lessons were read and corrected by another model than the rest (`claude-sonnet-5-6`), after a run was ended by the
  first model's safeguards (D69, addenda 15 and 16).
- A held lesson is not a wrong lesson, and a confirmed lesson is not proven right: the checker matches sentences of saved
  sources (see `data_cards/fact_verification.md`).
- The topic lists show what curricula ask for; a lesson is a first step on its topic, not a full course.
- These lessons are exploratory additions (plan section 6e). They are part of no registered hypothesis.

Records: `DECISIONS.md` (D65, D69, D70, D71), `BENCHMARKS.md`, `scripts/added_content/`, `runs/added/`, `runs/verify3_added/`,
`runs/verify3_gaps/`.
