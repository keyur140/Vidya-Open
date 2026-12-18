"""Plan the single-fact changes that the term rule asks for.

Reads the lessons, the 0.1.0 term list and runs/added/review_findings.json.
A "unit" is one fact of one lesson with all accepted answers of its gap.
Units that share an answer form a cluster. In each cluster one unit keeps the term:
a 0.1.0 lesson; else a unit already chosen by the reading (the other one has a recorded fix);
else the lesson with the term in its title; else the lower level; else the lower field code.
Lessons that are rewritten anyway are left out. Exceptions are read from
data/added/term_exceptions.json ({"key": "reason"}).
Writes runs/added/term_fix_plan.json.
"""
from __future__ import annotations
import json, re, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
import term_check as tc  # noqa: E402

def main() -> dict:
    findings = json.loads((ROOT / "runs/added/review_findings.json").read_text())["findings"]
    exc_path = ROOT / "data/added/term_exceptions.json"
    exceptions = json.loads(exc_path.read_text()) if exc_path.exists() else {}
    rewrite = {k for k, v in findings.items() if v["action"] == "rewrite"}
    planned = {}  # box -> set of fact indexes already to be replaced by a reading decision
    for k, v in findings.items():
        if v.get("mode") == "replace_fact" or (v["action"] == "fix" and re.search(r"fact [01]", v.get("hint", "") + v["reason"])):
            idx = {int(x) for x in re.findall(r"[Ff]act ([01])", v.get("hint", "") or v["reason"])}
            if not idx:
                idx = {int(x) for x in re.findall(r"[Ff]act ([01])", v["reason"])}
            planned[k] = idx
    units = []
    old = json.loads((ROOT / "runs/added/term_index.json").read_text())
    for r in old:
        if r["source"] == "existing":
            for t in r["keys"]:
                units.append({"box": f"{r['field']}:{r['level']}", "src": "e", "fact": None, "keys": {t}, "title": r["title"], "level": r["level"], "field": r["field"]})
    for p in sorted((ROOT / "data/added/lessons").glob("*.json")):
        d = json.loads(p.read_text())
        for l in d["lessons"]:
            box = f"{d['field']}:{l['level']}"
            run = d.get("runs", {}).get(str(l["level"]), "")
            if "hand" in run or "patch" in run:
                planned.pop(box, None)      # the reading decision is already carried out
            elif box in rewrite:
                continue                    # still to be rewritten as a whole
            for i, f in enumerate(l["facts"]):
                m = tc.GAP.search(f)
                keys = {tc.norm(x) for x in m.group(1).split("|")}
                units.append({"box": box, "src": "a", "fact": i, "keys": keys, "title": l["title"], "level": l["level"], "field": d["field"],
                              "mcq_fact": l["mcq"]["fact"], "sentence": f})
    # conflict graph: two units of different lessons that share an answer which is not excepted
    exc = exceptions.get("keys", {})
    def usable(u, k):
        e = exc.get(k)
        return not (e and (e.get("all") or u["box"] in e.get("boxes", [])))
    bykey = defaultdict(list)
    for i, u in enumerate(units):
        for k in u["keys"]:
            if usable(u, k):
                bykey[k].append(i)
    conflicts = defaultdict(dict)
    for k, ids in bykey.items():
        for a_ in ids:
            for b_ in ids:
                if units[a_]["box"] != units[b_]["box"]:
                    conflicts[a_].setdefault(b_, set()).add(k)
    def rank(i):
        u = units[i]
        if u["src"] == "e":
            return (0,)
        is_planned = u["fact"] in planned.get(u["box"], set())
        in_title = any(k in tc.norm(u["title"]) for k in u["keys"])
        return (2 if is_planned else 1, not in_title, u["level"], u["field"], u["fact"])
    kept, plan, clusters = set(), {}, []
    for i in sorted(range(len(units)), key=rank):
        u = units[i]
        if u["src"] == "e":
            kept.add(i); continue
        is_planned = u["fact"] in planned.get(u["box"], set())
        hit = [(j, ks) for j, ks in conflicts.get(i, {}).items() if j in kept]
        if not hit and not is_planned:
            kept.add(i); continue
        if not hit and is_planned:
            continue  # the reading already recorded this change in the findings file
        j, ks = sorted(hit, key=lambda x: rank(x[0]))[0]
        allk = sorted(set().union(*[k for _, k in hit]))
        plan.setdefault(u["box"], {})[str(u["fact"])] = {"repeats": allk, "kept_by": sorted({units[x]["box"] for x, _ in hit}),
            "quiz_on_this_fact": u["mcq_fact"] == u["fact"], "sentence": u["sentence"]}
        clusters.append({"keys": allk, "keeper": units[j]["box"], "change": f"{u['box']}#{u['fact']}"})
    out = {"clusters": sorted(clusters, key=lambda c: c["keys"]), "plan": dict(sorted(plan.items())), "exceptions": exceptions}
    (ROOT / "runs/added/term_fix_plan.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return out

if __name__ == "__main__":
    o = main()
    for c in o["clusters"]:
        print(",".join(c["keys"])[:60], "| keep", c["keeper"], "| change", c["change"])
    n = sum(len(v) for v in o["plan"].values())
    print(len(o["clusters"]), "clusters;", len(o["plan"]), "lessons;", n, "facts to change;", sum(1 for v in o["plan"].values() if len(v) == 2), "lessons with both facts")
