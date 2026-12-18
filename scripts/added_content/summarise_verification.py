# Vidya Open: summary of the 3-source check of the added English lessons (plan rule 6d-5; not part of the confirmatory analysis)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python3 scripts/added_content/summarise_verification.py
Reads runs/verify3_added/fact_verification.json (the 1,226 facts) and planted_verification.json (the seeded sample of planted
false facts) and writes runs/verify3_added/summary.json: facts verified, held and contradicted; lessons whose every fact is
verified (shown to learners) per level and per broad field; planted false facts admitted, with a one-sided 95% upper bound.

Easy words: this counts how many new facts three independent publishers confirmed, how many lessons learners can now see, and
how many deliberately wrong facts slipped through.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.study import stats as st  # noqa: E402

D = ROOT / "runs" / "verify3_added"


def upper95(k: int, n: int) -> float:
    from scipy.stats import beta
    return 1.0 if n == 0 or k >= n else round(float(beta.ppf(0.95, k + 1, n - k)), 4)


def main() -> dict:
    real = json.loads((D / "fact_verification.json").read_text(encoding="utf-8"))
    by_id = {r["fact_id"]: r for r in real}
    lessons = []
    for f in sorted((ROOT / "data" / "added" / "lessons").glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for l in d["lessons"]:
            rs = [by_id.get(f"{d['field']}:{l['level']}#f{k + 1}") for k in range(len(l["facts"]))]
            ok = all(r and r["raw"] == fact and r["status"] == "verified" for r, fact in zip(rs, l["facts"]))
            lessons.append({"field": d["field"], "level": str(l["level"]), "title": l["title"], "verified": ok,
                            "facts_verified": sum(1 for r in rs if r and r["status"] == "verified"), "facts": len(rs)})
    status = Counter(r["status"] for r in real)
    lv, bf = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for l in lessons:
        lv[l["level"]][0] += l["verified"]; lv[l["level"]][1] += 1
        bf[l["field"][:2]][0] += l["verified"]; bf[l["field"][:2]][1] += 1
    nv = sum(r["status"] == "verified" for r in real)
    out = {"facts": {"n": len(real), "verified": nv, "by_status": dict(status),
                     "contradicted": sum(bool(r.get("contradictions")) for r in real),
                     "ci95_verified": list(st.prop(nv, len(real))["ci95"])},
           "lessons": {"n": len(lessons), "verified_all_facts": sum(l["verified"] for l in lessons),
                       "facts_per_lesson_verified": dict(sorted(Counter(l["facts_verified"] for l in lessons).items())),
                       "by_level": {k: {"verified": v[0], "n": v[1]} for k, v in sorted(lv.items())},
                       "by_broad_field": {k: {"verified": v[0], "n": v[1]} for k, v in sorted(bf.items())},
                       "verified_titles": sorted(f"{l['field']}:{l['level']} {l['title']}" for l in lessons if l["verified"])}}
    p = D / "planted_verification.json"
    if p.exists():
        pl = json.loads(p.read_text(encoding="utf-8"))
        adm = [r for r in pl if r["status"] == "verified"]
        kinds = defaultdict(lambda: [0, 0])
        for r in pl:
            kinds[r.get("planted_kind", "?")][0] += r["status"] == "verified"; kinds[r.get("planted_kind", "?")][1] += 1
        out["planted"] = {"n": len(pl), "admitted": len(adm), "upper95_admission": upper95(len(adm), len(pl)),
                          "admitted_facts": [{"fact_id": r["fact_id"], "raw": r["raw"], "kind": r.get("planted_kind")} for r in adm],
                          "by_kind": {k: {"admitted": v[0], "n": v[1]} for k, v in sorted(kinds.items())}}
    (D / "summary.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    o = main()
    print(json.dumps({"facts": o["facts"], "lessons": {k: v for k, v in o["lessons"].items() if k != "verified_titles"},
                      "planted": {k: v for k, v in o.get("planted", {}).items() if k != "admitted_facts"}}, indent=1))
