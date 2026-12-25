# Vidya Open: Ethics, safety and regulatory review

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

Reviewed on 12 November 2026 (version 2, deep review); numbers, licences and translation rules updated 21 November 2026 (version 3); translation status and licence lines updated 17 December 2026.

## In plain words

This document asks one question from every side: **could Vidya Open hurt anyone, break a law, or mislead anyone?**

The short answers:

- **Privacy.** The app has no accounts, no adverts and no tracking. What a learner does stays on their own device. We cannot see it, so we cannot leak it or sell it.
- **Children.** The app is built for children from the start: the smallest amount of data, safe defaults, plain words, and the AI tutor stays off for younger age groups unless a grown-up switches it on.
- **AI.** No AI marks work, places learners or gives certificates. Code does that. AI is used in three small jobs only (an optional tutor that may only repeat lesson text, a checker that judges sources, and a translator), and each one is labelled.
- **Truth.** A fact reaches learners only after three independent publisher families confirm it, or a named human expert approves it. We test the checker with false facts on purpose.
- **Teaching standard.** The app uses well-known methods from learning research (mastery, practice testing, spaced review, pictures with words, fast feedback) and follows UNESCO, accessibility and open-science standards. Section 13 lists them.
- **Honesty about limits.** Translations are machine-made and say so. Certificates are not official qualifications and say so. Safety mode cannot guarantee safety and says so.

**What this document is not:** it is a careful self-check written by the project, with help from an AI assistant. It is **not legal advice**. Items marked ⚠️ need a human, and section 16 lists the questions to take to a lawyer or data-protection officer before a public launch.

Legend: ✅ done and tested in the code · ⚠️ a person must act before launch · ℹ️ for information.

---

## 1. How this review was done

1. We listed everyone the project could affect (section 2).
2. For each group we asked what could go wrong, how likely it is, and how bad it would be (section 3, the risk register).
3. We checked the design against the main rules that apply to a free learning app used by children in the UK, the EU and the US (sections 4 to 7), and against research-ethics practice (section 11).
4. We wrote down what is done, what is not, and who must act (sections 15 and 16).

Laws change. The dates and rules below were checked against public sources on 12 November 2026 (listed at the end). Re-check them before launch.

## 2. Who could be affected

| Group | Why they matter |
|---|---|
| Child learners (0 to 17) | Most at risk from wrong content, data misuse and unsafe design. They cannot weigh risks like adults |
| Adult learners | May rely on lessons for health, money, law or work decisions |
| Learners in places where study is restricted (for example girls in Afghanistan) | Discovery of the app could put them in danger |
| Parents, guardians and teachers | Decide for children; may see progress data |
| Speakers of low-resource languages | Get weaker machine translation, so risk getting worse lessons |
| Publishers whose pages are read for fact-checking | Have rights over their text and their servers |
| Future contributors and reviewers | Need fair credit and clear rules |
| Other researchers | Rely on the results being honest and repeatable |

## 3. Risk register

Likelihood and impact are judged Low, Medium or High **after** the safeguards listed.

| # | Risk | Safeguards in place | Likelihood | Impact | Still to do |
|---|---|---|---|---|---|
| R1 | A lesson teaches something false | 3-family fact gate; maths computed twice; planted-false test (registered run, 18 Dec 2026: 2 of 1,405 accepted, both scrambled sentences; the registered safety test, fewer than 1%, holds. Development: 1 of 1,397 accepted, a circular sentence; guard added); continuous re-checks; DECISIONS log | Low | High | ⚠️ External teacher review; a public way to report errors |
| R2 | The AI tutor says something wrong or unsafe | Off by default; may only repeat lesson text; verifier blocks unproven sentences (7,378 of 7,436 planted errors blocked across all subjects; 0 of 1,852 genuine sentences wrongly blocked); labelled as AI; grown-up gate for younger profiles | Low | Medium | ⚠️ About 0.8% of planted errors pass (58 of 7,436): keep it optional, keep testing |
| R3 | A machine translation changes the meaning | Numbers and signs checked; round-trip meaning check; a lesson is shown in a language only if every sentence passes, otherwise the clean English lesson with a label (never half-translated); label on every translated lesson | Medium | Medium to High (health lessons) | ⚠️ Native-speaker review, health lessons first |
| R4 | A learner in a dangerous place is discovered | Calculator disguise with PIN; encrypted progress; no network calls; honest warning that this cannot guarantee safety | Low to Medium | Very high | ⚠️ Local safety advice before any promotion in such places; security review of safety mode |
| R5 | A child's data is exposed | No accounts, no server, no analytics; data encrypted on the device; minimum data (nickname, age group) | Low | High | ⚠️ Guidance for shared devices; note for schools on the export file |
| R6 | Someone treats a certificate as an official qualification | Printed on every certificate: "not an official qualification" | Low | Medium | ℹ️ Keep the wording in every language |
| R7 | Someone relies on a health, law or money lesson as personal advice | "General education, not advice" notice on these lessons | Medium | Medium to High | ⚠️ Review by a qualified first-aid trainer and a health professional |
| R8 | The project breaks a publisher's terms or copyright | Only sites that allow automated access; robots.txt and refusals respected; honest identity; text never redistributed; quotes of 25 words at most | Low | Medium | ⚠️ Lawyer to confirm the text-mining position (section 8) |
| R9 | The translation model's non-commercial licence is breached | Translated packs marked CC BY-NC 4.0; documented | Low | Medium | ⚠️ Use a commercially usable model before any commercial use |
| R10 | Results are overstated | Preregistration; every failure logged; plain-words sections state limits; no "first in the world" claims | Low | Medium | ℹ️ Keep "exploratory" labels until confirmatory runs are done |
| R11 | Content is biased or one-sided (history, religion, civics) | Neutral overviews; multiple perspectives asked for in CONTRIBUTING | Medium | Medium | ⚠️ Reviewers from different regions and traditions |
| R12 | Weak languages get a second-class product | Per-language quality reported openly; lessons that do not fully pass are shown in clean English rather than being shown wrong or half-translated | High | Medium | ⚠️ Prioritise native reviewers for the weakest languages |
| R13 | Someone uses the open code to build a harmful or deceptive app | Open licence cannot prevent this; integrity fingerprints show whether a pack is the genuine one | Low | Medium | ℹ️ Signed releases planned (v0.2) |

## 4. Privacy and data protection

**The main design choice:** the project runs no server and holds no learner data. Everything a learner does is stored on their own device.

| Question | Answer | Status |
|---|---|---|
| What personal data does the app store? | A nickname, an age group (not a date of birth), an emoji, progress and settings. Stored only on the device | ✅ |
| Is it encrypted? | Yes: AES-GCM, with a key derived from the PIN by PBKDF2 when safety mode is on | ✅ |
| Does the app send anything out? | No. After install it makes no network calls for lessons or progress | ✅ (tested offline in the app test) |
| Are there adverts, analytics, cookies for tracking, or profiling? | None | ✅ |
| Who is the "data controller"? | For data that never leaves a device and that the project cannot access, the project is very likely not a controller. A school that collects the teacher export **is** a controller for that file | ⚠️ confirm with a data-protection officer; write the note for schools |
| What about the web host? | Whoever hosts the download page will see visitors' IP addresses in server logs, like any website | ⚠️ choose a host with minimal logging and publish a short privacy notice |
| What about the optional AI tutor download? | The model is fetched once from a public server, which can see the device's IP address. It is opt-in and explained on screen | ✅ shown in Settings · ⚠️ name the server in the privacy notice |
| Translated language packs | Fetched from the same host as the app when a language is chosen; then offline | ℹ️ same as the web host point |
| Can a learner delete their data? | Yes: Settings has "Delete all learners and progress", and clearing the browser's site data does the same. Nothing exists elsewhere | ✅ · ⚠️ add deleting one learner without deleting the others |
| Shared family or school devices | Profiles on one device can be opened by anyone who has the device, unless safety mode with a PIN is on | ⚠️ say this clearly in the first-run screen |

**UK law note.** UK data-protection law (UK GDPR and the Data Protection Act 2018) was amended by the Data (Use and Access) Act 2025. Since 5 February 2026, online services likely to be used by children must take "children's higher protection matters" into account when designing the service. A separate code of practice for education technology has been promised. Vidya Open's "collect nothing" design is the strongest answer to both, but the author should read the edtech code when it is published. ⚠️

## 5. Children: the UK Children's Code, standard by standard

The Children's Code (Age Appropriate Design Code) has 15 standards. It applies to online services likely to be accessed by children. Even where the project may fall outside the law (it processes no data on a server), we treat the Code as the design standard.

| # | Standard | How Vidya Open meets it | Status |
|---|---|---|---|
| 1 | Best interests of the child | Free, no adverts, no dark patterns, learning-first design, honest labels | ✅ |
| 2 | Data protection impact assessment | This document covers the same ground informally | ⚠️ write a formal DPIA before launch (ICO template) |
| 3 | Age-appropriate application | Age group chosen at profile creation changes the design (pictures, read-aloud, tap-to-count for 0–5); AI tutor gated for younger groups | ✅ |
| 4 | Transparency | Plain-words explanations in Settings; labels for AI, translation, verification and certificates | ✅ · ⚠️ a short child-friendly privacy notice |
| 5 | Detrimental use of data | No data is used for anything except showing the learner their own progress | ✅ |
| 6 | Policies and community standards | No user-to-user features, so no community rules are needed | ℹ️ |
| 7 | Default settings | Most private by default: nothing shared, AI off, no network | ✅ |
| 8 | Data minimisation | Nickname and age group only | ✅ |
| 9 | Data sharing | None. The teacher export is a file the adult chooses to save | ✅ |
| 10 | Geolocation | Not used | ✅ |
| 11 | Parental controls | Parent/teacher view shows progress; children can see that it exists | ✅ · ⚠️ show the child a clear sign when the adult view is used |
| 12 | Profiling | None. "Adaptive" features only use the learner's own answers on the device to pick the next exercise | ✅ |
| 13 | Nudge techniques | Stars and medals reward learning. No streak pressure, no timers that punish, no prompts to give data | ✅ · ⚠️ keep rewards gentle as features grow |
| 14 | Connected toys and devices | Not applicable | ℹ️ |
| 15 | Online tools | "Delete all learners and progress" and the progress export are in Settings | ✅ · ⚠️ add single-learner delete |

**US law note (COPPA).** The amended COPPA Rule has applied in full since 22 April 2026. It covers operators of commercial websites and apps that collect personal information from children under 13. Vidya Open collects none on any server, shows no adverts and is not commercial, so it is very likely outside COPPA; the design would meet its core demand (no collection without verified parental consent) in any case. ⚠️ Re-check if accounts, cloud sync, analytics or any payment are ever added.

**UK Online Safety Act.** The app has no chat, comments, uploads or search of other users' content, so the duties for user-to-user and search services should not apply. ⚠️ Re-check if any sharing feature is added.

## 6. Artificial intelligence: what the AI does and does not do

| Job | Does AI do it? | Who or what does it |
|---|---|---|
| Mark answers, decide mastery, run tests | **No** | Deterministic code, checked by a second program |
| Place a learner at a level | **No** | A code-based placement test |
| Issue certificates | **No** | Code, with a fingerprint anyone can check |
| Decide which lessons a learner may see | **No** | The 3-family fact gate and human approvals |
| Explain a lesson in other words (optional tutor) | Yes, on the device | May only repeat verified lesson text; every sentence checked; labelled |
| Judge whether a source sentence supports a fact | Yes, at build time | A small open model that only says yes, no or unsure; tested with planted false facts |
| Translate lessons | Yes, at build time | An open translation model; outputs checked and labelled |
| Write lesson drafts | Yes, during development | An AI assistant drafted text under the author's direction; no draft is trusted without the checks above |

**EU AI Act.**
- **Transparency (Article 50)** has applied since 2 August 2026. People must be told when they are interacting with an AI system, and AI-generated content must be marked. The app labels AI tutor answers and machine translations. ✅
- **High-risk education uses (Annex III).** AI used to decide admission, evaluate learning outcomes, assess the right level of education, or monitor tests is high-risk. These duties now apply from 2 December 2027 (moved from 2 August 2026 by the Digital Omnibus, Regulation (EU) 2026/1744). Vidya Open keeps AI **out** of all four uses. ℹ️
- **Standing rule:** if an AI model is ever allowed to mark, place, certify or monitor learners, stop and do a full high-risk review first. ⚠️
- **Roles.** The project builds on open models made by others and offers a free, open-source tool. Whether that makes the project a "provider" or "deployer" under the Act depends on facts a lawyer should assess. ⚠️

**Children and generative AI.** International guidance (for example UNESCO's 2023 guidance on generative AI in education) advises caution with young children and a minimum age of 13 for independent use. In line with that:
- the AI tutor is **off by default** for everyone; ✅
- for age groups that can include under-13s (0–5, 6–10, 11–14), it stays off unless a grown-up confirms and switches it on; ✅ (added 12 November 2026)
- every lesson, quiz and test works fully without it. ✅

**Known weaknesses of the AI parts, stated openly.**
- The tutor checker let through about 0.8% of planted errors in testing (58 of 7,436).
- The source-judging model is English-only and was trained on general text; it can be wrong. That is why three publisher families are required and why planted false facts are run on every build.
- Translation quality differs a lot between languages (from 78% to 96% of lesson sentences passing automatic checks; a lesson is shown in a language only if all of its sentences pass), and automatic checks cannot catch every error.

## 7. Truth, corrections and honest communication

- **Before a fact is shown:** three independent publisher families must each contain a real sentence that means the same thing, or a named human expert must approve it (recorded in `reviews/approvals.json` with name, role and date). ✅
- **Independence is strict:** publishers with one owner count once (all US government agencies are one family; all Wikimedia sites are one family). ✅
- **Fire drill:** on every build, false facts are planted. If any is accepted, the build is not trustworthy. Result in development: 1 of 1,397 planted false facts was accepted (a circular sentence in the fresh set); by the project's own zero rule this is reported as a failure and a guard was added. Result of the registered run (18 December 2026, once): 2 of 1,405 were accepted, both sentences scrambled by a word swap; the registered safety hypothesis (fewer than 1%) holds, the strict target of zero was missed by two, and both are quoted in DECISIONS.md (addendum to D64). ⚠️
- **When we were wrong:** earlier checker versions did accept false facts. This is written down in DECISIONS.md (D8, D13) with the fix, and each case is now a permanent test. ✅
- **Corrections:** ⚠️ before launch, publish a simple public way to report an error (for example the project's issue tracker) and a promise on how fast held or wrong content is withdrawn.
- **Claims:** documents say "exploratory" until the preregistered runs are done; the project does not claim to be the first or the best. ✅

## 8. Copyright, licences and the pages we read

| Item | Licence or basis | What it means | Status |
|---|---|---|---|
| Lesson text, exercises, pictures, mascot | CC BY-SA 4.0, original work | Anyone may reuse with credit, sharing adaptations under the same licence | ✅ |
| Software | GNU AGPL-3.0-only; a separate paid commercial licence is available from the author (COMMERCIAL.md) | Anyone may reuse and change it, but every copy and changed version must stay free and open, including when offered over a network | ✅ |
| Use of the name | Ethical Charter (ETHICAL_CHARTER.md, D47) | Only versions that never work against learners (no surveillance, weapons, policing, deception or gatekeeping) and never charge a learner may be called Vidya Open | ✅ |
| Translated packs | CC BY-NC 4.0 | Non-commercial only, because the translation model (NLLB-200) is CC BY-NC | ⚠️ commercial reuse needs a different model |
| Source-judging model | Open licence stated on its model page | Used only to judge, at build time | ⚠️ record the exact licence and revision in the release notes |
| Optional on-device tutor model | Open model fetched by the user | Not bundled | ℹ️ |
| Pages read for fact-checking | Each publisher's own terms (for example CC BY-SA for Wikipedia, CC BY for OpenStax, Open Government Licence for NHS and GOV.UK, public domain for most US government pages) | Text is read, cached on the build machine only, and **never redistributed**. Packs keep a web address and a fingerprint; reports quote at most 25 words with the source named | ✅ |
| Oak National Academy lesson text (D35) | Open Government Licence v3.0. Unlike the pages above, this text **is** redistributed inside the app | Only Oak's own text is used (key points, key words, misconceptions, quiz text). Pictures, videos, slides and worksheets are left out because not all are openly licensed. Every lesson links to the original and carries the notice "Contains public sector information licensed under the Open Government Licence v3.0. Source: Oak National Academy". Vidya Open does not claim Oak endorses it | ✅ text; ⚠️ ask Oak to confirm the reading of its terms before public launch |
| Unicode CLDR number data (D31) | Unicode License v3 (permissive; notice kept) | Digits and number formats per language in `app/data/locales.json`; version 48.2.0 recorded | ✅ |
| Sites that block AI crawlers (D33) | Their robots.txt | Not read at all, even when the content is free: WHO, UNESCO and others are listed with the reason in `data_cards/government_sources.md`. The crawler always uses its honest name and never pretends to be a browser | ✅ |
| Other countries' curricula (D37, planned) | NCERT textbooks: copyrighted, republication prohibited. Singapore MOE syllabuses: all rights reserved. Common Core: purpose-limited public licence. NGSS: free for non-commercial use. France (Eduscol): Licence Ouverte / Etalab 2.0, third-party content excluded. IB: no licence for public websites | Topic order only, in our own words, for India, the USA and Singapore; real text only from France; the IB is excluded | ⏳ planned; each licence re-checked on the day it is used |

**How we behave towards publishers.**
- We identify ourselves honestly on every request (project name and the author's ORCID). We never pretend to be a browser. ✅
- We obey robots.txt, wait between requests, obey "slow down" answers, and do not use sites that refuse automated access. Several did refuse, and they were dropped. ✅
- **AI opt-outs are respected:** if a site's robots.txt blocks AI crawlers by name, we do not use it, even though we only check facts and train nothing. Commercial dictionaries and Khan Academy are not used because their terms restrict automated use. ✅
- Nothing in the project suggests that any publisher, UNESCO or Brunel University endorses it. ✅

**Text and data mining.** Reading public pages by program to check facts is a form of text and data mining. UK law has an exception for non-commercial research with lawful access; EU law has research and general exceptions with opt-outs. Our use (non-commercial research, small volumes, no redistribution, opt-outs respected) is designed to fit, but ⚠️ a lawyer should confirm this before the project is used commercially or at scale.

**Name.** ⚠️ Run a trademark search for "Vidya Open" before launch.

## 9. Safety mode and learners at risk

The calculator disguise exists for learners whose education is forbidden or dangerous.

- It hides the app's name and face behind a working calculator, and unlocks with a PIN. Progress is encrypted with that PIN. ✅
- The app says plainly that this **makes the app less noticeable but cannot guarantee safety**. ✅
- What it cannot hide: the app may still appear in browser history, installed-app lists, device storage, or network logs at the moment of first download. A person who inspects the device carefully could find it. ℹ️
- ⚠️ Before promoting the app to at-risk groups: get advice from organisations with safety experience in that place; ask an independent security reviewer to test safety mode; write a short "staying safe" guide (private browsing, deleting history, sideloading from a trusted person by USB).
- ⚠️ Never publish stories, photos or numbers that could identify at-risk learners or the people who help them.

## 10. Content safety

- Health and law lessons carry the notice "general education, not medical or legal advice", in every language. ✅
- Lessons give no diagnosis, no medicine doses and no treatment plans, so the app is not a medical device. ℹ️
- First aid follows widely taught basics. ⚠️ Review by a qualified first-aid trainer before launch.
- Home activities tell children to ask a grown-up for anything hot, sharp or electrical. ✅
- Security and defence topics stop at history, ethics and humanitarian law. No weapons or tactics. ✅
- Chemistry, biology and computing lessons stay at school-level concepts, with no instructions that could cause harm. ✅ · ⚠️ keep a written "do not teach" list as higher levels are added.
- Religion is a neutral overview of world religions. History and civics should show more than one perspective. ⚠️ Reviewers from different regions.
- Safeguarding: the app has no chat and no contact between users, which removes the main online risks to children. ✅ If humans ever tutor through the app, a safeguarding policy and background checks would be needed. ⚠️

## 11. Research ethics and integrity

- **No human participants.** All studies are computational. "Learners" in the studies are simulations. No personal data is collected or analysed. ✅
- **Ethics approval.** Work with no human participants and no personal data normally does not need ethics-committee approval. ⚠️ Confirm against Brunel University London's research-ethics rules for independent student work, and keep the answer on file.
- **Preregistration.** The plan is fixed on OSF before confirmatory runs. Exploratory results are labelled as such. Null and negative results are reported. ✅
- **Reproducibility.** Fixed random seed, SHA-256 for every file, a Merkle root for each release, run manifests, and a one-command rebuild. ✅
- **Honest record.** Every change made after seeing results is logged with the reason (DECISIONS.md), including our own mistakes. ✅
- **AI assistance.** The software, lesson drafts and documents were prepared with the help of an AI assistant (Claude, by Anthropic), under the author's direction. The author set the goals, made the decisions recorded in DECISIONS.md, and is responsible for the work. AI tools are not authors. ⚠️ Keep this statement, or the venue's own wording, in any paper or preregistration.
- **Authorship.** One author, the sole copyright holder; no co-authors. Later contributors are thanked, with their role recorded (AUTHORS.md, GOVERNANCE.md). ✅
- **Conflicts of interest.** None declared: no funding, no payments, no commercial partner. ⚠️ Update this if that changes.
- **Any future study with real learners,** above all children, needs ethics approval, informed consent from parents or guardians, the child's own agreement, safeguarding, and a data-protection plan **before** it starts. ⚠️

## 12. Fairness and inclusion

- **Languages.** 16 languages are translated. Every lesson sentence was reviewed by an AI reviewer, and each language passed blind AI audits with 0 serious errors (136 audits, 60 of them failed and were fixed; BENCHMARKS.md, 17 December 2026). A lesson is shown in a language only if every one of its sentences passed the checks; otherwise the learner sees the clean English lesson, labelled (decision A4, 21 November 2026). Today all 161 lessons are shown in each of the 16 languages. ⚠️ No native speaker has checked any language yet; the word choices to check first are listed per language in `review/native/`.
- **The app's own buttons and menus are translated into the same 16 languages** (added 12 November 2026). The shortest button words come from a word list drafted by an AI assistant; longer text is machine-translated with the same checks as lessons; texts the open model could not translate safely were drafted by an AI assistant and kept only if they passed the same automatic checks (D49, 21 November 2026; labelled `ai-draft`); anything that still fails stays in English. Counted words follow each language's plural rules (D50). Right-to-left languages mirror the whole page. ✅ Every interface text was then reviewed by an AI reviewer and blind-audited (D61); 1,575 to 1,580 of 1,580 are translated per language. ⚠️ None of it has been checked by a native speaker yet.
- **Design and culture.** The look is inspired by the colours of ancient Indian places of learning (indigo, saffron, terracotta, sandalwood, teal) and simple geometric patterns. It deliberately uses **no religious symbols**, so that it belongs to learners of every faith and does not mark a learner's device with any religion. ✅
- **Screens.** One layout adapts to phones, tablets, laptops and desktops, in light and dark; an automatic test checks five screen sizes on every build. ✅ · Reported by the author: v0.1 and a v0.2 build were tested on a laptop, and the author ran it from Netlify successfully. ⚠️ Phones and tablets are still only emulated; try real devices and other browsers before launch.
- **Accessibility.** An automated WCAG 2.1 A/AA audit of 74 screens (axe-core 4.14.0, 25 December 2026) finds 0 violations. Read-aloud, large text, high contrast, reduced motion and keyboard use are supported. ✅ Automated tools find only part of the problems. ⚠️ Test with blind, deaf, dyslexic and motor-impaired learners.
- **Devices.** The app is a web app that works offline on low-cost phones; the optional AI tutor needs a stronger device and is never required. ✅
- **Cost.** Free, with no in-app purchases and no data used after install. ✅
- **Culture.** Examples, names and pictures should reflect many places. ⚠️ Review as content grows.

## 13. The learning standards we follow

This section shows the standard the project holds itself to: which teaching methods the app uses, why, and which outside standards it follows.

**Teaching methods built into the app.** Each one is a well-known method from learning research. The last column says where it is in the app.

| Method | What it means in plain words | What research says | Where it is in Vidya Open |
|---|---|---|---|
| Mastery learning | Do not move on until you really know the step | Proposed by Benjamin Bloom (1968); widely studied since | A lesson is "mastered" only after several right answers in a row, with a stricter rule when guessing is easy; a failed review takes mastery away |
| Practice testing (retrieval practice) | Trying to recall an answer teaches more than re-reading it | Rated "high utility" in the large review by Dunlosky and colleagues (2013) | A quiz after every lesson; unit and level tests; typed answers instead of yes/no where possible |
| Spaced practice | Come back to things after a gap, with growing gaps | Also rated "high utility" by Dunlosky and colleagues (2013) | Reviews are scheduled after longer and longer gaps; flashcards use the Leitner box system (1972) |
| Mixed practice (interleaving) | Mix different kinds of question instead of one kind at a time | Shown to help, especially in maths (for example work by Rohrer and Taylor) | "Mixed practice" draws questions from every lesson the learner has seen |
| Worked examples | Show a solved example step by step before asking | A core finding of cognitive load theory (Sweller) | Step-by-step examples in maths lessons |
| Words plus pictures | People learn better from words and pictures together than from words alone | Mayer's multimedia principle; Paivio's dual coding | A checked picture in every lesson; picture word lists; small simulations |
| Fast, specific feedback | Say at once what was wrong and why | Feedback is among the strongest influences on learning (Hattie and Timperley, 2007) | Every wrong answer gets an explanation; common mistakes are diagnosed in maths |
| Start at the right level | Do not make people repeat what they know or skip what they need | The basis of adaptive teaching | A placement test finds the starting lesson; prerequisites are checked |
| Support that can be removed (scaffolding) | Give extra help first, then less | From Vygotsky's and Bruner's work | "Easy words" and "Go deeper" versions of every lesson; read-aloud; hints |
| Clear language | Text should match the reader's level | Readability research | Every lesson's reading level is measured (Flesch-Kincaid); lessons that were too hard were rewritten |

**Outside standards the project follows.**

| Area | Standard | How it is used |
|---|---|---|
| School levels | UNESCO ISCED 2011 (levels 0 to 8) | Every lesson has a level, from early childhood to doctorate |
| Subjects | UNESCO ISCED-F 2013 (80 detailed fields) | Every one of the 80 fields has a place and a starter lesson |
| Languages | ISO 639-3 (7,923 language codes) | Every language has a slot; text direction is recorded |
| Accessibility | WCAG 2.1, levels A and AA | Automated audit on every build: 0 violations on 74 screens (25 December 2026) |
| Open licences | Creative Commons BY-SA 4.0; GNU AGPL-3.0-only; Ethical Charter | Content and code are free to reuse with credit, and must stay free and open |
| Open science | Preregistration (OSF); FAIR-style data cards; SHA-256 and Merkle fingerprints; fixed random seed | Anyone can repeat and check every result |
| Statistics | Exact (Clopper-Pearson) confidence intervals; corrections for multiple tests | Stated in the preregistration before results |
| Children's design | UK Children's Code (15 standards) | Section 5 of this document |

**What we do not claim.** These methods are supported by research in general. **We have not yet shown that Vidya Open itself makes anyone learn better**: no real learners have been studied. The app's lessons are short starters in most subjects, not full courses, and they are not aligned to any one country's national curriculum or exam board. Showing real learning gains needs a proper study with real learners and ethics approval (section 11).

**Sources for the methods** (well-known works; check the exact references before citing them in a paper): Bloom, "Learning for Mastery" (1968) · Dunlosky, Rawson, Marsh, Nathan and Willingham, "Improving Students' Learning With Effective Learning Techniques" (2013) · Leitner, "So lernt man lernen" (1972) · Rohrer and Taylor on interleaved practice (2007) · Sweller on cognitive load and worked examples (1988 onward) · Mayer, "Multimedia Learning" (2001) · Paivio on dual coding (1971 onward) · Hattie and Timperley, "The Power of Feedback" (2007).

### 13a. "Learn a language" sources and fonts (added 2026-11-12)

- **Wiktionary words** are CC BY-SA 4.0. Each course file names the source and licence, and the README credits Wiktionary
  editors. Share-alike applies to those word lists: anyone reusing them must keep the same licence.
- **Unicode CLDR** data (letters, days, months) is under the Unicode licence, which allows this use with the notice kept.
- **Noto fonts** are under the SIL Open Font Licence 1.1; the licence text ships in `app/fonts/LICENCE-FONTS.txt`.
- **Honesty rule:** a language with too little checked data gets an "information only" module that says so, rather than an
  invented course. No language is presented as "taught" when it is not. This matters most for small and endangered languages,
  whose communities should decide how their language is taught; the app invites native speakers to add and check words.
- **No speech data is collected.** "Listen" uses the phone's own text-to-speech; nothing is recorded.

## 13b. Easier and deeper lesson views, and Find lessons (D54–D56, added 22 Nov 2026)
- **AI-simplified sentences shown to children.** "Easy words" sentences are written by a free open model (Qwen2.5-1.5B-Instruct,
  Apache-2.0) run on the project's own computer, never on a learner's data. Each one is shown only if three separate AI judges agree it
  finds no change from the checked original, with the same numbers and subject words, and it is really easier for that age. A spot
  check of 50 accepted sentences still found 6 clear changes of meaning (12%), so **the lesson's exact checked words are always shown
  right under every simpler sentence** (D58); the simpler version is a reading help, never a replacement. Simplified sentences are shaded, and a note under the lesson says how many were simplified
  and checked. The Standard lesson is always one tap away. No teacher or native speaker has reviewed the Easy sentences yet; this is
  stated in the data card (`data_cards/easy_level.md`).
- **Go deeper adds no text.** It only places the lesson's own key words, common mistakes and questions next to the key point they belong
  to (pointers, tested on every lesson).
- **Tone and age.** Casual words are blocked for learners aged 9 and over, and the model is told the lesson's age band, so adults are not
  addressed like small children.
- **New data kept on the device only:** saved filters, the last filter, and the questions a learner got wrong (for "redo my mistakes",
  capped at 500). Like all progress, they never leave the device, are deleted with "Delete everything", and are wiped from view when the
  app is disguised.
- **Safety mode.** If the app is disguised as a calculator or quick-hidden during a timed test, the test is dropped and nothing is drawn
  or saved; no screen can draw while disguised (browser-tested).
- **Self-ratings and mistakes (D57).** "Explain it back" answers are not saved; the 😀/😐/😕 self-rating is a private note that never changes mastery, stars or reviews. Mistakes come back at most 10 at a time with gentle wording, so a learner who misses days is never faced with a large "overdue" pile.
- **Accessibility.** The new screens were added to the automated audit: 0 problems on 27 screens.

## 13c. The rebuilt lesson page (D59, added 23 Nov 2026)
- **No guessing in "Why?":** after an answer the app shows the lesson sentence that answers it only when that sentence shares enough
  words with the question (50,543 of 79,626 questions); otherwise it shows nothing rather than an unrelated sentence.
- **No broken questions:** 13 quiz questions that pointed at a picture or a bold word the app cannot show were removed at build time from
  every pool and listed in `runs/levels/hidden_questions.json`, so a learner is never marked wrong on a question they could not see.
- **Age care:** common mistakes are shown from age 8 and "Explain it back" from age 9, so the youngest learners see a short, calm page.
- **Accessibility:** focus moves to the lesson text when the reading mode changes, with a spoken label; the floating bar comes back with the
  Tab key and never covers the last card; arrow keys never act while a learner is typing or choosing an answer; tab names are always shown in full; the new parts use the theme colours, and the audit finds 0 problems on 44 screens, including dark, battery-saver and right-to-left versions (axe-core 4.14.0).
- **Pictures add no facts:** pictures follow the theme by colour rules only; every picture is checked by code, and a number that the lesson
  does not state fails the test. The lesson map uses only the lesson's own key points and key words. Pictures that would state a
  relationship (arrows, cycles, timelines) wait until after the freeze and the 3-source check.
- **Warm-up, not pressure:** one skippable question from the previous lesson, at most once a day per lesson; it never lowers progress.
- **Retry, not punish:** "Retry the missed questions" lets a learner try again at once; it does not change the 1-3-7 day plan or the mastery rule.
- **Easy words:** "Why?" only appears when it really fits, broken questions are gone, and the page stays simple for young children.

## 14. Environment

The build runs on an ordinary computer without a graphics card. One full build takes minutes; translating one language takes about 17 minutes on two processor cores. Learners' devices do no heavy computing unless the optional AI tutor is switched on. ℹ️

## 15. Before launch: the checklist

| # | Action | Who |
|---|---|---|
| 1 | Lawyer or data-protection officer reviews this document and section 16 | Project lead |
| 2 | Formal DPIA using the ICO template | Project lead |
| 3 | Short privacy notice and a child-friendly version, naming the web host and the AI-tutor download server | Project lead |
| 4 | Note for schools: the progress export makes the school a data controller | Project lead |
| 5 | Confirm with Brunel: research-ethics position and intellectual-property policy for student work | Project lead |
| 6 | External review of health and first-aid lessons | Qualified reviewer |
| 7 | Native-speaker review of translations, health lessons first | Reviewers |
| 8 | Accessibility testing with disabled learners | Reviewers |
| 9 | Independent security review of safety mode; local safety advice for at-risk regions | Security reviewer |
| 10 | Public error-report route and correction policy | Project lead |
| 11 | Trademark search for the name | Project lead |
| 12 | Sanctions and export check before partnering in sanctioned regions | Project lead, with a lawyer |
| 13 | Record exact model names, licences and revisions in the release notes | Project lead |

## 16. Questions to take to a lawyer

1. For learner data that never leaves the device, is the project a data controller at all under UK and EU law? What changes if we host the download page?
2. Do the Children's Code and the 2025 "higher protection" duty apply to an offline web app with no server-side processing? Does the planned edtech code change this?
3. Under the EU AI Act, is the project a "provider", a "deployer", or neither, for the optional tutor and for machine-translated content? Is the labelling enough for Article 50?
4. Is our fact-checking use of public pages covered by the UK and EU text-and-data-mining rules, including for publishers outside the UK and EU?
5. What does the non-commercial licence of the translation model mean for the translated packs, for schools that charge fees, and for NGOs?
6. Can the project be offered in countries under UK, EU or US sanctions, and are there export rules for the encryption used?
7. Who owns Vidya Open under Brunel's policy on student work, given that it was made independently?
8. What liability could arise from health, first-aid or legal lessons, and are our notices enough?
9. If real learners are ever studied, what approvals and agreements are needed in each country?

## 17. What would change this assessment

Re-do this review before adding any of these: accounts or cloud sync; analytics; adverts or payments; chat or sharing between users; AI that marks, places, certifies or monitors; human tutors; collecting any data for research; a commercial partner.

---

### Sources checked for this review (12 November 2026)

- EU AI Act timing after the Digital Omnibus: [Jones Walker](https://www.joneswalker.com/en/insights/blogs/ai-law-blog/yes-august-2-still-matters-the-eu-approved-a-high-risk-ai-delay-but-most-trans.html) · [Gibson Dunn](https://www.gibsondunn.com/eu-ai-act-omnibus-agreement-postponed-high-risk-deadlines-and-other-key-changes/) · [SIG summary](https://www.softwareimprovementgroup.com/blog/eu-ai-act-summary/) · [WINS Solutions on education](https://www.winssolutions.org/eu-ai-act-education-deadline-deferred/)
- Amended COPPA Rule: [Davis Polk](https://www.davispolk.com/insights/client-update/ftc-prioritizes-coppa-enforcement-new-compliance-obligations-take-effect) · [Foley Hoag](https://foleyhoag.com/news-and-insights/blogs/security-privacy-and-the-law/2026/july/the-amended-children-s-online-privacy-protection-act-(coppa)-regulations-what-your-business-needs/) · [Eversheds Sutherland](https://production.jdsupra.com/legalnews/ftc-amendments-to-coppa-rule-effective-1335660)
- UK children's data: [ICO, Children's code](https://ico.org.uk/for-the-public/the-children-s-code-and-children-s-online-privacy/) · [ICO, Using children's information](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/using-childrens-information-a-guide/) · [DLA Piper](https://privacymatters.dlapiper.com/2026/06/uk-protecting-children-online-a-changing-regulatory-landscape/) · [5Rights on the Data (Use and Access) Act](https://5rightsfoundation.com/new-uk-data-law-what-does-it-mean-for-childrens-privacy/) · [nibusinessinfo](https://www.nibusinessinfo.co.uk/content/comply-childrens-code-protect-childrens-privacy-online)

These are law-firm and regulator summaries, used to check dates and scope. They are not a substitute for reading the laws or for legal advice.
