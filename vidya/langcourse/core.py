# Vidya Open: the shared English master of the language courses (words, sentences, conversations, readings, lessons)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Reads the plain-text master files and gives every text one id. The same ids are used in every language, so the app can pair
any two languages: the text of "I speak" is the meaning, the text of "I want to learn" is what is practised (decision D90).

  data/langcourse/core/words.txt       ids  w:<unit>:<word>      unit titles  u:<unit>
  data/langcourse/core/sentences.txt   ids  s:<unit>:<n>
  data/langcourse/core/texts.txt       ids  t:<text>             (title), t:<text>:<n> (line)
  data/langcourse/core/ui.txt          ids  x:<key>              the few words the course screens need
  (numbers, in this file)              ids  d:<number>
  data/langcourse/core/<iso>.txt       the same texts in another language, see translation()
  data/langcourse/lessons/<iso>.txt    a course in lessons: explanations in English, examples in the taught language"""
from __future__ import annotations

import re

from ..provenance import ROOT

CORE = ROOT / "data" / "langcourse" / "core"
LESSONS = ROOT / "data" / "langcourse" / "lessons"
LEVELS = ("A1", "A2")
NUMBERS = dict(zip([*range(21), 21, 25, *range(30, 101, 10), 200, 1000], """zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen
seventeen eighteen nineteen twenty twenty-one twenty-five thirty forty fifty sixty seventy eighty ninety hundred two_hundred thousand""".split()))
WOMEN = {"Amina", "Lin", "Maria", "Woman", "Doctor", "Teacher", "Clerk", "Manager"}


def _lines(p):
    for n, l in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
        if l.strip() and not l.startswith("#"):
            yield n, l.rstrip()


def _cells(s: str) -> list[str]:
    return [x.strip() for x in s.split("|")]


def words() -> tuple[list[dict], list[dict]]:
    units, out, u = [], [], None
    for n, l in _lines(CORE / "words.txt"):
        c = _cells(l.lstrip("@"))
        assert len(c) == 4 or len(c) == 5 and not l.startswith("@"), (n, l)
        if l.startswith("@"):
            u = c[0]
            units.append({"id": u, "title": c[1], "icon": c[2], "level": c[3]})
        else:
            out.append({"id": f"{u}:{c[0]}", "unit": u, "en": c[0], "pos": c[1], "sense": c[2], "picture": c[3], "show": c[4] if len(c) == 5 else c[0]})
    assert len({w["id"] for w in out}) == len(out)
    return units, out


def sentences() -> list[dict]:
    out, u = [], None
    for n, l in _lines(CORE / "sentences.txt"):
        if l.startswith("@"):
            u = l[1:].strip()
            continue
        c = _cells(l) + [""] * (2 - l.count("|"))
        assert len(c) == 3, (n, l)
        out.append({"id": f"{u}:{c[0]}", "unit": u, "en": c[1], "note": c[2]})
    assert len({s["id"] for s in out}) == len(out)
    return out


def texts() -> list[dict]:
    out = []
    for n, l in _lines(CORE / "texts.txt"):
        c = _cells(l.lstrip("@"))
        if l.startswith("@"):
            kind, tid = c[0].split()
            assert len(c) == 5, (n, l)
            out.append({"id": tid, "kind": kind, "title": c[1], "icon": c[2], "level": c[3], "note": c[4], "lines": []})
        elif out[-1]["kind"] == "talk":
            assert len(c) == 3, (n, l)
            out[-1]["lines"].append({"who": c[0], "en": c[1], "note": c[2]})
        else:
            assert len(c) == 2, (n, l)
            out[-1]["lines"].append({"en": c[0], "note": c[1]})
    assert len({t["id"] for t in out}) == len(out)
    return out


def ui() -> list[dict]:
    p = CORE / "ui.txt"
    if not p.exists():
        return []
    out = []
    for n, l in _lines(p):
        c = _cells(l)
        assert len(c) == 3, (n, l)
        out.append({"id": c[0], "en": c[1], "note": c[2]})
    return out


def core_texts() -> list[dict]:
    """Every text of the core that is translated into each language, with its id and the note for the translator."""
    units, ws = words()
    out = [{"id": f"u:{u['id']}", "en": u["title"], "note": "title of a topic"} for u in units]
    out += [{"id": f"w:{w['id']}", "en": w["en"], "pos": w["pos"], "note": w["sense"]} for w in ws]
    out += [{"id": f"d:{n}", "en": e.replace("_", " "), "pos": "num", "note": f"the number {n}, as people say it when they count"} for n, e in NUMBERS.items()]
    out += [{"id": f"s:{s['id']}", "en": s["en"], "note": s["note"]} for s in sentences()]
    speakers = {}
    for t in texts():
        out.append({"id": f"t:{t['id']}", "en": t["title"], "note": f"title of a {'conversation' if t['kind'] == 'talk' else 'reading text'}. {t['note']}"})
        for i, x in enumerate(t["lines"], 1):
            out.append({"id": f"t:{t['id']}:{i}", "en": x["en"], "note": "; ".join(v for v in (x.get("who", "") and f"{x['who']} speaks", x["note"]) if v)})
            if x.get("who"):
                speakers.setdefault(x["who"], None)
    out += [{"id": f"n:{w}", "en": w, "note": f"name or role of a speaker in a conversation ({'a woman' + (', she sells tickets' if w == 'Clerk' else '') if w in WOMEN else 'a man'})"} for w in speakers]
    out += [{"id": f"x:{x['id']}", "en": x["en"], "note": x["note"]} for x in ui()]
    return out


ALT = {"awoman": "a woman speaks", "aman": "a man speaks", "towoman": "to a woman", "toman": "to a man", "tomany": "to several people", "woman": "the word for a woman", "man": "the word for a man",
       "polite": "the polite form", "friendly": "the familiar form"}
FIELDS = {"r": "reading help in Latin letters", "m": "the same text with stress, vowel or tone marks", "g": "gender or noun class", "pl": "plural", "pl.r": "reading help for the plural",
          "pl.m": "plural with marks", "full": "the word with its article", "mw": "measure word", "also": "other correct words, separated by ;"}


def translation(iso: str) -> dict:
    """The core texts in one language. One text per line:

        id | text | r=... | g=... | pl=... | awoman=... | awoman.r=...

    r, m, g, pl, full, mw, also: see FIELDS. awoman, aman, towoman ... : the same sentence when other people speak, see ALT.
    Lines that start with @ hold decisions of the writer and the reviewers:
        @convention text        how this language is written here (address, spelling, reading help)
        @same_word id = id | reason       two words of one topic that really are one word in this language
        @same_spelling id | reason        written as in English, and that is right
        @known word word ...              correct words that are missing in the word list of the spelling check
        @keep id | reason                 a flag of the automatic checks that was read and is not a mistake"""
    d = {"language": iso, "conventions": [], "same_word": {}, "same_spelling": {}, "known": set(), "keep": {}, "texts": {}}
    for n, l in _lines(CORE / f"{iso}.txt"):
        if l.startswith("@"):
            k, _, v = l[1:].partition(" ")
            a, *why = _cells(v)
            if k == "convention":
                d["conventions"].append(v)
            elif k == "known":
                d["known"] |= set(v.split())
            elif k == "same_word":
                x, y = [i.strip() for i in a.split(" = ")]
                d["same_word"][frozenset((x, y))] = " ".join(why)
            elif k in ("same_spelling", "keep"):
                assert why and why[0], (iso, n, l)
                d[k][a] = " ".join(why)
            else:
                raise AssertionError((iso, n, l))
            continue
        c = _cells(l)
        assert len(c) >= 2 and c[0] not in d["texts"], (iso, n, l)
        x = {"t": c[1]}
        for y in c[2:]:
            if not y:
                continue
            k, eq, v = y.partition("=")
            k, v = k.strip(), v.strip()
            assert eq and v and (k in FIELDS or k.split(".")[0] in ALT and k.split(".")[1:] in ([], ["r"], ["m"])), (iso, n, y)
            if k in FIELDS:
                x[k] = [i.strip() for i in v.split(";") if i.strip()] if k == "also" else v
            else:
                a, _, part = k.partition(".")
                x.setdefault("alt", {}).setdefault(a, {})[part or "t"] = v
        d["texts"][c[0]] = x
    return d


GAP = "___"
KEYS = ("goal", "p", "th", "r", "ex", "e", "m", "q", "tip", "read")


def _fixed(s: str) -> dict:
    """'text || a || b' -> text with {0}, {1} and the fragments that stay in the taught language."""
    parts = [x.strip() for x in s.split("||")]
    used = {int(x) for x in re.findall(r"\{(\d)\}", parts[0])}
    return {"t": parts[0], "f": parts[1:]} if used else {"t": parts[0], **({"f": parts[1:]} if len(parts) > 1 else {})}


def lessons(iso: str) -> dict:
    stages, out = [], []
    sids, wids = {s["id"] for s in sentences()}, {w["id"] for w in words()[1]}
    tids = {t["id"] for t in texts()}
    for n, l in _lines(LESSONS / f"{iso}.txt"):
        if l.startswith("@stage"):
            c = _cells(l[6:])
            stages.append({"id": c[0], "title": c[1], "icon": c[2]})
            continue
        if l.startswith("@"):                                                       # @known, @keep, @own: for lesson_check
            continue
        if l.startswith("=="):
            c = [x.strip() for x in l[2:].split("|", 4)]
            assert len(c) == 5 and c[1] in {s["id"] for s in stages} and c[2] in LEVELS, (n, l)
            out.append({"id": c[0], "stage": c[1], "level": c[2], "icon": c[3], "title": _fixed(c[4]), "body": [], "examples": [], "mistakes": [], "practice": []})
            continue
        k, v = l.split(":", 1)
        v = v.strip()
        assert k in KEYS, (n, l)
        s = out[-1]
        if k == "goal":
            s["goal"] = _fixed(v)
        elif k in ("p", "tip"):
            s["body"].append({"k": k, **_fixed(v)})
        elif k == "th":
            s["body"].append({"k": "table", "head": _cells(v), "rows": []})
        elif k == "r":
            tab = next(b for b in reversed(s["body"]) if b["k"] == "table")
            row = _cells(v)
            assert len(row) == len(tab["head"]), (n, l, tab["head"])
            assert all(x[1:] in wids for x in row if x.startswith("=")), (n, l)      # =unit:word is the meaning of a shared word
            tab["rows"].append(row)
        elif k == "ex":
            for x in (y.strip() for y in v.split(",")):
                assert x in sids, (n, x)
                s["examples"].append({"ref": x})
        elif k == "e":
            c = [x.strip() for x in v.split("=>")]
            s["examples"].append({"text": c[0], **({"en": c[1]} if len(c) > 1 else {})})
        elif k == "read":
            assert v in tids, (n, v)
            s["read"] = v
        elif k == "m":
            head, _, why = v.partition("||")
            wrong, right = [x.strip() for x in head.split("=>")]
            s["mistakes"].append({"wrong": wrong, "right": right, **_fixed(why.strip())})
        elif k == "q":
            v, *fr = [x.strip() for x in v.split("||")]
            c = _cells(v)
            opts = [x.rstrip("*").strip() if x.endswith("*") else x for x in c[1:]]
            ans = [x.rstrip("*").strip() for x in c[1:] if x.endswith("*")]
            assert len(ans) == 1 and len(set(opts)) == len(opts) >= 2, (n, l)
            tr = c[0].startswith("~")                          # the question itself is translated
            assert tr or GAP in c[0] or "_" in c[0] or "-" in c[0], (n, l)
            s["practice"].append({**({"t": c[0][1:].strip(), **({"f": fr} if fr else {})} if tr else {"q": c[0]}), "options": opts, "answer": ans[0]})
    ids = [s["id"] for s in out]
    assert len(set(ids)) == len(ids), iso
    for s in out:
        for x in walk(s):
            need, have = {int(i) for i in re.findall(r"\{(\d)\}", x["t"])}, len(x.get("f") or [])
            assert need == set(range(have)), (iso, s["id"], x)
        assert s["body"] and s.get("goal"), s["id"]
    return {"language": iso, "stages": stages, "lessons": out}


def walk(s: dict):
    """Every explanation text of a lesson (the parts that are translated), as {t, f}."""
    yield s["title"]
    yield s["goal"]
    for b in s["body"]:
        if b["k"] != "table":
            yield b
        else:
            for h in b["head"]:
                yield {"t": h.lstrip("~")}
            for r in b["rows"]:
                for c in r:
                    if c.startswith("~"):
                        yield {"t": c[1:]}
    for m in s["mistakes"]:
        yield m
    for q in s["practice"]:
        if "t" in q:
            yield q


def lesson_texts(iso: str) -> list[dict]:
    """Unique explanation texts of a course: English text with {n}, the fragments, and where it is used."""
    d, seen = lessons(iso), {}
    def add(t, f, where, kind):
        if t:
            x = seen.setdefault(t, {"t": t, "f": [], "where": [], "kind": kind})
            if f and f not in x["f"]:
                x["f"].append(f)
            x["where"].append(where)
    for s in d["stages"]:
        add(s["title"], None, "stage", "title")
    for s in d["lessons"]:
        for x in walk(s):
            add(x["t"], x.get("f"), s["id"], "text")
        for x in s["examples"]:
            if x.get("en") or (iso == "eng" and x.get("text")):
                add(x.get("en") or x["text"], None, s["id"], "example")
    return list(seen.values())
