# Vidya Open: automatic checks of the lessons of one language course
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The lessons of a course (data/langcourse/lessons/<iso>.txt) are written by AI. This program checks what a program can check (decision D90):

  form       the file can be read; lesson ids, titles and goals are those of the shared plan (phrases.txt); every lesson has examples and at least
             four questions with three different answers; the English text has only the letters a to z, so a word of the taught language
             with other letters is found there
  reading    every piece of a language with another script is followed by its [reading help] in Latin letters
  spelling   every word of the taught language is in the word lists or in the checked shared texts of the language
  phrases    a new explanation that says nearly the same as a shared one is a flag: use the shared one, then one translation serves all courses
  meaning    the open model NLLB-200 translates every new example back to English; it must say the same as the meaning that is given

The English course is the master of the plan. For it only the form is checked: its texts are not compared with the plan, there is no word list
of English in this program, and nothing is translated back.

With --no-model earlier meaning results stay for examples that have not changed. An error of form ends the program with exit code 1.
Errors must be corrected. Flags must be read: correct the text, or keep it with a reason in a line "@keep text | reason" at the top of the file;
"@known word word" lists correct words that the word lists do not have; "@own lesson-id" names a lesson that only this language has.

    python3 -m vidya.langcourse.lesson_check hin [--no-model]"""
from __future__ import annotations

import json
import re
import sys
import unicodedata

from ..provenance import write_json
from . import core
from .check import RUN, SCRIPT, WORDLISTS, compare, norm, script_of, stored

PHRASES = core.LESSONS / "phrases.txt"
READING = re.compile(r"\s*\[([^\]]*)\]")


def plan() -> dict:
    out = {}
    for _, l in core._lines(PHRASES):
        if l.startswith("=="):
            c = core._cells(l[2:])
            out[c[0]] = dict(zip(("id", "stage", "level", "icon", "title", "goal"), c))
    return out


def phrases(iso: str = "") -> list[str]:
    own = [l for _, l in core._lines(PHRASES) if not l.startswith(("==", "@"))]
    done = [p.stem for p in sorted(core.LESSONS.glob("*.txt")) if p.stem not in ("phrases", iso)]                  # the courses that exist already
    return list(dict.fromkeys(own + [v for p in plan().values() for v in (p["title"], p["goal"])] + [x["t"] for c in done for x in core.lesson_texts(c) if x["kind"] != "example"]))


def pieces(iso: str):
    """Every text of the taught language with the place where it stands: (lesson, kind, text)."""
    for s in core.lessons(iso)["lessons"]:
        for x in core.walk(s):
            for f in x.get("f") or []:
                yield s["id"], "fragment", f
        for b in s["body"]:
            if b["k"] == "table":
                for r in b["rows"]:
                    for c in r:
                        if c and c[0] not in "~=":
                            yield s["id"], "cell", c
        for e in s["examples"]:
            if e.get("text"):
                yield s["id"], "example", e["text"]
        for m in s["mistakes"]:
            yield s["id"], "wrong", m["wrong"]
            yield s["id"], "right", m["right"]
        for q in s["practice"]:
            if "q" in q:
                yield s["id"], "question", q["q"]
            for o in q["options"]:
                yield s["id"], "answer" if o == q["answer"] else "option", o


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    model, failed = "--no-model" not in argv, 0
    for iso in [a for a in argv if not a.startswith("--")]:
        eng = iso == "eng"
        d, P, sc, err, flags = core.lessons(iso), {} if eng else plan(), "Latn" if eng else script_of(iso), [], {}
        meta = [l for _, l in core._lines(core.LESSONS / f"{iso}.txt") if l.startswith("@")]
        keep = {c[0]: c[1] for c in (core._cells(l[6:]) for l in meta if l.startswith("@keep "))}
        own = {w for l in meta if l.startswith("@own ") for w in l[5:].split()}
        flag = lambda text, why: flags.setdefault(text, []).append(why)
        for s in d["lessons"]:
            p, i = P.get(s["id"]), s["id"]
            if not p and i not in own and not eng:
                err.append((i, "not a lesson of the shared plan (add @own, if only this language has it)"))
            if p and (s["title"]["t"], s["goal"]["t"], s["stage"], s["level"], s["icon"]) != (p["title"], p["goal"], p["stage"], p["level"], p["icon"]):
                err.append((i, f"title, goal, stage, level and icon must be those of the plan: {p['title']} | {p['goal']} | {p['stage']} | {p['level']} | {p['icon']}"))
            if len(s["practice"]) < 4:
                err.append((i, "fewer than four questions"))
            if not s["examples"] and s["stage"] != "letters" and i != "goon" and not (eng and i in ("signs", "britus", "keepgoing")):   # lessons that are a list
                err.append((i, "no examples"))
            for q in s["practice"]:
                if len(q["options"]) < 3:
                    err.append((i, f"fewer than three answers: {q.get('q') or q.get('t')}"))
        if [s["id"] for s in d["stages"]] != [s["id"] for s in core.lessons("eng")["stages"] if s["id"] in {x["stage"] for x in d["lessons"]}]:
            err.append(("stages", "the stages must be those of the English course, in the same order"))
        shared, texts = [] if eng else phrases(iso), core.lesson_texts(iso)
        for x in texts:
            bad = [c for c in re.sub(r"\{\d\}", "", x["t"]) if c.isalpha() and not c.isascii()]
            if bad:
                err.append((x["where"][0], f"letters {''.join(bad[:8])} in the English text; words of the taught language belong into {{0}}: {x['t']}"))
        # reading help and script
        for where, kind, t in pieces(iso):
            bare = READING.sub("", t)
            for c in READING.findall(t):
                if any(ch.isalpha() and "LATIN" not in unicodedata.name(ch, "") and "MODIFIER" not in unicodedata.name(ch, "") for ch in c):
                    err.append((where, f"reading help is not in Latin letters: {t}"))
            own_letters = [c for c in bare if c.isalpha() and SCRIPT[sc] in unicodedata.name(c, "")]
            other = [c for c in bare if c.isalpha() and SCRIPT[sc] not in unicodedata.name(c, "") and c not in "ʼʻʹʺˈː"]
            if sc != "Latn":
                if own_letters and "[" not in t and kind != "wrong" and not (kind == "cell" and len(own_letters) <= 2):
                    err.append((where, f"no [reading help]: {t}"))
                if other and own_letters:
                    err.append((where, f"letters of another script: {t}"))
        # spelling
        known, core_t = set(), {} if eng else core.translation(iso)
        if iso != "cmn" and (WORDLISTS / f"words_{iso}.json").exists():
            known = {norm(w, iso) for w in json.loads((WORDLISTS / f"words_{iso}.json").read_text(encoding="utf-8"))}
            known |= {p for w in list(known) for p in w.split()} | {norm(w, iso) for w in core_t["known"]} | {norm(w, iso) for l in meta if l.startswith("@known ") for w in l[7:].split()}
            for x in core_t["texts"].values():
                for v in [x["t"], x.get("pl", ""), x.get("full", ""), *(x.get("also") or []), *(a.get("t", "") for a in (x.get("alt") or {}).values())]:
                    known |= set(norm(v, iso).split())
            for where, kind, t in pieces(iso):
                bare = READING.sub("", t)
                if kind in ("wrong", "option") or re.match(r"^[/\-–]|.*[\-–]$", bare):       # wrong forms and endings are not words
                    continue
                miss = [w for w in norm(re.sub(r"/[^/]*/|_+|[\"“”«»:;()…—„+=→]", " ", bare), iso).split() if len(w) > 2 and w not in known and not w.isnumeric()]
                if miss:
                    flag(t, f"{where}: not in the word lists: " + ", ".join(sorted(set(miss))))
        # near copies of a shared phrase
        from ..translate import BI_ENTAIL_MIN, CHRF_MIN, chrf
        low = {p.lower().rstrip(".:"): p for p in shared}
        new = [] if eng else [x for x in texts if x["t"] not in shared and x["kind"] != "example"]
        for x in new:
            best = max(shared, key=lambda p: chrf(p, x["t"]) if abs(len(p) - len(x["t"])) < 40 else 0)
            if x["t"].lower().rstrip(".:") in low or chrf(best, x["t"]) >= 0.72:
                flag(x["t"], f"{x['where'][0]}: nearly the same as the shared phrase: {best}")
        pairs = [] if eng else [(READING.sub("", e["text"]).strip(), e["en"]) for s in d["lessons"] for e in s["examples"] if e.get("en")]
        mean = {} if model else stored(f"lessons_{iso}.json", {t: (en, t) for t, en in pairs})
        if model:
            if pairs:
                bt, ab, ba = compare(iso, [(en, t) for t, en in pairs])
                for (t, en), b, x, y in zip(pairs, bt, ab, ba):
                    bi, c = min(x["entailment"], y["entailment"]), chrf(en, b)
                    mean[t] = {"en": en, "t": t, "back": b, "entail": round(bi, 3), "chrf": round(c, 3), "ok": bi >= BI_ENTAIL_MIN or c >= CHRF_MIN}
        for t, v in mean.items():
            if not v["ok"]:
                flag(t, f"meaning given: {v['en']} / back-translation: {v['back']}")
        s = {"language": iso, "lessons": len(d["lessons"]), "questions": sum(len(s["practice"]) for s in d["lessons"]), "explanation_texts": len(texts),
             "shared_phrases": sum(x["t"] in shared for x in texts), "new_texts": len(new), "spelling": bool(known) or "no word list", "examples_checked": len(mean),
             "examples_not_checked": len({t for t, _ in pairs} - set(mean)), "form_errors": len(err),
             "flagged": len(flags), "open_flags": len(flags.keys() - keep.keys())}
        RUN.mkdir(parents=True, exist_ok=True)
        write_json(RUN / f"lessons_{iso}.json", {"summary": s, "form_errors": err, "flags": flags, "kept": keep, "new_texts": [x["t"] for x in new], "meaning": mean})
        print(json.dumps(s), flush=True)
        for e in err[:60]:
            print("   ", *e)
        for t, w in [f for f in flags.items() if f[0] not in keep][:60]:
            print("    flag:", t, "|", " / ".join(w))
        failed += len(err)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
