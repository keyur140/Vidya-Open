# Vidya Open: the worksheet from which a writer makes the course texts of one language
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""One file per language: every English text with its note, and for words what the dictionaries offer (see evidence.py).

    python3 scripts/langcourse/worksheet.py OUTDIR hin guj ...
    python3 scripts/langcourse/worksheet.py OUTDIR questions hin      the questions of a course without the solutions, for a blind solver
    python3 scripts/langcourse/worksheet.py OUTDIR explain eng        the explanation texts of one course (key, English, fragments, lesson)
    python3 scripts/langcourse/worksheet.py OUTDIR missing hin        the explanation texts of all courses that are not in bank/hin.txt yet, in parts
                                                                      (-hau: without the course for Hausa, for example while it is being written)"""
import json
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.langcourse import core  # noqa: E402

SHEETS = ROOT / "data" / "_cache" / "langcourse" / "sheets"


def briefs() -> dict:
    keys = ("iso", "name", "variety", "you", "help", "with_words", "other")
    return {c[0]: dict(zip(keys, c)) for c in (core._cells(l) for _, l in core._lines(ROOT / "data" / "langcourse" / "briefs.txt"))}


def main():
    out, *langs = sys.argv[1:]
    if langs[0] == "questions":                                        # for a solver who must not see the solutions
        for iso in langs[1:]:
            Q, L = [], []
            for s in core.lessons(iso)["lessons"]:
                for q in s["practice"]:
                    text = q.get("q") or re.sub(r"\{(\d)\}", lambda m: q["f"][int(m[1])], q["t"])
                    opts = random.Random(f"{iso}{len(Q)}").sample(q["options"], len(q["options"]))
                    Q.append({"no": len(Q) + 1, "lesson": s["id"], "question": text, "answer": q["answer"]})
                    L.append(f"{len(Q)} | {s['title']['t']} | {text}\n" + "\n".join(f"      - {o}" for o in opts))
            (Path(out) / f"questions_{iso}.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
            (Path(out) / f"questions_{iso}.json").write_text(json.dumps(Q, ensure_ascii=False, indent=0), encoding="utf-8")
            print(iso, len(Q), "questions")
        return
    if langs[0] == "missing":                                          # explanations of all courses that one language does not have yet
        from vidya.langcourse.course import bank, key
        size, names = 420, {x.stem for x in core.LESSONS.glob("*.txt")} - {"phrases"} - {x[1:] for x in langs if x[0] == "-"}
        for iso in (x for x in langs[1:] if x[0] != "-"):
            have, X = bank(iso), {}
            for course in sorted(names, key=lambda c: (c != "eng", c)):
                for x in core.lesson_texts(course):
                    if key(x["t"]) not in have and course != iso:
                        X.setdefault(x["t"], []).append((course, x))
            L = []
            for t, uses in X.items():
                show = [(c, f) for c, x in uses for f in x["f"][:1]][:3]
                L.append(f"{key(t)} | {t}" + "".join(f"\n      with ({c}): {' || '.join(f)}" for c, f in show) +
                         f"\n      in: {', '.join(dict.fromkeys(c + ':' + w for c, x in uses for w in x['where']))[:160]}")
            n = max(1, -(-len(L) // size))
            for old in (Path(out) / iso).glob("missing_*.txt"):
                old.unlink()
            (Path(out) / iso).mkdir(parents=True, exist_ok=True)
            for i in range(n):
                (Path(out) / iso / f"missing_{i + 1}.txt").write_text("\n".join(L[i * len(L) // n:(i + 1) * len(L) // n]) + "\n", encoding="utf-8")
            print(iso, len(L), "texts in", n, "parts")
        return
    if langs[0] == "explain":
        from vidya.langcourse.course import key
        for course in langs[1:]:
            L = [f"{key(x['t'])} | {x['t']}" + "".join(f"\n      with: {' || '.join(f)}" for f in x["f"][:3]) + f"\n      in: {', '.join(dict.fromkeys(x['where']))}" for x in core.lesson_texts(course)]
            (Path(out) / f"explain_{course}.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
            print(course, len(core.lesson_texts(course)), "texts")
        return
    for iso in langs:
        ev = json.loads((SHEETS / f"{iso}.json").read_text(encoding="utf-8"))
        old = {}
        p = ROOT / "app" / "data" / "langcourse" / f"{iso}.json"
        if p.exists():
            d = json.loads(p.read_text(encoding="utf-8"))
            old = {f"w:{x['id']}": x["word"] for x in d.get("items", []) if x.get("word")}
            old |= {x["en"]: x["text"] for x in d.get("sentences", []) if x.get("text")}
        b = briefs()[iso]
        L = [f"WORKSHEET {b['name']} ({iso})", *(f"{k}: {v}" for k, v in b.items() if k not in ("iso", "name")), "",
             "Letters after a dictionary word: C number rules of Unicode CLDR, T Wiktionary translation table, W Wiktionary entry of the language, O WOLD, N NorthEuraLex, I IDS; T and W are both the English Wiktionary, the other letters are other sources.",
             "'before' = the word or sentence in the present app (may be wrong).", ""]
        for x in core.core_texts():
            k = x["id"]
            L.append(f"{k} | {x['en']}" + (f" | {x['pos']}" if x.get("pos") else "") + (f" | {x['note']}" if x["note"] else ""))
            if k[0] in "wd":
                for e in ev.get(k[2:] if k[0] == "w" else k, [])[:7]:
                    more = [e.get("r"), "/".join(g[:4] for g in e.get("gender", []) or [t for t in e.get("tags", []) if t in ("masculine", "feminine", "neuter")]), e.get("head"), e.get("gloss") or e.get("sense")]
                    L.append(f"      {e['w']} [{''.join(e['src'])}] " + "; ".join(str(m) for m in more if m)[:170])
            if old.get(k) or k[0] == "s" and old.get(x["en"]):
                L.append(f"      before: {old.get(k) or old.get(x['en'])}")
        q = Path(out) / iso
        q.mkdir(parents=True, exist_ok=True)
        (q / "worksheet.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
        print(iso, len(L), "lines")


if __name__ == "__main__":
    main()
