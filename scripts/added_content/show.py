"""Print lessons compactly for the own review. Usage: python3 scripts/added_content/show.py 0414:2 0714:1 ... [--full]
Also: python3 scripts/added_content/show.py --free "term one" "term two"  (is a term already a taught answer or a title word?)"""
from __future__ import annotations
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import term_check as tc  # noqa: E402

def lesson(box):
    f, lv = box.split(":")
    d = json.loads((ROOT / "data/added/lessons" / f"{f}.json").read_text())
    return d["name"], next(l for l in d["lessons"] if l["level"] == int(lv))

def show(box, full=False):
    name, l = lesson(box)
    print(f"=== {box} [{name}] {l['title']} (id {l['id']})")
    print("B0:", l["body"][0]); print("B1:", l["body"][1])
    print("F0:", l["facts"][0]); print("F1:", l["facts"][1])
    print("G:", " | ".join(f"{g['term']} = {g['definition']}" for g in l["glossary"]))
    m = l["mcq"]
    print(f"Q(f{m['fact']}):", m["q"], "=>", m["correct"], "| X:", " / ".join(w["option"] for w in m["wrong"]))
    if full:
        print("WHY:", " / ".join(w["why"] for w in m["wrong"]))
        print("EX:", l["example"]["q"], "|", " ; ".join(l["example"]["steps"]), "=>", l["example"]["a"])
        print("MIS:", l["mistake"]["mistake"], "FIX:", l["mistake"]["fix"])
        print("PIC:", l["picture"]["kind"], l["picture"]["caption"], [(i["icon"], i["label"]) for i in l["picture"]["items"]])
        print("EASY:", l["easy"]); print("DEEP:", l["deep"]); print("SUM:", l["summary"])
        print("OBJ:", l["objectives"]); print("ACT:", l["activity"])

def free(terms):
    rows = json.loads((ROOT / "runs/added/term_index.json").read_text())
    for t in terms:
        k = tc.norm(t)
        hit = [f"{r['field']}:{r['level']}" + ("*" if r.get("source") == "existing" else "") for r in rows if k in r.get("keys", [])]
        print(f"{t!r}: {'FREE' if not hit else 'USED by ' + ', '.join(hit)}")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "--free":
        free(a[1:])
    else:
        full = "--full" in a
        for b in a:
            if b != "--full":
                show(b, full)
