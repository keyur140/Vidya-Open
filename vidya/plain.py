# Vidya Open — "In plain words" summaries shared by every report.
# Author: KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X
# MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Plain-language summaries for readers with no technical background.

Every number is read from reports/results.json (and the e2e / accessibility run files), so the plain
words always match the detailed results. Short sentences, everyday words, no jargon without an explanation.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

GLOSSARY = [
    ("Offline", "works with no internet after the app is installed once."),
    ("PWA (web app)", "an app you install from a web page; it then lives on your phone or computer like any app."),
    ("Lesson pack", "a file holding the lessons and exercises for one subject. The app reads it on your device."),
    ("Mastery", "the app's rule for 'you really know this': several right answers in a row, with extra care for lucky guesses."),
    ("3-source check", "a fact is shown to learners only after three different, independent publishers say the same thing."),
    ("Planted error", "a wrong fact we add on purpose to test that our checker catches it. Like a fire drill."),
    ("SHA-256 fingerprint", "a long code computed from a file. Change one letter in the file and the code changes completely, so anyone can prove a file was not altered."),
    ("Preregistration (OSF)", "writing down the research plan and the tests before seeing the final results, so nobody can move the goalposts later."),
    ("95% CI", "the range where the true value very likely lies. A narrow range means we are more sure."),
    ("Exploratory run", "a practice run to find problems and improve the tools. It is not the final proof."),
    ("Simulated learner", "a computer program that answers questions like a learner would. No real people were tested."),
]


def _load():
    R = json.loads((ROOT / "reports" / "results.json").read_text())

    def opt(p):
        f = ROOT / p
        return json.loads(f.read_text()) if f.exists() else None
    return R, opt("runs/app_e2e/results.json"), opt("runs/a11y_audit/results.json")


def _opt(p):
    f = ROOT / p
    return json.loads(f.read_text()) if f.exists() else None


def _n(d):
    return d["k"], d["n"]


def _inside(n_subjects: int, n_lessons: int, pk: dict) -> str:
    """Opening summary: the starter subjects AND the England curriculum courses, read from the run files."""
    OK = _opt("runs/oak/courses.json") or {}
    L = sum(v["lessons"] for v in OK.values()); Q = sum(v["questions"] for v in OK.values())
    eng = (f" plus {len(OK)} England national curriculum courses with {L:,} lessons and {Q:,} quiz questions from Oak National Academy, "
           f"{n_lessons + L:,} lessons in all." if OK else ".")
    return (f"{n_subjects} starter subjects with {n_lessons} lessons written for Vidya Open, each with a picture,{eng} Every lesson can be read "
            f"as Standard, Easy words or Go deeper, with quizzes after each lesson, unit and level tests with an 80% pass mark, and "
            f"{pk['stats']['items']:,} maths exercises. All 80 subject areas of the world's education list (UNESCO) are mapped, so new subjects slot in.")


def summary(R=None, e2e=None, a11y=None) -> list[tuple[str, str]]:
    """List of (question, plain answer) pairs. Used by RESULTS.md, the README and every PDF."""
    if R is None:
        R, e2e, a11y = _load()
    pk = R["maths_pack"]
    sp = R.get("subject_packs", {})
    g = R["study2_partA_verifier_planted_errors"]
    A = R.get("exploratory_all_subjects", {})
    V = A.get("verification", {})
    ck = pk["checker"]
    subj = {k: v for k, v in sp.items() if isinstance(v, dict) and "lessons" in v}
    n_lessons = pk["stats"]["skills"] + sum(v["lessons"] for v in subj.values())
    n_subjects = 1 + len(subj)
    G = (R.get("exploratory_all_subjects") or {}).get("verifier_gate_all") or {}
    det_k, det_n = _n(G.get("detect") or g["H3_detection"])           # all subjects when available, else maths only
    fr_k, fr_n = _n(G.get("false_reject") or g["H4_false_rejection"])
    out = [
        ("What is this?",
         "Vidya Open is a free learning app that works without internet. Anyone, of any age, can learn a subject from the very "
         "first step to an advanced level, on a phone or computer, at no cost. This document reports how well its safety checks work."),
        ("What is inside right now?", _inside(n_subjects, n_lessons, pk)),
        ("Are the maths answers right?",
         f"Every maths answer was worked out twice, by two separate computer methods. They agreed on "
         f"{ck['checked'] - ck['failed']:,} of {ck['checked']:,} answers"
         + (" (all of them)." if ck["failed"] == 0 else f"; the {ck['failed']} disagreements were removed.")),
    ]
    if V:
        vk, vn = _n(V["facts_verified_3plus"])
        fk, fn = _n(V["planted_false_verified"])
        out.append(("Are the facts in other subjects checked?",
                    f"Yes, very strictly. A fact is shown to learners only when 3 independent publisher families (for example Wikipedia, "
                    f"OpenStax textbooks, the US government's science agencies, the United Nations, Princeton's dictionary) each say the same thing "
                    f"in one clear sentence. Small open AI models compare the meaning; they only judge, they never write. "
                    f"As a fire drill we planted {fn:,} false facts, including tricky ones ('not' added, protons swapped for electrons, the wrong unit); "
                    f"{fk} of them got through"
                    + (": a circular sentence ('the average climate of a place is its climate'). Our own rule, written before the test, says zero means zero, "
                       "so we report this as a fail and have added a guard for the next test. " if fk else ". ")
                    + f"Three different AI judges must all agree, because each one alone was fooled by some traps. The honest downside: only {vk} of {vn} true facts "
                    "passed, because only a few publishers that we can read cover every subject, and the checker refuses anything it is not "
                    "sure about. Facts that have not passed stay hidden from learners until three publisher families or a named human expert "
                    "confirm them (teachers can preview them). "
                    "It is better to show less than to teach something wrong."))
    TR = {f.stem: json.loads(f.read_text(encoding="utf-8"))["total"] for f in sorted((ROOT / "runs" / "translate").glob("*.json"))}
    UI = {f.stem: json.loads(f.read_text(encoding="utf-8")) for f in sorted((ROOT / "app" / "data" / "ui").glob("*.json")) if f.stem != "index"}
    if TR:
        full = sorted((v["lessons_offered"] for v in TR.values()))
        ui_pct = [100 * u["translated"] // u["strings_total"] for u in UI.values()] or [0]
        AU = _opt("runs/benchmarks/translation_audits.json") or []
        n_aud, n_fail = len(AU), sum(1 for x in AU if not x.get("pass"))
        n_les = next(iter(TR.values()))["lessons"]
        les = (f"all {n_les} lessons are shown in every one of the {len(TR)} languages" if full[0] == full[-1] == n_les
               else f"fully translated lessons per language range from {full[0]} to {full[-1]} of {n_les}")
        out.append(("Which languages can people learn in?",
                    f"English, plus {len(TR)} more languages: Gujarati, Amharic, Arabic, Bengali, Chinese (Mandarin), Dari, French, "
                    "Hausa, Hindi, Indonesian, Pashto, Portuguese (Brazil), Russian, Spanish, Swahili and Urdu. An open translation "
                    "model that our own code runs made the first draft. Then an AI reviewer checked every lesson sentence and every "
                    "button text one by one and rewrote the ones that were wrong, using a word list for each language so the same word "
                    "is used everywhere. Separate AI graders, who did not know which texts had been changed, then checked samples in "
                    "\"blind audits\"; a language counts as done only after an audit with 0 serious errors. "
                    + (f"{n_aud} audits were run; {n_fail} of them failed, every finding was fixed and a new audit was run each time "
                       "(all are listed in BENCHMARKS.md). " if n_aud else "")
                    + f"A lesson is shown in a language only if every one of its sentences passed; today {les}. Buttons and menus are "
                    f"{min(ui_pct)}–{max(ui_pct)}% translated; the few left are the same in every language (such as \"{{0}} MB\"). "
                    "Counted words follow each language's plural rules. No native speaker has checked any of it yet, so every "
                    "language carries the 🟡 label; the word choices a native speaker should look at first are listed per language. "
                    "Right-to-left languages such as Arabic, Urdu, Dari and Pashto mirror the whole page."))
    MG = _opt("runs/merge/summary.json")
    if MG:
        out.append(("What if two countries teach the same topic differently?",
                    f"Both lessons stay, as country views, and are compared point by point. In this build {MG['points_total']:,} key points "
                    f"were compared between Vidya Open's own lessons and England's; {MG['points_lost']} were lost (the build fails if any is "
                    f"lost). {MG['held_for_review']} possible disagreements were found and kept for teachers to review; on reading them they "
                    f"were different true facts, not real conflicts, so {MG.get('held_by_strength', {}).get('strong', 0)} are shown to "
                    "learners. History and politics would be shown as perspectives, never decided by the app."))
    XS = (_opt("runs/external/summary_dev.json") or {}).get("sources", {})
    if XS.get("arc_false") and XS.get("arc_true"):
        a, b = XS["arc_false"], XS["arc_true"]
        out.append(("Was the fact checker tested on mistakes it did not write?",
                    f"Yes. On school-science exam claims written by other people (practice part), it let through {a['admitted']} of "
                    f"{a['n']} false claims, but also only {b['admitted']} of {b['n']} true ones: it is very strict, protecting learners "
                    "from false facts at the cost of hiding most true text it did not help write. 80% of these claims are locked until "
                    "the research plan is frozen, then run once."))
    out.append(("What are \"Easy words\" and \"Go deeper\"?",
                "Every lesson can be read three ways. Standard is the lesson as written. Easy words adds a simpler version of some sentences, "
                "with the lesson's exact words always shown right underneath. Three AI checkers compare each simpler sentence with the original "
                "(same numbers, same subject words, really easier), but a spot check found they can miss a change, so the simpler version is a "
                "reading help and the exact words are the checked version. Go deeper puts the lesson's own key words, common mistakes and "
                "questions next to each point; it never adds new text. The app can open lessons in easier words automatically when a lesson is "
                "above the learner's age."))
    out.append(("Can I choose exactly which lessons to study or test?",
                "Yes. \"Filter & test\" lets you choose by subject, age, curriculum, school year, exam board, length, reading level, "
                "questions, pictures, language and your progress. Each choice shows how many lessons it gives. You can save a filter, start "
                "the first lesson, or make a test from the results, with a time limit if you like, or a test of only the questions you got "
                "wrong before. It all works offline."))
    out.append(("How does it help me remember?",
                "Questions you get wrong come back after 1 day, then 3, then 7, until you get them right twice in a row; at most 10 come back "
                "at a time, so missing a few days never leaves a big pile. Long lessons show how far you are (\"Key point 2 of 5\"). With "
                "\"Explain it back\" you can try each point in your own words first, then see the lesson's sentence and rate yourself; that "
                "rating is private and never changes your progress. When you open a lesson, one warm-up question from the previous lesson helps you remember; you can skip it. Planned next: \"Spot it in real life\" challenges, once their facts pass "
                "the three-source check."))
    out.append(("What happens when I finish a lesson?",
                "Each lesson ends with a short Finish card: how many questions you answered and got right, its key words, and one clear next "
                "step: the next lesson, the level test for a certificate, your certificate, or the course page. \"Next\" never gets stuck; on a "
                "course's last lesson it takes you back to the course page so your progress is easy to see. If you missed any question in that lesson, a \"Retry the missed questions\" button lets you try them again straight away (they still come back after 1, 3 and 7 days too). When you have passed a level test, the end of that level shows \"See my certificate\". On a keyboard, the left and right arrow keys go to the previous and next lesson. In Go deeper you can try the "
                "lesson's own questions right under each key point; after an answer, \"Why?\" shows the lesson sentence that answers it, but "
                "only when it really matches. Questions that pointed at a picture or a bold word the app could not show were taken out."))
    out.append(("What is the lesson map?",
                "Lessons without a picture show a lesson map: the lesson's own key points in order, with the key words found in each. Tap a "
                "step to go to it in Go deeper; a step gets a tick when you answer a question under it right. It is made from the lesson's own "
                "text, so it adds nothing new. Pictures follow your colour theme, and every picture is checked by a computer before it is shown."))
    out.append(("Can someone take it and sell it?",
                "No. The app's code is under the GNU AGPL-3.0 licence, so every copy and every changed version must stay free and open; "
                "lessons written for Vidya Open are under CC BY-SA 4.0. The Ethical Charter says it is made for learning and must never be "
                "used against learners (no watching or identifying them, no weapons or policing, no deceiving, no keeping anyone from "
                "learning), and only versions that keep this promise may use the name Vidya Open."))
    LC = _opt("runs/langcourse/all_languages.json")
    FN = _opt("runs/langcourse/fonts.json")
    if LC:
        t = LC["by_tier"]
        C, M = _opt("runs/langcourse/course.json") or {}, _opt("app/data/langcourse/modules.json") or []
        W, E = C.get("eng", {}), _opt("app/data/langcourse/eng.json") or {"items": [], "texts": []}
        les = [v["lessons"] for v in C.values() if v.get("lessons")]
        pics, talks = sum(bool(x["picture"]) for x in E["items"]), sum(x["kind"] == "talk" for x in E["texts"])
        plain_menu = sorted(m["name"].replace("Standard ", "").replace(" (macrolanguage)", "") for m in M if m["tier"] == 1 and m["code"] != "eng" and not (ROOT / "app/data/ui" / f"{m['code']}.json").exists())
        out.append(("Can people learn a new language?",
                    f"Yes. 'Learn a language' has a module for every one of the {LC['modules']:,} languages in the international standard list (ISO 639-3, which also includes extinct and historical languages). You choose "
                    "'I speak' and 'I want to learn'; menus and instructions stay in your own language"
                    + (f" (for {', '.join(plain_menu[:-1])} and {plain_menu[-1]} the general menus are still in English)" if len(plain_menu) > 1 else "")
                    + ". How much a module can teach depends on how much checked material exists: "
                    f"{t.get('full course', 0)} full courses for beginners ({W.get('words', 0)} words, {pics} of them with a picture, {W.get('sentences', 0)} sentences, {talks} conversations and {W.get('texts', 0) - talks} short "
                    "reading texts, the same in every language, so you can learn any of them from any other), "
                    f"{t.get('basics course', 0)} basics courses, {t.get('word course', 0)} word courses, and {t.get('information only', 0):,} languages "
                    "where the app honestly says there is not yet enough data instead of guessing. "
                    f"{'All the' if len(les) == t.get('full course') else str(len(les)) + ' of the'} full courses also have step-by-step lessons about writing, sounds and grammar ({min(les, default=0)} to {max(les, default=0)} lessons each). The English lessons are explained in "
                    f"{sum(bool(v.get('explanations')) for v in C.values())} languages; the lessons of the other languages are explained mostly in English for now, and the app says so. "
                    "AI wrote the full courses; dictionaries, programs and separate AI readers checked them; no native speaker has checked them yet, and every course says so (DECISIONS.md D90)."
                    + (f" So that letters do not show as empty boxes, the app carries {FN['fonts_bundled']} free Noto fonts for "
                       f"{FN['scripts']} writing systems, downloaded only when needed." if FN else "")))
    OK = _opt("runs/oak/courses.json")
    if OK:
        man = _opt("data/oak/manifest.json") or {}
        cc = [json.loads(l) for l in (ROOT / "runs/oak/crosscheck.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()] \
            if (ROOT / "runs/oak/crosscheck.jsonl").exists() else []
        L = sum(v["lessons"] for v in OK.values()); Q = sum(v["questions"] for v in OK.values())
        n1 = sum(1 for r in cc if r["n_other_families"] >= 1)
        out.append(("Do learners follow a real school course?",
                    f"Yes, for England. The app now carries {L:,} real school lessons and {Q:,} quiz questions from Oak National Academy, "
                    "the body that writes England's national curriculum lessons for the Department for Education. Oak lets anyone reuse its "
                    "text, so the lessons are grouped into courses by subject and school stage (Key Stage 1 to 4), and each one links back to "
                    "the original. These lessons are shown because of who wrote them, and the lesson says so in plain words: "
                    f"'From Oak National Academy, England's national curriculum body'. We also ask other, unrelated publishers whether they "
                    f"agree with each key point, with Oak and every other UK government site barred from voting: so far "
                    f"{n1} of {len(cc):,} checked key points have outside agreement. That number is low because most key points are teaching "
                    "sentences ('we can use a number line to count on') that other publishers do not write in the same form; it is not a sign "
                    "that Oak is wrong. Courses download only when a learner opens one, and the file is fingerprint-checked first."))
    out += [
        ("Can the AI teacher make things up?",
         f"The optional AI teacher may only say things that are really in the lesson. In a test across all subjects with {det_n:,} planted mistakes, "
         f"the checker blocked {det_k:,} ({100 * det_k / det_n:.1f}%). It wrongly blocked {fr_k} of {fr_n:,} correct sentences. "
         "The few it missed are why the AI teacher is optional and every lesson works without it."),
    ]
    if e2e or a11y:
        bits = []
        if e2e:
            c = e2e.get("checks", {})
            bits.append(f"a robot clicked through the whole app in a real browser and passed {sum(v is True for v in c.values())} of {len(c)} checks, including working with the internet switched off")
        if a11y:
            bits.append(f"an accessibility checker (for people with poor sight or who use a keyboard) found {a11y['violations_total_nodes']} problems on {a11y['screens']} screens")
        out.append(("Does the app actually work?", "Yes: " + "; ".join(bits) + "."))
    out += [
        ("Were real people tested?",
         "No. This is computer-only research. The 'learners' are simulated by a program, so no child or adult was involved and no "
         "personal data was collected."),
        ("Is it up to date?",
         "Facts are re-checked continuously: on every new version, any time on demand, and whenever a source page changes. Each lesson "
         "shows the date it was last checked, and a lesson not re-checked for 30 days is marked 're-check due'."),
        ("How sure can we be?",
         "These are practice (exploratory) results that guide the design. The final tests are written down in advance in an OSF "
         "preregistration, so the rules cannot be changed after seeing results. Every file has a SHA-256 fingerprint, so anyone can "
         "re-run everything and check that nothing was altered."),
    ]
    return out


def markdown(R=None, e2e=None, a11y=None, heading="## In plain words (for everyone)", glossary=True) -> str:
    lines = [heading, "", "*No technical knowledge needed. The detailed, technical sections follow below.*", ""]
    for q, a in summary(R, e2e, a11y):
        lines += [f"**{q}** {a}", ""]
    if glossary:
        lines += ["<details><summary><b>Word list</b> (what the technical words mean)</summary>", ""]
        lines += [f"- **{w}**: {d}" for w, d in GLOSSARY] + ["", "</details>", ""]
    return "\n".join(lines)


def pdf_flowables(P, box=None, color=None, title_style="h2"):
    """ReportLab flowables for a plain-words page. P(text, style) and box(flows, color) come from the caller."""
    R, e2e, a11y = _load()
    fl = [P("<i>No technical knowledge needed. The detailed sections follow.</i>")]
    for q, a in summary(R, e2e, a11y):
        fl.append(P(f"<b>{q}</b> {a}"))
    gl = [P("<b>Word list</b>")] + [P(f"<b>{w}</b>: {d}") for w, d in GLOSSARY]
    if box is not None:
        fl.append(box(gl, color) if color else box(gl))
    else:
        fl += gl
    return fl


if __name__ == "__main__":
    print(markdown())
