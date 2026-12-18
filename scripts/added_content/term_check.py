"""Repetition check over the added lessons (and the 0.1.0 lessons).

Compares EVERY accepted answer of every taught gap (not only the first one),
and also whole sentences (facts, example questions, mistakes, quiz questions).

Reports, by the fixed rewrite rule of the own review:
  A  same level, two lessons teach the same term
  B  same field, adjacent levels, same term
  C  identical sentence in two lessons (fact, example question, mistake, quiz question)
  D  same title in two boxes

Usage: python3 scripts/added_content/term_check.py [--levels 6,7,8]
Writes runs/added/term_index.json and runs/added/term_check.json
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GAP = re.compile(r"\[\[(.+?)\]\]")


def norm(t: str) -> str:
    t = t.lower().strip()
    t = re.sub(r"[^a-z0-9%° ]+", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > 4 and t.endswith("s") and not t.endswith("ss"):
        t = t[:-1]
    return t


def sent(s: str) -> str:
    s = GAP.sub(lambda m: m.group(1).split("|")[0], s)
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def load() -> list[dict]:
    rows = []
    old = ROOT / "runs/added/term_index.json"
    if old.exists():
        for r in json.loads(old.read_text()):
            if r.get("source") == "existing":
                r = dict(r)
                r["keys"] = sorted({norm(t) for t in r.get("terms", [])})
                rows.append(r)
    for p in sorted((ROOT / "data/added/lessons").glob("*.json")):
        d = json.loads(p.read_text())
        for l in d["lessons"]:
            alts, firsts = set(), []
            for f in l["facts"]:
                m = GAP.search(f)
                if m:
                    parts = m.group(1).split("|")
                    firsts.append(parts[0])
                    alts.update(norm(x) for x in parts)
            rows.append({
                "source": "added", "field": d["field"], "level": l["level"], "id": l["id"],
                "title": l["title"], "terms": firsts, "keys": sorted(alts),
                "glossary": [g["term"] for g in l["glossary"]],
                "sentences": {
                    "fact0": sent(l["facts"][0]), "fact1": sent(l["facts"][1]),
                    "example": sent(l["example"]["q"]), "mistake": sent(l["mistake"]["mistake"]),
                    "quiz": sent(l["mcq"]["q"]),
                },
            })
    return rows


def main(argv: list[str]) -> dict:
    levels = None
    if "--levels" in argv:
        levels = {int(x) for x in argv[argv.index("--levels") + 1].split(",")}
    rows = load()
    box = lambda r: f"{r['field']}:{r['level']}"
    by_key = defaultdict(list)
    for r in rows:
        for k in r["keys"]:
            by_key[k].append(r)
    A, B = [], []
    for k, rs in sorted(by_key.items()):
        for i, a in enumerate(rs):
            for b in rs[i + 1:]:
                if a["source"] == b["source"] == "existing":
                    continue
                if a["level"] == b["level"] and a["field"] != b["field"]:
                    A.append([k, box(a), a["title"], box(b), b["title"]])
                if a["field"] == b["field"] and abs(a["level"] - b["level"]) == 1:
                    B.append([k, box(a), a["title"], box(b), b["title"]])
    C = []
    seen = defaultdict(list)
    for r in rows:
        for name, s in r.get("sentences", {}).items():
            if len(s) > 25:
                seen[s].append((box(r), name))
    for s, where in seen.items():
        if len({w[0] for w in where}) > 1:
            C.append([s, where])
    D = []
    titles = defaultdict(list)
    for r in rows:
        titles[r["title"].lower().strip()].append(box(r) + ("" if r["source"] == "added" else " (0.1.0)"))
    for t, bs in titles.items():
        if len(bs) > 1:
            D.append([t, bs])

    def keep(item_boxes):
        if levels is None:
            return True
        return any(int(b.split(":")[1].split(" ")[0]) in levels for b in item_boxes)

    out = {
        "A_same_level_same_term": [x for x in A if keep([x[1], x[3]])],
        "B_same_field_adjacent_level_same_term": [x for x in B if keep([x[1], x[3]])],
        "C_identical_sentence": [x for x in C if keep([w[0] for w in x[1]])],
        "D_same_title": [x for x in D if keep(x[1])],
    }
    (ROOT / "runs/added/term_index.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1))
    (ROOT / "runs/added/term_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    o = main(sys.argv[1:])
    for k, v in o.items():
        print(f"== {k}: {len(v)}")
        for x in v:
            print("  ", x)
