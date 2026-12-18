# Vidya Open: lessons added after the registration freeze (one starter lesson for every empty field x level box)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
# Content licence: CC BY-SA 4.0.
"""Builds the "added" packs: packs/plusNN-en.json, one per ISCED-F broad field, from data/added/lessons/<field>.json.

Rules for content added after the freeze (registered plan, section 6d-5; decision D45):
  * the frozen packs of version 0.1.0 are not touched: added lessons live in packs of their own;
  * the frozen fact check is applied unchanged: a lesson is shown to learners only when every fact has 3 independent
    publisher families, or a named expert approved it; until then its status is "held" (reviewers can read it);
  * every addition is logged with its date and fingerprint (data/added/additions.json, DECISIONS.md);
  * results on added content are reported separately and are never pooled with the confirmatory run.
The lesson drafts were written by an AI model (see data/added/additions.json) under the project lead's direction.
The exercises are derived exactly as in vidya/subjects/build_packs.py."""
from __future__ import annotations

import json
import random
import re
import zlib
from pathlib import Path

from .. import AUTHOR, MASTER_SEED, standard
from ..apply_verification import lesson_fingerprint
from ..provenance import ROOT, canonical_json, sha256_bytes, write_json
from .build_packs import GAP, _answer_in_fact, _applies, clean, gap_item
from .pictures import _svg, arrow, txt
from .starters import _icon

ADDED_VERSION = "0.2.0"
ADDED_DIR = ROOT / "data" / "added" / "lessons"
AGES = {0: "3-5", 1: "6-11", 2: "11-14", 3: "14-18", 4: "16+", 5: "18+", 6: "18+", 7: "21+", 8: "23+"}
BROAD = {"00": "Basic skills and personal development", "01": "Education", "02": "Arts and humanities",
         "03": "Social sciences, journalism and information", "04": "Business, administration and law",
         "05": "Natural sciences, mathematics and statistics", "06": "Information and communication technologies",
         "07": "Engineering, manufacturing and construction", "08": "Agriculture, forestry, fisheries and veterinary",
         "09": "Health and welfare", "10": "Services"}


def pack_id(field: str) -> str:
    return f"plus{field[:2]}"


def flow_svg(kind: str, items: list[dict], caption: str) -> str:
    """The same three-card picture as vidya/subjects/starters.py::flow_picture."""
    body = ""
    for i, it in enumerate(items):
        x = 6 + i * 112
        body += f'<rect x="{x}" y="8" width="100" height="98" rx="12" fill="#f4f7fc" stroke="#c9d3e6" stroke-width="1.5"/>'
        body += f'<g transform="translate({x + 24},16) scale(1.3)">{_icon(it["icon"])}</g>'
        body += txt(x + 50, 94, it["label"], 11, "#17202e", bold=True)
        if kind == "flow" and i < len(items) - 1:
            body += arrow(x + 101, 57, x + 111, 57)
    return _svg(336, 114, body, caption)


def load() -> list[dict]:
    """All added lessons, each with its field, in field then level order."""
    out = []
    for f in sorted(ADDED_DIR.glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        for l in d["lessons"]:
            out.append({**l, "field": d["field"]})
    return sorted(out, key=lambda l: (l["field"], l["level"]))


def _skill(l: dict, pack_lessons: list[dict], all_terms: list[tuple[str, str]], rng: random.Random) -> dict:
    items = []
    for k, f in enumerate(l["facts"]):
        g = gap_item(l["id"], k, f)
        if g:
            items.append(g)
    m = l["mcq"]
    opts = [m["correct"]] + [w["option"] for w in m["wrong"]]
    rng.shuffle(opts)
    items.append({"id": f"{l['id']}-m1", "prompt": m["q"], "answer": m["correct"], "type": "choice", "choices": opts,
                  "why": {w["option"]: w["why"] for w in m["wrong"]}, "fact": m["fact"]})
    gl = [(g["term"], g["definition"]) for g in l["glossary"]]
    for j, (term, d) in enumerate(gl):
        items.append({"id": f"{l['id']}-w{j + 1}", "prompt": f"Which word means: “{d}”", "answer": term, "type": "text", "alts": [],
                      "glossary": True, "hint": "Look at the picture glossary."})
        near = [(t, dd) for t, dd in gl if t != term]
        same = [(g["term"], g["definition"]) for ll in pack_lessons if ll is not l for g in ll["glossary"] if g["term"] != term]
        far = [(t, dd) for t, dd in all_terms if t != term]
        distract: list[tuple[str, str]] = []
        for pool in (near, same, far):
            pool = [p for p in dict.fromkeys(pool) if p[1] != d and p[0] not in {x[0] for x in distract} and p[1] not in {x[1] for x in distract}]
            rng.shuffle(pool)
            distract += pool[:3 - len(distract)]
            if len(distract) == 3:
                break
        opts = [d] + [dd for _, dd in distract]
        rng.shuffle(opts)
        items.append({"id": f"{l['id']}-d{j + 1}", "prompt": f"What does “{term}” mean?", "answer": d, "type": "choice", "choices": opts,
                      "why": {dd: f"That is the meaning of “{t}”." for t, dd in distract}, "glossary": True})
    s = {"id": l["id"], "title": l["title"], "level": l["level"], "ages": AGES[l["level"]], "field": l["field"], "prereq": [],
         "body": l["body"], "easy": l["easy"], "deep": l["deep"], "story": None, "activity": l["activity"],
         "example": {"q": l["example"]["q"], "steps": l["example"]["steps"], "a": l["example"]["a"]},
         "facts": [clean(f) for f in l["facts"]], "glossary": [{"term": t, "definition": d} for t, d in gl],
         "visual": flow_svg(l["picture"]["kind"], l["picture"]["items"], l["picture"]["caption"]), "items": items,
         "verification": {"status": "held", "n_facts": len(l["facts"]), "n_verified": 0, "n_min_publishers": 0,
                          "independence_rule": "3 publisher families (strict, D14)", "checked_utc": None,
                          "note": "Added after the registration freeze (plan 6d-5). Not yet through the 3-source check."},
         "objectives": l["objectives"], "mistakes": [{"mistake": l["mistake"]["mistake"], "fix": l["mistake"]["fix"]}], "summary": l["summary"],
         "added": {"version": ADDED_VERSION}}
    return s


def gates(lessons: list[dict], skills: list[dict]) -> dict:
    return {"every_lesson_has_picture": all(s["visual"] for s in skills),
            "every_lesson_has_easy_and_deep": all(s["easy"] and s["deep"] for s in skills),
            "every_fact_has_gap": all(GAP.search(f) for l in lessons for f in l["facts"]),
            "every_wrong_option_explained": all(len(l["mcq"]["wrong"]) == 3 and all(w["why"] for w in l["mcq"]["wrong"]) for l in lessons),
            "mcq_grounded_in_fact": all(_answer_in_fact(l["mcq"]["correct"], clean(l["facts"][l["mcq"]["fact"]]))
                                        or _applies(l["mcq"]["q"], [(w["option"], w["why"]) for w in l["mcq"]["wrong"]], l["facts"][l["mcq"]["fact"]])
                                        for l in lessons),
            "every_lesson_meets_the_lesson_standard": all(not standard.check(s) for s in skills),
            "ids_unique": len({s["id"] for s in skills}) == len(skills)}


VERIFY_FILE = ROOT / "runs" / "verify3_added" / "fact_verification.json"


def attach_verification(lessons: list[dict], skills: list[dict], path: Path = VERIFY_FILE) -> None:
    """Same rule as apply_verification.apply(): a lesson is "verified" only when every fact is verified by 3 publisher families
    (strict, D14) and none contradicts it. A result counts only if its fact text equals the lesson's current fact (no stale results)."""
    if not path.exists():
        return
    import json as _json
    res = {r["fact_id"]: r for r in _json.loads(path.read_text(encoding="utf-8")) if not r["planted_false"]}
    for l, s in zip(lessons, skills):
        rows = []
        for k, f in enumerate(l["facts"]):
            r = res.get(f"{l['field']}:{l['level']}#f{k + 1}")
            rows.append(r if r and r["raw"] == f else None)
        ok = all(r and r["status"] == "verified" for r in rows)
        s["verification"] = {
            "status": "verified" if ok else "held", "n_facts": len(rows),
            "n_verified": sum(1 for r in rows if r and r["status"] == "verified"),
            "n_min_publishers": min((r["n_publishers"] for r in rows if r), default=0),
            "independence_rule": "3 publisher families (strict, D14)",
            "checked_utc": max((r["checked_utc"] for r in rows if r), default=None),
            "recheck": {"mode": "continuous", "safety_net_max_age_days": 30},
            "note": "Added after the registration freeze (plan 6d-5); checked with the frozen verifier, reported apart from the confirmatory run.",
            "facts": [{"fact": r["fact"], "status": r["status"], "publishers": r["publishers_supporting"],
                       "evidence": [{"publisher": e["publisher"], "url": e["url"], "sentence_sha256": e["window_sha256"]} for e in r["supports"]]}
                      for r in rows if r]}


def build(seed: int = MASTER_SEED, out_dir=None, provenance: dict | None = None) -> dict:
    out_dir = Path(out_dir) if out_dir else ROOT / "packs"
    lessons = load()
    all_terms = list(dict.fromkeys((g["term"], g["definition"]) for l in lessons for g in l["glossary"]))
    out, log = {}, []
    for bc in sorted({l["field"][:2] for l in lessons}):
        sid = f"plus{bc}"
        mine = [l for l in lessons if l["field"][:2] == bc]
        rng = random.Random(seed ^ zlib.crc32(sid.encode()))
        skills = [_skill(l, mine, all_terms, rng) for l in mine]
        attach_verification(mine, skills)
        facts = [{"id": f"{l['id']}#f{k + 1}", "skill": l["id"], "text": clean(f)} for l in mine for k, f in enumerate(l["facts"])]
        g = gates(mine, skills)
        if not all(g.values()):
            raise SystemExit(f"{sid}: gates failed {g}")
        content = {"skills": skills, "facts": facts}
        pack = {"format": "vidya-pack/1", "id": f"{sid}-en", "title": f"More levels: {BROAD[bc]}", "language": "eng", "direction": "ltr",
                "isced_fields": sorted({l["field"] for l in mine}), "isced_levels": sorted({s["level"] for s in skills}),
                "version": ADDED_VERSION, "licence": "CC BY-SA 4.0", "author": AUTHOR, "requires_verification": True,
                "added_after_freeze": {"rule": "registered plan section 6d-5 (D45): reported separately, never pooled with the confirmatory run",
                                       **(provenance or {})},
                "stats": {"skills": len(skills), "items": sum(len(s["items"]) for s in skills), "facts": len(facts)},
                "content_sha256": sha256_bytes(canonical_json(content)), **content}
        write_json(out_dir / f"{sid}-en.json", pack, pretty=False)
        out[sid] = {"lessons": len(skills), "items": pack["stats"]["items"], "facts": len(facts), "gates": g, "content_sha256": pack["content_sha256"]}
        log += [{"pack": pack["id"], "lesson": s["id"], "field": s["field"], "level": s["level"], "title": s["title"],
                 "lesson_sha256": lesson_fingerprint(s)} for s in skills]
    write_json(ROOT / "data" / "added" / "additions.json", {"version": ADDED_VERSION, "rule": "plan section 6d-5 (D45)", **(provenance or {}),
                                                            "lessons": len(log), "packs": out, "additions": log}, pretty=True)
    return out


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
