# Questions and answers

**Does it really work without internet?**
After the first visit, yes. The app is saved on the device. Lesson packs in other languages are saved the first time they are opened, so open the subjects you want while you still have internet. The privacy benchmark measured 0 requests to other hosts while learning.

**Do I need an account?**
No. There is no sign-up and no server that holds learner data. Progress stays on the device.

**Who translated the lessons?**
An open machine-translation model made the first draft. An AI reviewer then checked every sentence and rewrote the wrong ones, and separate AI graders checked samples blind. No native speaker has reviewed them yet. See [How a translation reaches a learner](How-translation-works).

**Why do you show 60 failed audits?**
Because they happened. A failed audit shows what was wrong at that time and what was fixed. Hiding them would make the passing ones mean less. See [Benchmarks and audits](Benchmarks-and-audits).

**Is there an AI inside the app?**
Not by default. The lessons, quizzes and maths work with no AI. There is an optional, experimental AI tutor that runs on the device if you switch it on; it is off by default and is not covered by the automated tests.

**Were children tested?**
No. The research is computer-only. Learners are simulated by a program.

**Can I add my language or fix a translation?**
Yes. See [CONTRIBUTING.md](https://github.com/keyur140/Vidya-Open/blob/main/CONTRIBUTING.md) and open an issue: https://github.com/keyur140/Vidya-Open/issues

**Can I use it in my school or organisation?**
Yes, free of charge, under the licences on the [Licence and citation](Licence-and-citation) page. Please note that the translations are AI-checked only, and that machine-translated text falls under a non-commercial licence.

**How do I know the files were not changed?**
Run `python verify.py`. See [Reproduce and verify](Reproduce-and-verify).

**Is the research plan registered?**
Yes, on OSF, since 17 December 2026: https://doi.org/10.17605/OSF.IO/2GE6C. See [Preregistration and OSF](Preregistration-and-OSF).
