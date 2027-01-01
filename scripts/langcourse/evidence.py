# Vidya Open: what human-written dictionaries say about every word of the language courses
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Builds one evidence sheet per language for the shared word list (data/langcourse/core/words.txt, decision D90).

Sources, all written by people:
  T  translation tables of the English Wiktionary (CC BY-SA), machine-readable copy from kaikki.org
  W  entries of the language itself in the English Wiktionary (CC BY-SA), kaikki.org
  O  World Loanword Database, WOLD 4.0 (CC BY 4.0, doi 10.5281/zenodo.5139859)
  N  NorthEuraLex 0.9 (CC BY-SA 4.0, doi 10.5281/zenodo.5121268)
  I  Intercontinental Dictionary Series (CC BY 4.0, doi 10.5281/zenodo.23245041)

  C  number-spelling rules of Unicode CLDR (Unicode licence), for numbers only
  G  Grambank 1.0.3 (CC BY 4.0, doi 10.5281/zenodo.7844558): yes or no answers of linguists to 195 questions about the grammar

A sheet lists candidates; it does not decide. A word can be there with a wrong meaning, so a writer chooses and a checker reads.

    python3 scripts/langcourse/evidence.py fetch hin guj      # downloads to data/_cache/langcourse (once) and writes data/langcourse/evidence_sources.json
    python3 scripts/langcourse/evidence.py sheet hin guj      # writes the sheets
    python3 scripts/langcourse/evidence.py grammar OUTDIR     # one grammar sheet per language that Grambank describes, for the writers of the lessons"""
from __future__ import annotations

import collections
import csv
import gzip
import hashlib
import io
import json
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.langcourse import core  # noqa: E402
from vidya.langcourse.check import NLLB, norm  # noqa: E402
from vidya.provenance import write_json  # noqa: E402

CACHE = ROOT / "data" / "_cache" / "langcourse"
OUT = ROOT / "data" / "langcourse" / "evidence"
UA = "VidyaOpen/0.2 (open-science education research)"
# our code -> (name of the Wiktionary extract, codes in translation tables, WOLD, NorthEuraLex, IDS numbers)
SRC = {"hin": ("Hindi", ["hi"], None, "hin", None), "spa": ("Spanish", ["es"], None, "spa", "176"), "arb": ("Arabic", ["ar", "arb"], None, "arb", None),
       "fra": ("French", ["fr"], None, "fra", "171"), "cmn": ("Chinese", ["cmn", "zh"], "MandarinChinese", "cmn", None), "ben": ("Bengali", ["bn"], None, "ben", None),
       "por": ("Portuguese", ["pt"], None, "por", "178"), "rus": ("Russian", ["ru"], None, "rus", "204"), "urd": ("Urdu", ["ur"], None, None, None),
       "ind": ("Indonesian", ["id"], "Indonesian", None, None), "swh": ("Swahili", ["sw"], "Swahili", None, None), "pbt": ("Pashto", ["ps"], None, "pbu", None),
       "prs": ("Persian", ["prs", "fa"], None, "pes", "214"), "guj": ("Gujarati", ["gu"], None, None, None), "hau": ("Hausa", ["ha"], "Hausa", None, "220"),
       "amh": ("Amharic", ["am"], None, None, None), "swe": ("Swedish", ["sv"], None, "swe", "187"), "afr": ("Afrikaans", ["af"], None, None, None),
       "dan": ("Danish", ["da"], None, "dan", "186"), "zsm": ("Malay", ["ms", "zsm"], None, None, None), "cat": ("Catalan", ["ca"], None, "cat", "177")}
TABLE_CODES = sorted({c for v in SRC.values() for c in v[1]} | set("en eo oc de mt ro gl cy sk nb no sq vi tl cs bs sh tr".split()))
KEEP = {"plural", "romanization", "canonical", "feminine", "masculine", "definite", "indefinite", "singular", "infinitive", "present", "past", "imperative", "stem",
        "construct", "class", "classifier", "diminutive", "vocalized", "verbal-noun", "oblique", "direct"}
# other English words with the same meaning, used only to find entries
SAME = {"colour": ["color"], "grey": ["gray"], "trousers": ["pants"], "glasses": ["spectacles", "eyeglasses"], "parents": ["parent"], "photo": ["photograph"],
        "rubbish": ["garbage", "trash", "waste"], "ill": ["sick"], "film": ["movie"], "football": ["soccer", "association football"], "internet": ["Internet"],
        "shopkeeper": ["storekeeper"], "doctor": ["physician"], "see you later": ["goodbye"], "plane": ["airplane", "aeroplane"], "autumn": ["fall"],
        "toilet": ["lavatory", "restroom"], "pharmacy": ["drugstore"], "bicycle": ["bike"], "child": ["kid"], "stomach": ["belly"], "shop": ["store"],
        "job": ["employment", "occupation"], "afraid": ["frightened", "scared"], "police officer": ["policeman"], "kilogram": ["kilo"], "phone": ["telephone", "mobile phone", "cell phone"],
        "journey": ["trip", "voyage"], "coat": ["overcoat"], "dinner": ["supper"], "road": ["way"], "earth": ["Earth"], "difficult": ["hard"], "fast": ["quick"],
        "delicious": ["tasty"], "electricity": ["power"], "people": ["person"], "clothes": ["clothing"], "wear": ["dressed"], "hat": ["cap"], "smile": ["smiling"],
        "number": ["numeral"], "neighbour": ["neighbor"], "how much": ["how many"], "which": ["what"], "hungry": ["hunger"], "thirsty": ["thirst"], "box": ["carton"],
        "bowl": ["dish"], "spicy": ["hot"], "worried": ["anxious"], "healthy": ["health"], "warm": ["warmth"], "live": ["reside", "dwell"], "study": ["learn"],
        "call": ["telephone", "phone"], "motorcycle": ["motorbike"], "television": ["TV"], "wrong": ["incorrect"], "correct": ["right"], "straight on": ["straight ahead", "straight"],
        "get up": ["rise", "wake up"], "you are welcome": ["you're welcome"], "help!": ["help"], "rainy season": ["monsoon"], "ambulance": [], "put": ["place"], "meet": ["encounter"],
        "leave": ["depart"], "hundred": ["one hundred", "a hundred", "100"], "thousand": ["one thousand", "a thousand", "1000"], "young": ["youthful"], "food": ["meal"], "time": ["era"]}
POS = {"noun": {"noun", "name"}, "verb": {"verb"}, "adj": {"adj", "det"}, "adv": {"adv", "noun"}, "pron": {"pron", "adv", "det"}, "det": {"det", "pron", "adj"},
       "num": {"num", "noun", "adj", "det", "name"}, "conj": {"conj", "adv", "particle"}, "prep": {"prep", "postp", "adv", "suffix", "particle", "prefix"}}
WEAK = {"obsolete", "archaic", "dated", "rare", "vulgar", "slang", "literary", "dialectal", "regional", "misspelling", "nonstandard"}
STOP = set("a an the of to in for and or with is that as it which by on at from one used if there not word".split())


def _stream(url: str):
    p = subprocess.Popen(["curl", "-sSfL", "--retry", "5", "-A", UA, url], stdout=subprocess.PIPE)
    for line in p.stdout:
        try:
            yield json.loads(line)
        except ValueError:
            continue
    if p.wait():
        raise SystemExit(f"download failed: {url}")


def fetch_english():
    """Translation tables of the common English words (the whole file is about 3 GB, so only what is needed is kept)."""
    from wordfreq import top_n_list
    want = set(top_n_list("en", 9000)) | {w["en"] for w in core.words()[1]} | {a for v in SAME.values() for a in v}
    with gzip.open(CACHE / "wikt_en.jsonl.gz", "wt", encoding="utf-8") as o:
        for w in _stream("https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl"):
            if w.get("word") not in want or w.get("lang_code") != "en":
                continue
            t = list(w.get("translations") or []) + [x for s in w.get("senses") or [] for x in s.get("translations") or []]
            t = [{q: x.get(q) for q in ("code", "lang_code", "word", "roman", "sense", "tags")} for x in t if x.get("word") and (x.get("code") or x.get("lang_code")) in TABLE_CODES]
            if t:
                o.write(json.dumps({"word": w["word"], "pos": w.get("pos"), "tr": t}, ensure_ascii=False) + "\n")


def fetch(iso: str):
    """The language's own entries: meanings, gender, key forms, sounds; and the list of all words and forms for the spelling check."""
    q = urllib.parse.quote(SRC[iso][0])
    words = set()
    with gzip.open(CACHE / f"dict_{iso}.jsonl.gz", "wt", encoding="utf-8") as o:
        for e in _stream(f"https://kaikki.org/dictionary/{q}/kaikki.org-dictionary-{q}.jsonl"):
            words.add(e.get("word"))
            words |= {f["form"] for f in e.get("forms") or [] if f.get("form") and "romanization" not in (f.get("tags") or []) and len(f["form"]) < 40}
            se = e.get("senses") or []
            gl = [(s.get("glosses") or [""])[-1][:160] for s in se if not (s.get("form_of") or s.get("alt_of"))][:12]
            if not gl:
                continue
            o.write(json.dumps({"w": e["word"], "p": e.get("pos"), "g": gl, "t": sorted({t for s in se for t in s.get("tags", [])} | set(e.get("tags") or []))[:25],
                                "f": [{"f": f["form"], "t": f.get("tags")} for f in e.get("forms") or [] if f.get("form") and set(f.get("tags") or []) & KEEP and len(f["tags"]) <= 3][:24],
                                "h": [h.get("expansion", "")[:200] for h in e.get("head_templates") or []][:1],
                                "s": [{"i": s.get("ipa"), "t": s.get("tags")} for s in e.get("sounds") or [] if s.get("ipa")][:6]}, ensure_ascii=False) + "\n")
    (CACHE / f"words_{iso}.json").write_text(json.dumps(sorted(x for x in words if x), ensure_ascii=False), encoding="utf-8")


# The four databases, as they were on 27 December 2026: name -> (record on zenodo.org, SHA-256 of the file)
ZENODO = {"wold": (5139859, "4ec8e8d6eab1f49354388443620604c3177766a589e6700eb1e3bdb7b679858e"), "nel": (5121268, "68e67d9288b90549464f7f3e02220e2fb7ab5f8820c88fc1c00bff4ea90ef3fe"),
          "ids": (23245041, "be176601ff4d471a38930f58a69dd51051f01fd155c455bc875aaa4e2fa870fa"), "grambank": (7844558, "fc1c41c5570af7d304ba28f87bdd8b73bef07f2557483fdd908a98160cfd050e")}


def fetch_databases():
    """WOLD, NorthEuraLex, IDS and Grambank from Zenodo. A file that is not the one we used is refused."""
    for name, (record, sha) in ZENODO.items():
        f = CACHE / f"{name}.zip"
        if not f.exists():
            get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=120).read()
            files = json.loads(get(f"https://zenodo.org/api/records/{record}/files"))["entries"]
            time.sleep(10)                                  # robots.txt of zenodo.org asks for ten seconds between two requests
            f.write_bytes(get(next(x["links"]["content"] for x in files if x["key"].endswith(".zip"))))
            time.sleep(10)
        got = hashlib.sha256(f.read_bytes()).hexdigest()
        if got != sha:
            raise RuntimeError(f"{f.name} is not the file that we used: SHA-256 {got}, expected {sha}")


def manifest():
    """data/langcourse/evidence_sources.json: what was downloaded, from where, when, and its SHA-256. The files from kaikki.org and Unicode change
    from time to time, so a later download can give other evidence; the evidence files in the repository are those of this list."""
    from datetime import date
    rows = []
    for f in sorted([*CACHE.glob("*.zip"), *CACHE.glob("*.jsonl.gz"), *(x for i in SRC if (x := CACHE / "rbnf" / f"{RBNF.get(i) or SRC[i][1][0]}-SpelloutRules.txt").exists())]):
        n, iso = f.name.split(".")[0], f.name[5:8]
        url = (f"https://zenodo.org/records/{ZENODO[n][0]}" if n in ZENODO else "https://kaikki.org/dictionary/English/kaikki.org-dictionary-English.jsonl" if n == "wikt_en"
               else "https://kaikki.org/dictionary/{0}/kaikki.org-dictionary-{0}.jsonl".format(urllib.parse.quote(SRC[iso][0])) if n.startswith("dict_") else
               f"npm package cldr-rbnf 49.1.0, rbnf/{f.name}")
        rows.append({"file": f.name, "source": url, "date": date.fromtimestamp(f.stat().st_mtime).isoformat(), "bytes": f.stat().st_size,
                     "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "kept": "the whole file" if n in ZENODO or f.suffix == ".txt" else "the parts that we need (fetch, fetch_english)"})
    write_json(ROOT / "data" / "langcourse" / "evidence_sources.json", rows)


RBNF = {"cmn": "zh", "swh": "sw", "zsm": "ms", "prs": "fa_AF", "arb": "ar"}


def number_word(iso: str, n: int) -> str | None:
    """The word for a number by the CLDR spelling rules (RBNF), a small reader for the plain rules that are needed up to 1,000."""
    loc = RBNF.get(iso) or SRC[iso][1][0]
    p = CACHE / "rbnf" / f"{loc}-SpelloutRules.txt"
    if not p.exists():
        url = f"https://raw.githubusercontent.com/unicode-org/cldr-json/main/cldr-json/cldr-rbnf/rbnf/{loc}-SpelloutRules.txt"
        p.parent.mkdir(parents=True, exist_ok=True)
        if subprocess.run(["curl", "-sSfL", "-A", UA, "-o", str(p), url]).returncode:
            p.write_text("", encoding="utf-8")        # this language has no rules
    sets, cur = {}, None
    for l in p.read_text(encoding="utf-8").splitlines():
        if re.match(r"%+[\w-]+:$", l.strip()):
            cur = sets.setdefault(l.strip()[:-1], [])
        elif cur is not None and (m := re.match(r"(\d+)(?:/(\d+))?(>*): (.*);$", l.strip())):
            cur.append((int(m[1]), int(m[2] or 10), m[4].lstrip("'")))

    def say(name, k):
        rule = [r for r in sets[name] if r[0] <= k]
        if not rule:
            return ""
        base, radix, text = rule[-1]
        div = 1
        while base and div * radix <= base:
            div *= radix
        high, low = divmod(k, div)
        text = re.sub(r"\[(.*?)\]", lambda m: m[1] if low else "", text)
        text = re.sub(r"\$\(cardinal,(.*?)\)\$", lambda m: re.search((r"one\{(.*?)\}" if high == 1 and "one{" in m[1] else r"other\{(.*?)\}"), m[1])[1], text)
        text = re.sub(r"=(%+[\w-]+)=", lambda m: say(m[1], k), text)
        text = re.sub(r"<(%+[\w-]+)<", lambda m: say(m[1], high), text).replace("<<", "\x01")
        text = re.sub(r">(%+[\w-]+)>", lambda m: say(m[1], low), text).replace(">>>", "\x02").replace(">>", "\x02").replace("→→", "\x02").replace("←←", "\x01")
        return text.replace("\x01", say(name, high) if "\x01" in text else "").replace("\x02", say(name, low) if "\x02" in text else "")
    start = next((s for s in ("%spellout-numbering", "%spellout-cardinal") if s in sets), None)
    return say(start, n).replace("\u00ad", "") if start else None


def _toks(s: str) -> set:
    return {w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP}


def _bare(s: str) -> str:
    return re.sub(r"^(to|a|an|the|be) ", "", re.sub(r"\s*\(.*?\)\s*", " ", s).strip().lower()).strip()


def _cldf(name: str, member: str):
    z = zipfile.ZipFile(CACHE / f"{name}.zip")
    n = next(i for i in z.namelist() if i.endswith("cldf/" + member))
    return csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8"))


def _lists() -> dict:
    """(source letter, language key) -> {english gloss: [words]} from the three word-list databases."""
    out = {}
    for letter, name in (("O", "wold"), ("N", "nel"), ("I", "ids")):
        gloss = {r["ID"]: _bare(re.sub(r"::.*", "", r["Name"])) for r in _cldf(name, "parameters.csv")}
        for r in _cldf(name, "forms.csv"):
            w = (r["Value"] or r["Form"]).strip()
            for x in re.split(r"\s*[;/,]\s*", w):
                if x:
                    out.setdefault((letter, r["Language_ID"]), {}).setdefault(gloss[r["Parameter_ID"]], []).append(x)
    return out


def sheet(iso: str, tables: dict, lists: dict):
    name, codes, wold, nel, ids = SRC[iso]
    ws = core.words()[1] + [{"id": f"d:{n}", "en": e.replace("_", " "), "pos": "num", "sense": "number", "n": n} for n, e in core.NUMBERS.items()]
    want = {a.lower() for w in ws for a in [w["en"]] + SAME.get(w["en"], [])}
    own = collections.defaultdict(list)
    for l in gzip.open(CACHE / f"dict_{iso}.jsonl.gz", "rt", encoding="utf-8"):
        e = json.loads(l)
        for n, g in enumerate(e["g"][:6]):
            for x in {_bare(y) for y in re.split(r"[,;]", re.sub(r"\s*\(.*?\)\s*", " ", g))[:5]} & want:
                own[x].append((n, e, g))
    out = {}
    for w in ws:
        names, pos, c = [w["en"]] + SAME.get(w["en"], []), POS.get(w["pos"]), {}

        def add(word, src, score, **more):
            x = c.setdefault(word, {"w": word, "src": [], "sc": 0})
            if src not in x["src"]:
                x["src"].append(src)
                x["sc"] += score
            elif src == "T" and score > x.get("ts", -99):
                x["sc"] += score - x["ts"]
            if src == "T" and score >= x.get("ts", -99):
                x["ts"] = score
                x.update({k: v for k, v in more.items() if v})
            else:
                x.update({k: v for k, v in more.items() if v and k not in x})
        for k, a in enumerate(names):
            for e in tables.get(a, []):
                if pos and e["pos"] not in pos:
                    continue
                for t in e["tr"]:
                    if (t.get("code") or t.get("lang_code")) in codes:
                        s = 3 + 3 * len(_toks(t.get("sense") or "") & _toks(w["sense"])) - 2 * k - (8 if set(t.get("tags") or []) & WEAK else 0)
                        add(t["word"], "T", s, r=t.get("roman"), sense=(t.get("sense") or "")[:80], tags=t.get("tags"))
            for n, e, g in sorted(own.get(a.lower(), []), key=lambda z: z[0]):
                if pos and e["p"] not in pos:
                    continue
                weak = set(e["t"]) & WEAK
                add(e["w"], "W", (0 if weak else 4) - n * 0.5 - k, gloss=g[:100], ipa=next((s["i"] for s in e["s"]), None),
                    r=next((f["f"] for f in e["f"] if "romanization" in (f["t"] or [])), None), head=e["h"][0] if e["h"] else None,
                    gender=sorted(set(e["t"]) & {"masculine", "feminine", "neuter", "common", "common-gender", "invariable"}))
            for letter, key in (("O", wold), ("N", nel), ("I", ids)):
                for x in lists.get((letter, key), {}).get(a.lower(), []) if key else []:
                    add(x, letter, 3 - k)
        if iso == "cmn":                               # traditional and simplified spelling of one word are one candidate
            from zhconv import convert
            m = {}
            for x in c.values():
                y = m.setdefault(convert(x["w"], "zh-hans"), {**x, "w": convert(x["w"], "zh-hans"), "src": [], "sc": -99})
                y.update({k: v for k, v in x.items() if k not in y})
                y["src"], y["sc"] = sorted({*y["src"], *x["src"]}), max(y["sc"], x["sc"]) + (2 if set(x["src"]) - set(y["src"]) else 0)
            c = m
        if "n" in w and (x := number_word(iso, w["n"])):
            add(x, "C", 5)
        best = sorted(c.values(), key=lambda x: -x["sc"])[:9]
        out[w["id"]] = [{k: v for k, v in x.items() if k not in ("sc", "ts") and v not in (None, [], "")} for x in best]
    (CACHE / "sheets").mkdir(exist_ok=True)
    (CACHE / "sheets" / f"{iso}.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
    OUT.mkdir(parents=True, exist_ok=True)       # in the repository: only the words and the letters of their sources
    small = ",\n".join(json.dumps(k, ensure_ascii=False) + ": " + json.dumps([[x["w"], "".join(x["src"])] for x in v], ensure_ascii=False) for k, v in out.items())
    (OUT / f"{iso}.json").write_text("{\n" + small + "\n}\n", encoding="utf-8")

    def kinds(v):
        by = collections.defaultdict(set)
        for x in v:
            by[norm(x["w"], iso)] |= set(x["src"])
        return max((len(s) for s in by.values()), default=0)
    print(iso, "words with evidence", sum(bool(v) for v in out.values()), "of", len(out), "| one word named by two or more sources", sum(kinds(v) >= 2 for v in out.values()), flush=True)


GRAMBANK = {"amh": "amha1245", "arb": "stan1318", "cat": "stan1289", "cmn": "mand1415", "dan": "dani1285", "fra": "stan1290", "hau": "haus1257", "hin": "hind1269",
            "ind": "indo1316", "pbt": "sout2649", "por": "port1283", "prs": "west2369", "rus": "russ1263", "swe": "swed1254", "swh": "swah1253", "zsm": "stan1306"}


def grammar(out: str):
    """Dari: the sheet of Western Farsi. Not in Grambank: Spanish, Bengali, Urdu, Gujarati, Afrikaans."""
    z = zipfile.ZipFile(CACHE / "grambank.zip")
    table = lambda n: csv.DictReader(io.TextIOWrapper(z.open(next(x for x in z.namelist() if x.endswith(f"/cldf/{n}.csv"))), encoding="utf-8"))
    q, V = {p["ID"]: p["Name"] for p in table("parameters")}, collections.defaultdict(dict)
    codes = {c["ID"]: c["Description"] for c in table("codes")}
    want = {v: k for k, v in GRAMBANK.items()}
    for v in table("values"):
        if v["Language_ID"] in want and v["Value"] not in ("?", ""):
            V[want[v["Language_ID"]]][v["Parameter_ID"]] = codes.get(v["Code_ID"], v["Value"])
    for iso, d in sorted(V.items()):
        (Path(out) / iso).mkdir(parents=True, exist_ok=True)
        (Path(out) / iso / "grammar.txt").write_text("".join(f"{q[k]} {d[k]}\n" for k in sorted(d)), encoding="utf-8")
        print(iso, len(d), "answers")


def main():
    cmd, *langs = sys.argv[1:]
    if cmd == "grammar":
        return grammar(langs[0])
    CACHE.mkdir(parents=True, exist_ok=True)
    if cmd == "fetch":
        if not (CACHE / "wikt_en.jsonl.gz").exists():
            fetch_english()
        fetch_databases()
        for i in langs:
            fetch(i)
        manifest()
    elif cmd == "manifest":
        manifest()
    elif cmd == "sheet":
        tables = collections.defaultdict(list)
        for l in gzip.open(CACHE / "wikt_en.jsonl.gz", "rt", encoding="utf-8"):
            e = json.loads(l)
            tables[e["word"]].append(e)
        lists = _lists()
        for i in langs or NLLB:
            sheet(i, tables, lists)


if __name__ == "__main__":
    main()
