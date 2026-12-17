# The Vidya Open Ethical Charter

**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student,
Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

Version 1.0 · adopted 21 November 2026 (decision D47)

## In plain words

Vidya Open exists so that anyone, anywhere, can learn — for free, offline, and without being watched. Anyone may build on how it
works. But this was made for learning, and it must never be turned against the people it was made for. If you use the name
Vidya Open, you keep these promises. If you break them, you may not use the name.

---

## 1. Purpose

Vidya Open is for learning: for every human, of any age, in any language, free of charge, working offline, with nothing hidden
from the learner about where its facts come from.

## 2. What must stay true in every copy that carries the name

1. **No learner's data leaves their device.** No server receives it, no one collects it, nothing is sent to anyone.
2. **No accounts.** No learner has to sign up, log in or identify themselves to learn.
3. **No advertising.** Nothing is sold to the learner's attention.
4. **No tracking.** No analytics, telemetry, fingerprinting or profiling of any kind.
5. **No fact without its source.** Every fact shown can be traced to the publishers that state it, and the learner can see them.
6. **Never a charge to the learner.** No learner ever pays to learn, now or later, in money, data or attention.

## 3. Purposes it must never serve

Vidya Open, its code, its content and its design must not be used for:

1. **Watching people.** Monitoring, profiling or identifying learners — above all, children.
2. **Harm.** Weapons, military targeting, or the policing, surveillance or persecution of people.
3. **Deceit.** Misleading learners, or presenting a claim as checked when it was not checked.
4. **Exclusion.** Restricting who may learn by payment, identity, gender, religion, caste, nationality, language or politics.
5. **Denial.** Preventing anyone from receiving an education.

This charter restricts **purposes, not people**. A soldier's child learning arithmetic offline is exactly who Vidya Open is for. An
organisation building a surveillance tool on its design is not.

## 4. Honesty

**Never claim a fact was verified when it was not.** A lesson shown on the authority of a curriculum body says so. A machine
translation says so. A fact that has not passed the three-family check is not shown as checked. This is the heart of the project.

## 5. What is welcome, as long as the learner never pays

These help Vidya Open reach people, and are explicitly allowed:

- printing and distributing lessons, charging only for paper, printing and delivery;
- paid installation, hosting, training or support for schools, charities or governments;
- selling or donating devices with Vidya Open already installed;
- translating, adapting and extending it.

In every case the learner pays nothing, sees no advertising, and gives up no data.

## 6. Carrying it forward

Anyone who builds on Vidya Open keeps this charter with their work, states it where learners can find it, and passes the same terms
on to whoever builds on theirs.

## 7. The name

The name "Vidya Open" belongs to work that keeps this charter. Software that breaks it may not use the name, and the official
releases can always be told apart: every release is fingerprinted (SHA-256 for every file and one Merkle root) and can be signed.
A copy whose fingerprint does not match is not Vidya Open.

---

## How this relates to the licences

- **Code:** GNU Affero General Public License v3.0 only (`LICENSE`). Anyone may use, study, change and share it; anyone who runs a
  changed version for others must share their changes under the same licence.
- **Original lesson content:** Creative Commons Attribution-ShareAlike 4.0 (`LICENSE-CONTENT.md`).
- **This charter** is not an extra condition added to those licences: they stay standard, recognised open licences, so that schools,
  universities and governments can adopt Vidya Open. The charter is the project's public commitment and the condition for using the
  **name**. Using the name for a version that breaks the charter is a misrepresentation of the project.
- **Material from others keeps its own licence**, which this charter cannot change: Oak National Academy lessons (Open Government
  Licence v3.0), Unicode CLDR data (Unicode Licence v3), machine translations made with NLLB-200 (CC BY-NC 4.0), and the sources
  listed in `data/catalog/catalog.yaml`.

## Why the charter is not enforced by code

The only way to enforce ethics inside software is to make it report to someone — a licence check, a server, a kill switch. That is
the surveillance this charter forbids. Vidya Open is protected instead by its shape (no server, no accounts, no tracking: a version
that spies must visibly add all of that), by its fingerprints (a changed copy is provably not the real one), by this public charter,
and by the name.
