# Vidya Open: blind audits of the language courses
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""An auditor who knows nothing about how the texts were made reads them in random order and reports every mistake.
Some texts get a planted mistake (the text of a neighbour, one wrong word in a sentence, a wrong gender or plural), so that we can measure how much
an auditor finds.
A language passes with 0 serious mistakes in the texts that were not planted and at least 80 % of the planted ones found.
A text with a planted mistake is not seen in its real form in that audit; "unread" lists such texts, and a mini audit then shows them as they are.
What the auditors read and answered is kept in runs/langcourse/audit/raw/<seed>-<iso>/: part_*.txt, key.json (which texts had a planted mistake), verdicts_*.json.

    python3 scripts/langcourse/audit.py build 9001 hin [ids.txt]     # writes data/_cache/langcourse/audit/9001-hin/part_*.txt and the key
    python3 scripts/langcourse/audit.py mini 9401 hin w:food:rice ... # texts that changed after their audit, among other texts of the language
    python3 scripts/langcourse/audit.py lessons 9101 hin              # the lessons of a course, in their order (mini: the lines like often:question4)
    python3 scripts/langcourse/audit.py bank 9201 hin                 # the explanations of all lessons in one language
    python3 scripts/langcourse/audit.py score 9001 hin                # reads verdicts_*.json, writes runs/langcourse/audit/9001-hin.json
    python3 scripts/langcourse/audit.py unread hin                    # texts that no auditor has read as they are now"""
import json
import random
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.langcourse import core  # noqa: E402

WORK = ROOT / "data" / "_cache" / "langcourse" / "audit"
KEYS = WORK / "keys"                                   # an auditor gets the folder of the texts and never this one
RUN = ROOT / "runs" / "langcourse" / "audit"
RAW = RUN / "raw"
LINE = re.compile(r"[a-z0-9]{2,}:(title|text\d+|row\d+|example\d+|mistake\d+|question\d+)")
PLANT = 14                                             # planted mistakes per part


def show(k, en, x):
    more = [f"{n}={'; '.join(v) if isinstance(v, list) else v}" for n, v in x.items() if n not in ("t", "alt")]
    more += [f"{a}{'' if p == 't' else '.' + p}={v}" for a, d in (x.get("alt") or {}).items() for p, v in d.items()]
    return " | ".join([en["en"] + (f" ({en['pos']}: {en['note']})" if en.get("pos") else f" ({en['note']})" if en["note"] else ""), x["t"], *more])


def mini(seed: int, iso: str, changed: list):
    """changed: ids of course texts, or keys of explanations. The changed texts stand among 30 other texts of the same part, so the reader cannot tell which ones are meant; no changed text gets a planted mistake."""
    if all(re.fullmatch("[0-9a-f]{10}", c) for c in changed):               # explanations
        return bank_audit(seed, iso, None, set(changed))
    if all(LINE.fullmatch(c) for c in changed):                             # lines of lessons: the whole lessons are read again
        return lessons(seed, iso, {c.split(":")[0] for c in changed}, set(changed))
    ids = [x["id"] for x in core.core_texts() if x["id"] in core.translation(iso)["texts"]]
    if set(changed) - set(ids):
        raise SystemExit(f"no such text: {sorted(set(changed) - set(ids))}")
    rng, only = random.Random(seed), set(changed)
    for kinds in ("uwdnx", "st"):
        if any(c[0] in kinds for c in changed):
            only |= set(rng.sample([i for i in ids if i[0] in kinds and i not in only], 30))
    build(seed, iso, only, set(changed))


def build(seed: int, iso: str, only=None, clean=frozenset()):
    rng = random.Random(seed)
    T = core.translation(iso)["texts"]
    want = {x["id"]: x for x in core.core_texts()}
    ids = [k for k in want if k in T and (only is None or k in only)]
    parts = {"words": [k for k in ids if k[0] in "uwdnx"], "sentences": [k for k in ids if k[0] in "st"]}
    out, key = WORK / f"{seed}-{iso}", {"seed": seed, "language": iso, "items": {}, "planted": {}}
    out.mkdir(parents=True, exist_ok=True)
    for name, L in parts.items():
        if not L:
            continue
        L = L[:]
        rng.shuffle(L)
        group = lambda k: k.rsplit(":", 1)[0] if k[0] != "w" else ":".join(k.split(":")[:2])
        plant, used, W = {}, set(), {w["id"]: w for w in core.words()[1]}
        for k in rng.sample(L, len(L)):
            if len(plant) >= (PLANT if len(L) > 100 else max(4, len(L) // 12)):
                break
            if k[0] not in "wdst" or k in clean:
                continue
            x, made = T[k], []
            same = [j for j in ids if j != k and group(j) == group(k) and T[j]["t"] != x["t"] and j[0] == k[0] and j not in used]
            if same and len(plant) % 3 == 0:                                # the whole text of a neighbour
                j = rng.choice(same)
                made.append(({**T[j]}, f"text of {j}"))
                used.add(j)
            elif k[0] in "st":                                              # one word of the sentence is another word of the same topic
                for w in rng.sample(list(W), len(W)):
                    t = T.get("w:" + w, {}).get("t", "")
                    if len(t) < (2 if iso == "cmn" else 3) or W[w]["pos"] not in ("noun", "adj", "verb", "num"):
                        continue
                    hit = re.search(re.escape(t) if iso == "cmn" else rf"(?<!\w){re.escape(t)}(?!\w)", x["t"])
                    other = [v for v in W if v != w and W[v]["unit"] == W[w]["unit"] and W[v]["pos"] == W[w]["pos"] and T.get("w:" + v) and T["w:" + v]["t"] != t]
                    if hit and other:
                        v = rng.choice(other)
                        y = {**x, "t": x["t"][:hit.start()] + T["w:" + v]["t"] + x["t"][hit.end():]}
                        y.pop("alt", None)
                        if y.get("r") and T["w:" + w].get("r") and T["w:" + w]["r"] in y["r"]:
                            y["r"] = y["r"].replace(T["w:" + w]["r"], T["w:" + v].get("r", ""), 1)
                        made.append((y, f"{w} -> {v}"))
                        break
            elif x.get("g") in ("m", "f", "n", "en", "ett", "et") and len(plant) % 3 == 1:       # the wrong gender
                made.append(({**x, "g": {"m": "f", "f": "m", "n": "m", "en": "ett" if iso == "swe" else "et", "ett": "en", "et": "en"}[x["g"]]}, "wrong gender"))
            elif x.get("pl"):                                               # the plural of another word
                j = [j for j in same if T[j].get("pl") and T[j]["pl"] != x["pl"]]
                if j:
                    j = rng.choice(j)
                    y = {**x, "pl": T[j]["pl"]}
                    if x.get("pl.r"):
                        y["pl.r"] = T[j].get("pl.r", "")
                    made.append((y, f"plural of {j}"))
            elif same:
                j = rng.choice(same)
                made.append(({**T[j]}, f"text of {j}"))
                used.add(j)
            if made:
                plant[k] = made[0]
        lines, about = [], {k: [x for i, x in want.items() if i == k or i.startswith(k + ":")] for k in sorted({":".join(i.split(":")[:2]) for i in L if i[0] == "t"})}
        for head, *rest in about.values() if clean else ():                 # single lines of a text: who speaks to whom, and the whole text in English
            lines.append(f"## ABOUT THE TEXT «{head['en']}»: {head['note']} The whole text in English: " + " / ".join(x["en"] for x in rest))
        for n, k in enumerate(L, 1):
            no = f"{name[0].upper()}{n}"
            key["items"][no] = k
            if k in plant:
                key["planted"][no] = plant[k][1]
            lines.append(f"{no} | " + show(k, want[k], plant[k][0] if k in plant else T[k]))
        (out / f"part_{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    KEYS.mkdir(exist_ok=True)
    (KEYS / f"{seed}-{iso}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out, {p: len(v) for p, v in parts.items()}, "planted", len(key["planted"]))


def write(seed: int, iso: str, kind: str, parts: dict, plants: dict):
    """parts: {name: [(id, line)]}; plants: {id: (line with a mistake, what was changed)}, already chosen."""
    out, key = WORK / f"{seed}-{iso}", {"seed": seed, "language": iso, "kind": kind, "items": {}, "planted": {}}
    out.mkdir(parents=True, exist_ok=True)
    for name, L in parts.items():
        lines = []
        for n, (i, line) in enumerate(L, 1):
            no = f"{name[0].upper()}{n}"
            key["items"][no] = i
            if i in plants:
                key["planted"][no] = plants[i][1]
                line = plants[i][0]
            lines.append(line if line.startswith("##") else f"{no} | {line}")
        (out / f"part_{name}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    KEYS.mkdir(exist_ok=True)
    (KEYS / f"{seed}-{iso}.json").write_text(json.dumps(key, ensure_ascii=False, indent=1), encoding="utf-8")
    print(out, {p: len(v) for p, v in parts.items()}, "planted", len(key["planted"]))


def fill(t, f):                                         # as the app shows it: no second full stop after a sentence, no mark "[?]" (it tells the app to leave out the reading help)
    f = [x.replace(" [?]", "") for x in f or []]
    return re.sub(r"\{(\d)\}([.。।።۔]?)", lambda m: "«" + (x := f[int(m[1])]) + "»" + ("" if re.search(r"[.!?。！？।።۔؟]$", re.sub(r"\s*\[[^\]]*\]$", "", x)) else m[2]), t)


def lessons(seed: int, iso: str, only=None, clean=frozenset()):
    rng, d = random.Random(seed), core.lessons(iso)["lessons"]
    en = {x["id"]: x["en"] for x in core.core_texts()}
    T = {k: v["t"] for k, v in core.translation(iso)["texts"].items()} if iso != "eng" else en
    L, can = [], {}
    for s in d:
        if only and s["id"] not in only:
            continue
        L.append((f"{s['id']}:title", f"## LESSON {fill(s['title']['t'], s['title'].get('f'))} ({s['level']}). GOAL: {fill(s['goal']['t'], s['goal'].get('f'))}"))
        rows = 0
        for b in s["body"]:
            if b["k"] != "table":
                L.append((f"{s['id']}:text{len(L)}", "EXPLANATION: " + fill(b["t"], b.get("f"))))
                continue
            say = lambda r: "TABLE ROW: " + " | ".join(f"{h.lstrip('~') or '-'}: " + (en["w:" + c[1:]] if c.startswith("=") else c.lstrip("~")) for h, c in zip(b["head"], r))
            for r in b["rows"]:
                rows += 1
                i = f"{s['id']}:row{rows}"
                L.append((i, say(r)))
                col = [c for c in range(1, len(r)) if r[c] and any(q[c] and q[c] != r[c] for q in b["rows"])]
                if col:
                    c = rng.choice(col)
                    other = rng.choice([q[c] for q in b["rows"] if q[c] and q[c] != r[c]])
                    can.setdefault("row", []).append((i, say([*r[:c], other, *r[c + 1:]]), f"cell {c + 1} of another row"))
        ex = [(T.get("s:" + e["ref"], "?"), en["s:" + e["ref"]] if iso != "eng" else "") if "ref" in e else (e["text"], e.get("en", "")) for e in s["examples"]]
        for n, (a, m) in enumerate(ex, 1):
            i = f"{s['id']}:example{n}"
            L.append((i, f"EXAMPLE: {a}" + (f" = {m}" if m else "")))
            if len(ex) > 1 and m:
                can.setdefault("example", []).append((i, f"EXAMPLE: {a} = {rng.choice([v for k, (_, v) in enumerate(ex, 1) if k != n])}", "meaning of another example"))
        for n, m in enumerate(s["mistakes"], 1):
            i = f"{s['id']}:mistake{n}"
            say = lambda a, b: f"TYPICAL MISTAKE: wrong: {a} / right: {b} / why: {fill(m['t'], m.get('f'))}"
            L.append((i, say(m["wrong"], m["right"])))
            can.setdefault("mistake", []).append((i, say(m["right"], m["wrong"]), "wrong and right exchanged"))
        for n, q in enumerate(s["practice"], 1):
            i = f"{s['id']}:question{n}"
            opts = rng.sample(q["options"], len(q["options"]))
            say = lambda a: f"QUESTION: {q.get('q') or fill(q['t'], q.get('f'))} ANSWERS: " + " / ".join(opts) + f" MARKED AS RIGHT: {a}"
            L.append((i, say(q["answer"])))
            can.setdefault("question", []).append((i, say(rng.choice([o for o in q["options"] if o != q["answer"]])), "wrong answer marked"))
    plants, can = {}, {k: [x for x in v if x[0] not in clean] for k, v in can.items()}
    if seed is None:
        return L
    for kind, n in (("row", 4), ("example", 3), ("mistake", 2), ("question", 7)):
        for i, line, what in rng.sample(can.get(kind, []), min(n if not only else 1, len(can.get(kind, [])))):
            plants[i] = (line, what)
    write(seed, iso, "lessons", {"lessons": L}, plants)


def content(t):                                         # "With {0} we say {1}" and "With {0} we use {1}" mean the same, so one is no mistake for the other (audit 9213)
    small = "a an the we you it is are be do does use say write put need with for in on at to of and or here there often usually sometimes can also word words after before when as it".split()
    return {w for w in re.findall(r"[a-z]+", t.lower()) if w not in small}


def bank_audit(seed: int, iso: str, only=None, clean=frozenset()):
    from vidya.langcourse.course import bank, key
    from vidya.translate import chrf
    rng, B, L, seen, X = random.Random(seed), bank(iso), [], set(), {}
    for p in sorted(core.LESSONS.glob("*.txt"), key=lambda p: (p.stem != "eng", p.stem)):
        for x in core.lesson_texts(p.stem) if p.stem != "phrases" else []:
            k = key(x["t"])
            if k in B and k not in seen and (only is None or k in only):
                seen.add(k)
                X[k] = x
                f = (x["f"] or [[]])[0]
                L.append((k, f"{fill(x['t'], f)} => {fill(B[k], f)}"))
    if seed is None:
        return L
    if clean:                                                               # a mini audit: 30 other texts around the changed ones
        around = set(rng.sample([k for k in X if k not in clean], 30)) | set(clean)
        L, X = [x for x in L if x[0] in around], {k: x for k, x in X.items() if k in around}
    plants, ks = {}, [k for k in X if len(X[k]["t"].split()) > 3 and k not in clean]
    n = max(1, round(len(L) / 520))                                         # one reader per part; every part has its own planted mistakes
    for k in rng.sample(ks, min(len(ks), 200 if n < 3 else len(ks))):
        if len(plants) >= (PLANT * max(2, n) if len(L) > 300 else max(4, len(L) // 12)):
            break
        slots = lambda t: sorted(set(re.findall(r"\{\d\}", t)))
        near = [j for j in ks if j != k and B[j] != B[k] and slots(X[j]["t"]) == slots(X[k]["t"]) and len(content(X[j]["t"]) ^ content(X[k]["t"])) > 1]
        if near:
            j = max(near, key=lambda j: chrf(X[j]["t"], X[k]["t"]))
            f = (X[k]["f"] or [[]])[0]
            plants[k] = (f"{fill(X[k]['t'], f)} => {fill(B[j], f)}", f"translation of: {X[j]['t']}")
    write(seed, iso, "bank", {f"{'abcdefghijklmnop'[i]}_explanations": L[i * len(L) // n:(i + 1) * len(L) // n] for i in range(n)}, plants)


def score(seed: int, iso: str):
    """The auditor's answers are lists of {no, severity, problem, fix}, only for texts with a problem (verdicts_*.json in the folder of the audit)."""
    name = f"{seed}-{iso}"
    if (KEYS / f"{name}.json").exists():                                    # after the audit everything goes into the repository
        (RAW / name).mkdir(parents=True, exist_ok=True)
        shutil.copyfile(KEYS / f"{name}.json", RAW / name / "key.json")
        for f in [*(WORK / name).glob("part_*.txt"), *(WORK / name).glob("verdicts_*.json")]:
            shutil.copyfile(f, RAW / name / f.name)
    key = json.loads((RAW / name / "key.json").read_text(encoding="utf-8"))
    files, parts = sorted((RAW / name).glob("verdicts_*.json")), list((RAW / name).glob("part_*.txt"))
    assert files and len(files) == len(parts), (len(files), "of", len(parts), "parts have verdicts")
    V = {}
    for v in (v for f in files for v in json.loads(f.read_text(encoding="utf-8"))):
        assert v["severity"] in ("serious", "minor") and v["no"] in key["items"], v
        if v["no"] not in V or v["severity"] == "serious" and V[v["no"]]["severity"] == "minor":      # two remarks about one text: the worse one counts
            V[v["no"]] = v
    assert key["planted"], "an audit without a planted mistake says nothing about the auditor"
    real = [{**v, "id": key["items"][n]} for n, v in V.items() if n not in key["planted"]]
    found = [n for n in key["planted"] if n in V]
    r = {"seed": seed, "language": iso, "kind": key.get("kind", "core"), "texts": len(key["items"]), "planted": len(key["planted"]), "planted_found": len(found),
         "planted_missed": [key["items"][n] for n in key["planted"] if n not in V],
         "serious": [x for x in real if x["severity"] == "serious"], "minor": [x for x in real if x["severity"] != "serious"]}
    r["passed"] = not r["serious"] and r["planted_found"] >= 0.8 * r["planted"]
    (RUN / f"{name}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(iso, seed, "serious", len(r["serious"]), "minor", len(r["minor"]), "planted found", r["planted_found"], "of", r["planted"], "passed", r["passed"])
    for x in r["serious"] + r["minor"]:
        print("  ", x["severity"], x["id"], "|", x["problem"], "| FIX:", x.get("fix"))
    return r


def unread(iso: str) -> dict:
    """{"core" | "bank" | "lessons": ids of the texts that no auditor has read as they are now}. Texts that failed their audit and were corrected
    count as read only when a later audit has shown them again."""
    read = set()
    flat = lambda line: re.sub(r"ANSWERS: (.*?) MARKED", lambda m: "ANSWERS: " + " / ".join(sorted(m[1].split(" / "))) + " MARKED", line.replace(" [?]", ""))       # the answers of a question stand in random order
    for d in RAW.glob(f"*-{iso}"):
        key = json.loads((d / "key.json").read_text(encoding="utf-8"))
        for p in d.glob("part_*.txt"):
            read |= {flat(x[1]) for l in p.read_text(encoding="utf-8").splitlines() if (x := l.split(" | ", 1))[0] not in key["planted"] and len(x) > 1}
    out = {"core": [], "bank": [], "lessons": []}
    if iso != "eng":
        T, want = core.translation(iso)["texts"], {x["id"]: x for x in core.core_texts()}
        out["core"] = [k for k in want if k in T and show(k, want[k], T[k]) not in read]
        out["bank"] = [k for k, line in bank_audit(None, iso) if line not in read]
    if (core.LESSONS / f"{iso}.txt").exists():
        out["lessons"] = [k for k, line in lessons(None, iso) if not line.startswith("##") and flat(line) not in read]
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "build":
        build(int(a[1]), a[2], set(Path(a[3]).read_text(encoding="utf-8").split()) if len(a) > 3 else None)
    elif a[0] == "mini":
        mini(int(a[1]), a[2], a[3:])
    elif a[0] == "unread":
        for i in a[1:]:
            print(i, json.dumps(unread(i), ensure_ascii=False))
    elif a[0] in ("lessons", "bank"):
        {"lessons": lessons, "bank": bank_audit}[a[0]](int(a[1]), a[2], set(Path(a[3]).read_text(encoding="utf-8").split()) if len(a) > 3 else None)
    else:
        score(int(a[1]), a[2])
