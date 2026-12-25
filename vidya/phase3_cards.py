# Vidya Open: data cards for Phase 3 (Oak courses, government sources), written from the run manifests so the figures are never typed by hand
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HEAD = ("**Author:** KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X). MSc Artificial Intelligence student, "
        "Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.\n"
        "*Conducted independently; not an official Brunel University London project.*\n")


def _lines(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").split("\n") if l.strip()] if p.exists() else []


def _hidden_note() -> str:
    f = ROOT / "runs" / "levels" / "hidden_questions.json"
    if not f.exists():
        return "not run yet"
    rm = json.loads(f.read_text(encoding="utf-8"))["removed"]; nb = sum("bold" in r["reason"] for r in rm)
    return (f"{len(rm)} quiz questions that point at something the app cannot show ({nb} a bold word lost in extraction, {len(rm) - nb} a picture "
            "\"below\" that is not included); listed in `runs/levels/hidden_questions.json`. Questions whose bold word is marked are kept and drawn in bold")


def oak_card() -> str:
    man = json.loads((ROOT / "data" / "oak" / "manifest.json").read_text())
    courses = json.loads((ROOT / "runs" / "oak" / "courses.json").read_text())
    cc = _lines(ROOT / "runs" / "oak" / "crosscheck.jsonl")
    L, Q, D = (sum(v[k] for v in courses.values()) for k in ("lessons", "questions", "dropped_below_standard"))
    conf = sum(1 for r in cc if r["n_other_families"] > 0)
    rows = "\n".join(f"| `{k}` | {v['lessons']} | {v['questions']} | {v['dropped_below_standard']} |" for k, v in sorted(courses.items()))
    kf = ROOT / "runs" / "oak" / "key_point_kinds.json"
    kinds = ", ".join(f"{k} {v:,}" for k, v in json.loads(kf.read_text(encoding="utf-8"))["counts"].items()) if kf.exists() else "not sorted yet"
    return f"""# Data card: England-curriculum courses from Oak National Academy, `packs/oak-<course>-ks<N>.json`

{HEAD}
## In plain words

These are real school lessons for England's national curriculum, written by teachers at Oak National Academy (the UK
Department for Education's curriculum body). Oak lets anyone reuse its text under the Open Government Licence. Vidya Open
keeps Oak's key points, key words, common mistakes and quiz questions, and adds only the structure and the links back to Oak.
Each lesson carries the label "From Oak National Academy, England's national curriculum body" and says how many of its
key points other, unrelated publishers also confirm.

| | |
|---|---|
| What it is | {L:,} lessons and {Q:,} quiz questions in {len(courses)} course packs (every Oak lesson page has been read: {man['pages']:,}; {man.get('no_data', 0)} pages carried no lesson data) |
| Source | Oak National Academy, www.thenational.academy (lesson pages found through the site's own sitemap; robots.txt respected) |
| Licence | Open Government Licence v3.0 for Oak's text. Notice: "{man['attribution']}" |
| What is left out | Pictures, videos, slide decks and worksheets (not all are openly licensed); quiz questions that need a picture or have more than one right answer; {D} lessons below the Vidya lesson standard (fewer than 3 usable questions, or no key points) |
| Trust rule | Decision D36: shown on Oak's authority (`official-source`); `official-confirmed` only if every key point has at least one other family |
| Cross-check so far | {len(cc):,} key points checked against other publisher families (Oak and all other UK government sites switched off); {conf} confirmed by at least one other family |
| How it is loaded | Downloaded only when a learner opens the course; SHA-256 checked on open |
| Fingerprint of the extracted lessons | `{man['sha256']}` |
| Key points by kind (exploratory) | {kinds} |
| Removed in the app (D59) | {_hidden_note()} |
| Known limits | England's curriculum only; English only (not yet translated); no teacher outside Oak has reviewed Vidya's adaptation; sensitive lessons carry Oak's own content guidance |

| Pack | Lessons | Questions | Dropped (below standard) |
|---|---|---|---|
{rows}
"""


def gov_card() -> str:
    m = json.loads((ROOT / "data" / "_cache" / "corpora" / "govsources_manifest.json").read_text())
    ex = m.get("_excluded", {})
    rows = "\n".join(f"| {v['publisher']} | {v['family']} | {v['licence']} | {v.get('documents', 0)} | {v.get('checked', '')} |"
                     for k, v in sorted(m.items()) if not k.startswith("_"))
    exr = "\n".join(f"| {k} | {v} |" for k, v in sorted(ex.items()))
    return f"""# Data card: open government sources used by the fact checker (decision D33)

{HEAD}
## In plain words

To check a fact, Vidya Open asks many unrelated publishers. This card lists the government sources added in Phase 3.
All sites of one country count as ONE voice ("family"), so a country cannot confirm itself three times. We only read
sites that have an open licence and that allow our reader in their robots.txt file. Sites that block AI crawlers are
left out, even when their content is free to read.

| Publisher | Family | Licence | Pages kept | Licence checked |
|---|---|---|---|---|
{rows}

Pages are found through each site's own sitemap, read slowly (a pause between pages), with the honest name
"VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)". The page snapshots themselves
are not shipped in the zip (size); each has a SHA-256 in the manifest so anyone can rebuild and compare.

## Left out, and why

| Site | Reason |
|---|---|
{exr}
"""


def numbers_card() -> str:
    L = json.loads((ROOT / "app" / "data" / "locales.json").read_text(encoding="utf-8"))
    N = json.loads((ROOT / "runs" / "numbers" / "results.json").read_text(encoding="utf-8")) if (ROOT / "runs" / "numbers" / "results.json").exists() else {}
    own = sorted(c for c, e in L["languages"].items() if e.get("nu"))
    return f"""# Data card: how each language writes numbers, `app/data/locales.json` (decision D31)

{HEAD}
## In plain words

In Gujarati, 123 is written ૧૨૩; in Hindi १२३; in Arabic ١٢٣. Some languages also group digits differently (in India,
1,234,567 is written 12,34,567). This file tells the app how to write and read numbers in each language, so a learner sees
numbers the way their school writes them, and can type an answer either way.

| | |
|---|---|
| Source | {L['source']} |
| Built by | `vidya/locale_base.py` (from the published CLDR packages; nothing typed by hand) |
| Languages with number data | {len(L['languages'])} |
| Digit sets included | {len(L['digits'])} |
| Languages offered their own digits by default | {len(own)} (`{', '.join(own)}`) |
| Checks run | {N.get('checks', 0):,} ({N.get('maths_numbers_checked', 0):,} real maths answers formatted and read back in every language) |
| Failures | {N.get('failures', '?')} |
| Differences from the browser's own number formatter | {N.get('differences_from_browser_formatter', '?')} (recorded in `runs/numbers/results.json`) |
| Learner control | Settings: "Numbers" lets anyone switch between their own digits and 123 |
| Known limits | A digit set is offered only when its name matches the language's own script, so a Latin-script language is never offered another script's digits. Words for numbers ("twenty-three") are not translated here; only digits and grouping |

## Where it is used

The interface translator formats every number inside text and inside pictures (SVG), skipping code, input boxes and the
calculator. Typed answers are read in any script's digits (fix F5), so a learner may answer ૧૯ or 19.
"""


def search_card() -> str:
    S = json.loads((ROOT / "app" / "data" / "search_words.json").read_text(encoding="utf-8"))
    E = json.loads((ROOT / "runs" / "search" / "dev_eval.json").read_text(encoding="utf-8")) if (ROOT / "runs" / "search" / "dev_eval.json").exists() else {}
    a = (E.get("right_lesson_in_top_3") or {}).get("all", {})
    ec = E.get("england_course_group") or {}

    def _res(name):                       # a result file of the registered check on new searches (D72 addenda 1 and 2), if it exists
        f = ROOT / "runs" / "search" / name
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else None
    new, dev0, new_now = _res("confirmatory_eval.json"), _res("dev_eval_frozen_build.json"), _res("confirmatory_eval_this_build.json")
    ci = lambda v: f"{round(100 * v['finder_ci95'][0])}% to {round(100 * v['finder_ci95'][1])}%"   # noqa: E731
    rows = ""
    if dev0:
        d = dev0["right_lesson_in_top_3"]["all"]
        rows += (f"| The same development set on the registered build ({dev0['lessons']} lessons) | finder {d['finder']}/{d['n']}; without this word list "
                 f"{d['no_word_list']}/{d['n']}; old exact-word search {d['old']}/{d['n']} |\n")
    if new:
        r = new["right_lesson_in_top_3"]; n = r["all"]
        rows += ("| Registered check on new searches (plan section 6d-3; decisions D72 addenda 1 and 2) | 80 searches written after the freeze by a separate AI "
                 "writer that had not seen the finder, for lessons drawn by seed (`data/search/confirmatory_queries.json`); the finder was not changed |\n")
        rows += (f"| New searches, right lesson in the top 3, registered build ({new['lessons']} lessons) | finder {n['finder']}/{n['n']} (exact 95% interval {ci(n)}); "
                 f"without this word list {n['no_word_list']}/{n['n']}; old exact-word search {n['old']}/{n['n']}. Spelling slips {r['typo']['finder']}/{r['typo']['n']}, "
                 f"everyday words {r['everyday']['finder']}/{r['everyday']['n']}, questions {r['question']['finder']}/{r['question']['n']}, "
                 f"partial words {r['prefix']['finder']}/{r['prefix']['n']} |\n")
    if new_now:
        n = new_now["right_lesson_in_top_3"]["all"]
        rows += (f"| New searches on this build ({new_now['lessons']:,} lessons; not the registered measure) | finder {n['finder']}/{n['n']} (exact 95% interval {ci(n)}) |\n")
    limits = ("The development set was used while building the finder, so it flatters it. A fresh set of 80 searches is written after the "
              "preregistration freeze and scored without changing the finder. English only so far")
    if new and dev0:
        limits = (f"The development set was used while building the finder, and its figure did not hold on new searches: "
                  f"{dev0['right_lesson_in_top_3']['all']['finder']}/80 became {new['right_lesson_in_top_3']['all']['finder']}/80 on the registered build. "
                  "The new searches were written by an AI, not collected from learners. English only so far")
    return f"""# Data card: the lesson finder's everyday-word list, `app/data/search_words.json` (decisions D27, D38)

{HEAD}
## In plain words

A learner should not have to know the lesson's title. Typing "sums", "taking away" or "what plants eat" should find the
right lesson, and a spelling slip should not matter. This small list links everyday words to words that really appear in
lessons. It is checked by code: a phrase is kept only if its target word is in a lesson title or word list.

| | |
|---|---|
| Phrases | {len(S['words'])} |
| Language | {S.get('language', 'eng')} |
| How it was made | Drafted with AI help, then code-checked against the lesson packs (`vidya/search_words.py`); any phrase whose target is not in a lesson is dropped |
| Development test set | {a.get('n', '?')} searches written before the finder was built (`data/search/dev_queries.json`) |
| Development set, right lesson in the top 3, this build ({E.get('lessons', '?')} lessons) | finder {a.get('finder', '?')}/{a.get('n', '?')}; without this word list {a.get('no_word_list', '?')}/{a.get('n', '?')}; old exact-word search {a.get('old', '?')}/{a.get('n', '?')} |
{rows}| England-curriculum course lessons searchable before download | {ec.get('course_lessons_searchable', 0):,}, shown in a second group (D38) |
| Finding a named course lesson | of {ec.get('sampled_course_lessons', 0)} sampled: first hit for {ec.get('found_from_own_words_with_one_typo_first', 0)}, in the top 8 for {ec.get('found_from_own_words_with_one_typo_in_8', 0)} when typing the lesson's own words with one letter-swap |
| Known limits | {limits} |
"""


def write() -> None:
    (ROOT / "data_cards" / "locales_numbers.md").write_text(numbers_card(), encoding="utf-8")
    (ROOT / "data_cards" / "search_words.md").write_text(search_card(), encoding="utf-8")
    (ROOT / "data_cards" / "oak_courses.md").write_text(oak_card(), encoding="utf-8")
    (ROOT / "data_cards" / "government_sources.md").write_text(gov_card(), encoding="utf-8")


if __name__ == "__main__":
    write(); print("cards written")
