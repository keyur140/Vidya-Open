# Contributing to Vidya Open

**Project lead:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
*Conducted independently; not an official Brunel University London project.*

## In plain words

Want to help? Thank you. The rules are simple: never let an AI invent an answer (code must compute or check it), every
fact must be confirmed by 3 independent publishers before learners see it, only use content that is free to share, and run the
tests before you send a change. Translators and teachers are especially welcome.

Thank you for helping bring free education to every human. These rules keep the project accurate and reproducible.

## Golden rules

1. **Code computes, never a language model.** Answer keys, statistics and coverage numbers come from deterministic code only.
2. **Every answer key is checked twice.** A new exercise generator must emit a `verify` expression (SymPy) or a `rule` that the independent checker understands. The pack build fails on any mismatch.
3. **Only fully open content goes into packs** (CC0, public domain, CC BY, CC BY-SA, MIT, Apache-2.0). Non-commercial (NC) material may be counted in the Atlas, but is never bundled and never used for training.
4. **Change nothing silently.** After the OSF freeze, any change to methods goes into `DECISIONS.md` and `deviations.json`.
5. **No personal data.** Never add learner data, names or emails to the repository.

## Adding a new subject or language pack

1. Write lessons in the pack format (`vidya-pack/1`). See `vidya/maths/curriculum.py` and `build_pack.py` as the reference.
2. Keep `facts` short and checkable. They are the only sentences the tutor may quote.
3. Build it, then run `python run_all.py && python -m pytest tests` and confirm that all gates pass.
4. Set the pack's `language` (ISO 639-3) and `direction` (`ltr`/`rtl`).
5. Note in the pull request: sources used, licences, and your CRediT role. By contributing you agree that your code is licensed under GNU AGPL-3.0-only and your original content under CC BY-SA 4.0, and that your work follows the Ethical Charter (ETHICAL_CHARTER.md).
6. **Contributor agreement (required before any outside contribution is merged).** The project lead is the sole copyright
   holder of Vidya Open. Before a contribution is merged, the contributor signs a contributor licence agreement that lets the
   project lead also offer the contribution under other licence terms (for example a separate commercial licence); the
   contributor keeps the right to use their own work. Contributions without a signed agreement are not merged.

## Before every pull request

```
python run_all.py          # rebuilds everything; must print "All gates passed: True"
python -m pytest tests     # unit tests + JS/Python parity tests
python tests/e2e/app_e2e.py  # optional: full app test in headless Chrome
python verify.py           # hashes + byte-identical rebuild
```

## Recording your contribution

Add your CRediT role(s) to the pull-request description. AUTHORS.md is updated from these records.
