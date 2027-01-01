# Vidya Open: put the full language courses (shared core, lessons, explanations) into the app's language modules
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D90. Takes the module made by build.py or all_languages.py (letters, numbers, days, months from Unicode and Wiktionary)
and adds, for every language that has a checked core file (data/langcourse/core/<iso>.txt):

  words with pictures, article, gender, plural and reading help; sentences; conversations; reading texts;
  the words of the course screens; the lessons of the course, if data/langcourse/lessons/<iso>.txt is there.

The explanations of all lessons are kept once per speaker language in app/data/langcourse/bank_<iso>.json (key of the English text -> text).
No model is needed; it runs in a few seconds.

    python3 -m vidya.langcourse.course"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import unicodedata

from .. import AUTHOR
from ..provenance import ROOT, write_json
from . import content_sha256, core, module_file, tier_of
from .check import EVIDENCE, NLLB, dictionary_status

OUT = ROOT / "app" / "data" / "langcourse"
BANK = ROOT / "data" / "langcourse" / "bank"
RUN = ROOT / "runs" / "langcourse"
STATUS = "written by AI and checked by machine; not yet checked by a native speaker"
# The sentences of the first version of the courses, in their order there: the app moves a learner's old progress to the new ids.
FIRST = ["greetings:1", "jobs:1", "people:1", "people:2", "food:1", "animals:1", "nature:1", "questions:1", "food:2", "home:8", "greetings:3", "greetings:4"]
OLD_SENTENCES = {"cmn": [x for x in FIRST if x not in ("food:1", "home:8")], "swh": [x for x in FIRST if x != "animals:1"], **{i: [] for i in ("swe", "afr", "dan", "zsm", "cat")}}
SOURCES = {"T": "Wiktionary", "W": "Wiktionary", "O": "WOLD", "N": "NorthEuraLex", "I": "IDS", "C": "Unicode CLDR"}


def key(text: str) -> str:
    """The key of an explanation text: the first 10 signs of the SHA-256 of the English text."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:10]


def bank(iso: str) -> dict:
    """Checked translations of the explanation texts into one language: lines "key | text"."""
    p = BANK / f"{iso}.txt"
    return {c[0]: c[1] for c in (core._cells(l) for _, l in core._lines(p) if not l.startswith("@"))} if p.exists() else {}


def lessons_for_app(iso: str) -> dict | None:
    if not (core.LESSONS / f"{iso}.txt").exists():
        return None
    d = core.lessons(iso)

    def tx(t, f=None):
        return {"k": key(t), "t": t, **({"f": f} if f else {})}
    out = []
    for s in d["lessons"]:
        body = []
        for b in s["body"]:
            if b["k"] == "table":
                body.append({"kind": "table", "head": [tx(h.lstrip("~")) if h else "" for h in b["head"]],
                             "rows": [[tx(c[1:]) if c.startswith("~") else {"w": c[1:]} if c.startswith("=") else c for c in r] for r in b["rows"]]})
            else:
                body.append({"kind": b["k"], **tx(b["t"], b.get("f"))})
        ex = []
        for x in s["examples"]:
            en = x.get("en") or (x.get("text") if iso == "eng" else None)
            ex.append({"ref": x["ref"]} if "ref" in x else {"text": x["text"], **({"roman": x["r"]} if x.get("r") else {}), "en": tx(en)})
        out.append({"id": s["id"], "stage": s["stage"], "level": s["level"], "icon": s["icon"], "title": tx(s["title"]["t"], s["title"].get("f")),
                    "goal": tx(s["goal"]["t"], s["goal"].get("f")), "body": body, "examples": ex,
                    "mistakes": [{"wrong": m["wrong"], "right": m["right"], "why": tx(m["t"], m.get("f"))} for m in s["mistakes"]],
                    "practice": [{**({"ask": tx(q["t"], q.get("f"))} if "t" in q else {"q": q["q"]}), "options": q["options"], "answer": q["answer"]} for q in s["practice"]],
                    **({"read": s["read"]} if s.get("read") else {})})
    return {"stages": [{"id": s["id"], "icon": s["icon"], "title": tx(s["title"])} for s in d["stages"]], "list": out}


SILENT = ("–", "")


def letter_cards(iso: str) -> list[dict]:
    """Letters with their sound and an example word, from the tables of the lessons about letters. The sound has its own column or stands
    in brackets after the letter."""
    if not (core.LESSONS / f"{iso}.txt").exists():
        return []
    out: dict[str, dict] = {}
    for s in core.lessons(iso)["lessons"]:
        for b in s["body"] if s["stage"] == "letters" else []:
            head = [h.lstrip("~") for h in b["head"]] if b["k"] == "table" else []
            col = lambda *names: next((head.index(h) for h in names if h in head), None)
            letter = col("Capital") if iso == "eng" else col("Letter", "Capital", "Sign", "At the beginning", "Letters")
            sound, word, means = col("Sound", "How it sounds", "Name of the letter"), col("Example word", "Example words"), col("Meaning")
            if letter is None or word is None:
                continue
            for r in b["rows"]:
                m = re.match(r"(.*?)\s*\[(.*?)\]", r[letter])
                c, say = (m[1], m[2]) if m else (r[letter], "")
                if head[:2] == ["Capital", "Small"]:
                    c += " " + r[1]
                say = say or (re.sub(r"[\[\]]", "", r[sound]) or r[word] and "–" if sound is not None else "")      # no sound, but an example: a silent letter (Spanish h)
                if not c or not say or c.startswith("~"):
                    continue
                if c in out:                                 # one letter with two sounds is one card: Spanish c is /k/ and /s/
                    if say not in SILENT and say not in out[c]["sound"].split(", "):
                        out[c]["sound"] = say if out[c]["sound"] in SILENT else out[c]["sound"] + ", " + say
                    continue
                out[c] = {"letter": c, "sound": say, **({"example": r[word]} if r[word] else {}),
                          **({"meaning": r[means][1:]} if means is not None and r[means].startswith("=") else {})}
    return list(out.values())


def covers(card: str, letter: str) -> bool:
    """Does the card "D d" (or "que, qui") show this letter of the alphabet list?"""
    return letter in re.split(r"[ ,]+", card) or letter.upper() in re.split(r"[ ,]+", card)


def all_letters(iso: str, alphabet: list[str]) -> list[dict]:
    """The cards from the lessons, and after them every letter of the alphabet list (Unicode CLDR) that no lesson table shows.
    Signs that stand only on another letter are not letters of their own; the tables show them on a letter."""
    cards = letter_cards(iso)
    rest = [x for x in alphabet if unicodedata.category(x[0])[0] == "L" and not any(covers(c["letter"], x) for c in cards)] if cards else []
    return cards + [{"letter": x, "sound": ""} for x in rest]


def dictionaries(iso: str) -> list[str]:
    """The names of the dictionaries that have words of this language in our evidence file."""
    ev = json.loads((EVIDENCE / f"{iso}.json").read_text(encoding="utf-8"))
    kinds = {k for v in ev.values() for e in v for k in e[1]}
    return list(dict.fromkeys(name for k, name in SOURCES.items() if k in kinds))


PINYIN = dict(x.split(":") for x in """个:gè 只:zhī 位:wèi 张:zhāng 条:tiáo 种:zhǒng 块:kuài 把:bǎ 家:jiā 杯:bēi 片:piàn 辆:liàng 颗:kē 头:tóu 件:jiàn 根:gēn 顿:dùn 支:zhī
    部:bù 间:jiān 场:cháng 碗:wǎn 匹:pǐ 扇:shàn 本:běn 台:tái 棵:kē 朵:duǒ 座:zuò 双:shuāng 段:duàn 份:fèn 道:dào 封:fēng 对:duì 栋:dòng 所:suǒ 盏:zhǎn 节:jié 阵:zhèn 顶:dǐng
    副:fù 列:liè 架:jià 次:cì 起:qǐ 枚:méi 口:kǒu 首:shǒu 幅:fú 项:xiàng""".split())           # 场 is cháng for rain, snow and storms, the only things in the course that need it


GENDERS = {"m": "Masculine", "f": "Feminine", "n": "Neuter"}


def genders(items: list) -> dict:
    """The names of the genders as explanations (they are words of the lesson tables, so they are in the bank of every speaker language)."""
    used = {x.get("gender") for x in items}
    return {g: {"t": t, "k": key(t)} for g, t in GENDERS.items() if g in used}


def shown_forms(iso: str, o: dict) -> dict:
    """What the word card shows for a noun besides the word. Danish and Swedish: "en søster", and "søsteren" below it. The dictionary form with the ending, "søsteren"
    (the sister), is not the word that means "sister". Chinese, Indonesian and Malay: one thing with its measure word (一个朋友, seorang teman)."""
    if o.get("gender") in ("en", "et", "ett"):
        some = {"full": f"{o['gender']} {o['word']}"} if o.get("plural") else {"full": ""}    # milk, rain: "en mælk" is not what a learner should say
        return some | ({"definite": o["full"]} if o.get("full") else {})
    if iso in ("dan", "swe") and o.get("full"):                                              # only in the plural: bukser, bukserne
        return {"full": "", "definite": o["full"]}
    if o.get("measure") and iso == "cmn":
        return {"one": "一" + o["measure"] + o["word"], "one_roman": f"yī {PINYIN[o['measure']]} {o['roman']}"}
    if o.get("measure") and iso in ("ind", "zsm"):
        return {"one": f"se{o['measure']} {o['word']}"}
    return {}


def make(iso: str) -> dict:
    """The complete module of a full course, from the texts in data/langcourse. Letters, days and months are those of the module file."""
    d = json.loads((OUT / module_file(iso)).read_text(encoding="utf-8"))
    units, words = core.words()
    eng = iso == "eng"
    if eng:
        T, seen = {x["id"]: {"t": x["en"]} for x in core.core_texts()}, {}
    else:
        tr = core.translation(iso)
        T, seen = tr["texts"], dictionary_status(iso, tr)

    def form(i, name="text"):
        x = T[i]
        o = {name: x["t"]}
        if x.get("r"):
            o["roman"] = x["r"]
        if x.get("m"):
            o["marked"] = x["m"]
        if x.get("alt"):
            o["alt"] = {k: [v["t"], v.get("r")] if v.get("r") else [v["t"]] for k, v in x["alt"].items()}
        return o
    items = []
    for w in words:
        i = "w:" + w["id"]
        if i not in T:
            continue
        x = T[i]
        o = {"id": w["id"], "unit": w["unit"], **form(i, "word"), "picture": w["picture"]}
        for a, b in (("g", "gender"), ("pl", "plural"), ("pl.r", "plural_roman"), ("full", "full"), ("mw", "measure"), ("also", "also")):
            if x.get(a):
                o[b] = x[a]
        o.update(shown_forms(iso, o))
        o = {k: v for k, v in o.items() if v != "" or k == "picture"}
        if eng and w["show"] != w["en"]:
            o["show"] = w["show"]
        o["check"] = "source language" if eng else {"two": "two sources agree", "one": "one human source"}.get(seen.get(i), "")
        items.append(o)
    d.update({"format": "vidya-langcourse/2", "author": AUTHOR, "units": [{**u} for u in units],
              "unit_titles": {u["id"]: T[f"u:{u['id']}"]["t"] for u in units if f"u:{u['id']}" in T}, "items": items,
              "sentences": [{"id": s["id"], "unit": s["unit"], **form("s:" + s["id"])} for s in core.sentences() if "s:" + s["id"] in T],
              "texts": [{"id": t["id"], "kind": t["kind"], "icon": t["icon"], "level": t["level"], "title": T[f"t:{t['id']}"]["t"],
                         "lines": [{**({"who": x["who"]} if x.get("who") else {}), **form(f"t:{t['id']}:{n}")} for n, x in enumerate(t["lines"], 1)]}
                        for t in core.texts() if f"t:{t['id']}" in T],
              "names": {k[2:]: v["t"] for k, v in T.items() if k.startswith("n:")}, "ui": {k[2:]: v["t"] for k, v in T.items() if k.startswith("x:")},
              "old_sentences": OLD_SENTENCES.get(iso, FIRST), "letter_cards": all_letters(iso, d["letters"]), "lessons": lessons_for_app(iso), "genders": genders(items), "explanations": len(bank(iso)),
              "licence": "CC BY-SA 4.0", "status": STATUS})
    nums = [{"n": n, "word": T[f"d:{n}"]["t"], **({"roman": T[f"d:{n}"]["r"]} if T[f"d:{n}"].get("r") else {}),
             "check": "source language" if eng else {"two": "two sources agree", "one": "one human source"}.get(seen.get(f"d:{n}"), "")} for n in core.NUMBERS if f"d:{n}" in T]
    if nums:
        d["numbers"] = nums
    d["sources"] = {k: v for k, v in (d.get("sources") or {}).items() if k in ("letters", "days_months")} | {
        "words": "Vidya Open (English master list)" if eng else "Vidya Open, checked with " + ", ".join(dictionaries(iso))}
    d["content_sha256"] = content_sha256(d)
    return d


def module(iso: str) -> dict:
    d = make(iso)
    write_json(OUT / module_file(iso), d, pretty=False)
    return {"words": len(d["items"]), "sentences": len(d["sentences"]), "texts": len(d["texts"]), "lessons": len((d["lessons"] or {}).get("list", []))}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    langs = argv or ["eng"] + [i for i in NLLB if (core.CORE / f"{i}.txt").exists()]
    out = {}
    for iso in langs:
        out[iso] = module(iso)
        b = bank(iso)
        if b:
            write_json(OUT / f"bank_{iso}.json", b, pretty=False)
            out[iso]["explanations"] = len(b)
        print("  course", iso, out[iso], flush=True)
    index = sorted(set(json.loads((OUT / "index.json").read_text(encoding="utf-8"))) | set(langs))
    write_json(OUT / "index.json", index, pretty=False)
    mods = json.loads((OUT / "modules.json").read_text(encoding="utf-8"))
    for m in mods:
        if m["code"] in out:
            m.update(tier=1, words=out[m["code"]]["words"])
        elif m["tier"] in (2, 3) and (f := OUT / module_file(m["code"])).exists():     # the correction of the calendars (LC1) left some modules without days
            d = json.loads(f.read_text(encoding="utf-8"))
            if d["tier"] != tier_of(d):
                d["tier"] = m["tier"] = tier_of(d)
                write_json(f, d, pretty=False)
        if m["tier"] == 4 and not m["words"]:                                             # nothing to teach yet: no file
            (OUT / module_file(m["code"])).unlink(missing_ok=True)
    write_json(OUT / "modules.json", mods, pretty=False)
    names, a = {1: "full course", 2: "basics course", 3: "word course", 4: "information only"}, RUN / "all_languages.json"
    if a.exists():                                          # the numbers that the README and the results page show
        write_json(a, {**json.loads(a.read_text(encoding="utf-8")), "by_tier": {v: sum(m["tier"] == k for m in mods) for k, v in names.items()}})
    old = json.loads((RUN / "course.json").read_text(encoding="utf-8")) if (RUN / "course.json").exists() else {}
    write_json(RUN / "course.json", {**old, **out})
    return {"courses": out, "by_tier": {v: sum(m["tier"] == k for m in mods) for k, v in names.items()}}


if __name__ == "__main__":
    main()
