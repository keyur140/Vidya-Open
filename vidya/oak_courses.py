# Vidya Open: England-curriculum courses built from Oak National Academy lessons (decision D35)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Turns the structured Oak records (vidya/oak_extract.py) into Vidya lesson packs, one per course, in the order a school
teaches them (key stage, year, unit). Nothing is invented: every sentence, keyword, misconception and quiz answer is Oak's
text (Open Government Licence v3.0), with the source link on every lesson. The only Vidya additions are the structure, the
England tags (key stage, year, unit, exam board) and the practice format.

Honest gaps compared with the Vidya lesson standard (D21): Oak's pages give one explanation level, not three, and no picture;
the worked example is Oak's own first quiz question with its feedback. The facts still go through the three-family check (D7):
Oak counts as the UK family, so two more independent families, or a named teacher (D34), are needed before learners see it."""
from __future__ import annotations

import json
import re
from collections import defaultdict

from .provenance import ROOT, canonical_json, sha256_bytes, write_json
from .oak_extract import ATTRIBUTION

COURSES = {   # Vidya pack -> (title, Oak subject slugs, ISCED-F fields)
    "oak-english": ("English (England curriculum)", ["english"], ["0231", "0232"]),
    "oak-maths": ("Maths (England curriculum)", ["maths"], ["0541"]),
    "oak-science": ("Science: biology, chemistry, physics (England curriculum)", ["science", "combined-science", "biology", "chemistry", "physics"], ["0511", "0531", "0533"]),
    "oak-geography": ("Geography (England curriculum)", ["geography"], ["0532", "0314"]),
    "oak-history": ("History (England curriculum)", ["history"], ["0222"]),
    "oak-computing": ("Computing and digital literacy (England curriculum)", ["computing", "digital-literacy"], ["0611", "0613"]),
    "oak-art": ("Art and design (England curriculum)", ["art"], ["0213"]),
    "oak-music": ("Music (England curriculum)", ["music"], ["0215"]),
    "oak-design-technology": ("Design and technology (England curriculum)", ["design-technology"], ["0714", "0715"]),
    "oak-rshe": ("Health, relationships and wellbeing: RSHE/PSHE (England curriculum)", ["rshe-pshe"], ["0915", "0923"]),
    "oak-citizenship": ("Citizenship and the rule of law (England curriculum)", ["citizenship", "rule-of-law"], ["0312", "0421"]),
    "oak-cooking": ("Cooking and nutrition (England curriculum)", ["cooking-nutrition"], ["1013", "0915"]),
    "oak-finance": ("Financial education (England curriculum)", ["financial-education"], ["0412"]),
}
KS_LEVEL = {"Key Stage 1": 1, "Key Stage 2": 1, "Key Stage 3": 2, "Key Stage 4": 3}


def _clean(s: str) -> str:
    return re.sub(r"`([^`]+)`", r"\1", s or "").strip()


def _split_code(stem: str) -> tuple[str, str | None]:
    m = re.search(r"```(.*?)```", stem, re.S)
    if not m:
        return _clean(stem), None
    return _clean((stem[:m.start()] + " " + stem[m.end():]).strip()), m.group(1).strip("\n")


def _items(rec: dict, sid: str) -> list[dict]:
    out = []
    for n, q in enumerate(rec["starter_quiz"] + rec["exit_quiz"]):
        prompt, code = _split_code(q["stem"].replace("{{}}", "____"))
        base = {"id": f"{sid}-q{n + 1}", "prompt": prompt, "hint": _clean(q.get("hint")) or "Look at the key points of the lesson.",
                "explain": _clean(q.get("feedback")), "source": "Oak National Academy quiz"}
        if code:
            base["code"] = code
        if q["type"] == "multiple-choice":
            choices = [_clean(o["text"]) for o in q["options"]]
            ans = next(_clean(o["text"]) for o in q["options"] if o["correct"])
            if len(set(choices)) != len(choices):
                continue
            out.append({**base, "type": "choice", "choices": choices, "answer": ans})
        else:
            alts = [_clean(a) for a in q["answers"]]
            out.append({**base, "type": "text", "answer": alts[0], "alts": alts[1:]})
    return out


def _skill(rec: dict) -> dict:
    u = rec["url"].split("/units/")[1]
    unit_slug, lesson_slug = u.split("/lessons/")[0], u.split("/lessons/")[1].strip("/")
    sid = "oak-" + sha256_bytes(f"{rec['subject_slug']}|{unit_slug}|{lesson_slug}".encode())[:10]
    items = _items(rec, sid)
    year = rec.get("year") or ""
    yr = int(re.search(r"\d+", year).group()) if re.search(r"\d+", year) else None
    first = next((i for i in items if i.get("explain")), None)
    s = {
        "id": sid, "title": _clean(rec["lesson"]), "level": KS_LEVEL.get(rec["key_stage"], 1),
        "ages": f"{yr + 4}-{yr + 5}" if yr else "", "field": None,
        "england": {"key_stage": rec["key_stage"], "year": year, "unit": _clean(rec["unit"]), "exam_board": rec.get("exam_board"), "tier": rec.get("tier"),
                    "subject": rec["subject"]},
        "prereq": [], "objectives": [_clean(rec["outcome"])] if rec.get("outcome") else [],
        "body": [_clean(k) for k in rec["key_points"]], "facts": [_clean(k) for k in rec["key_points"]],
        "glossary": [{"term": _clean(k["term"]), "definition": _clean(k["meaning"])} for k in rec["keywords"]],
        "mistakes": [{"mistake": _clean(m["mistake"]), "fix": _clean(m["fix"])} for m in rec["misconceptions"] if m.get("fix")],
        "summary": _clean(rec["outcome"]) if rec.get("outcome") else _clean(rec["key_points"][0]),
        "example": {"q": first["prompt"] + (("\n" + first["code"]) if first.get("code") else ""), "a": first["answer"], "steps": [first["explain"]]} if first else None,
        "items": items, "source": {"publisher": "Oak National Academy", "url": rec["url"], "licence": "Open Government Licence v3.0"},
        # Decision D36: Oak is the England national curriculum body, so its text counts as one trusted expert source.
        # "official-source" = shown, Oak alone; "official-confirmed" = at least one other independent publisher family also confirms.
        "verification": {"status": "official-source", "basis": "Oak National Academy (England national curriculum, UK Department for Education)",
                         "other_families": 0},
    }
    if rec.get("content_guidance"):
        s["guidance"] = [g.get("contentGuidanceLabel") or g.get("contentGuidanceDescription") or "" for g in rec["content_guidance"] if isinstance(g, dict)] or ["Sensitive content"]
    return s, (rec["key_stage"], yr or 0, rec.get("order", 0))


CROSS: dict = {}


def oak_check(s: dict) -> list[str]:
    """The Vidya lesson standard as far as Oak's pages allow (see module note)."""
    miss = [k for k in ("objectives", "body", "facts", "glossary", "summary") if not s.get(k)]
    if len(s.get("items") or []) < 3:
        miss.append("at least 3 practice questions")
    if not s.get("example"):
        miss.append("example")
    return miss


def label(s: dict, cc: dict) -> None:
    """D36: put the cross-check result of one lesson into its verification field (cc: key point index -> result)."""
    if cc:                                        # how many OTHER families confirm (smallest count over the key points)
        full = len(cc) == len(s["facts"])
        n = min(r["n_other_families"] for r in cc.values()) if full else 0
        s["verification"].update({"status": "official-confirmed" if n >= 1 else "official-source", "other_families": n,
                                  "facts_checked": len(cc), "facts_total": len(s["facts"]),
                                  "contradictions": sum(r["contradictions"] for r in cc.values()),
                                  "checked_utc": max(r["checked_utc"] for r in cc.values()), "checker": "verify3 v7",
                                  "per_fact_other_families": [cc[i]["n_other_families"] if i in cc else None for i in range(len(s["facts"]))]})


def build() -> dict:
    global CROSS
    from .oak_crosscheck import lesson_results
    CROSS = lesson_results()
    recs = [json.loads(l) for l in (ROOT / "data" / "oak" / "lessons.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()]
    by_slug = defaultdict(list)
    for r in recs:
        by_slug[r["subject_slug"]].append(r)
    report = {}
    catalogue = []
    for (cid, (ctitle, slugs, fields)), ks in ((c, k) for c in COURSES.items() for k in ("Key Stage 1", "Key Stage 2", "Key Stage 3", "Key Stage 4")):
        pid, title = f"{cid}-ks{ks[-1]}", f"{ctitle.replace(' (England curriculum)', '')}: {ks} (England)"
        skills, seen, dropped = [], set(), 0
        rows = sorted((_skill(r) for sl in slugs for r in by_slug.get(sl, []) if r["key_stage"] == ks), key=lambda x: (x[1][0], x[1][1], x[1][2]))
        for s, _ in rows:
            if s["id"] in seen:
                continue
            seen.add(s["id"])
            if oak_check(s):
                dropped += 1; continue
            s["field"] = fields[0]
            label(s, CROSS.get(s["id"], {}))
            skills.append(s)
        if not skills:
            continue
        facts = [f for s in skills for f in s["facts"]]
        pack = {"format": "vidya-pack/1", "id": pid, "title": title, "language": "eng", "direction": "ltr", "version": __import__("vidya").__version__,
                "licence": "Open Government Licence v3.0 (Oak National Academy text); Vidya Open structure CC BY-SA 4.0", "attribution": ATTRIBUTION,
                "curriculum": "England national curriculum (as taught by Oak National Academy)", "isced_fields": fields,
                "isced_levels": sorted({s["level"] for s in skills}), "requires_verification": True, "skills": skills, "facts": facts,
                "stats": {"skills": len(skills), "items": sum(len(s["items"]) for s in skills), "facts": len(facts)},
                "author": {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}}
        pack["content_sha256"] = sha256_bytes(canonical_json({"skills": pack["skills"], "facts": pack["facts"]}))
        write_json(ROOT / "packs" / f"{pid}.json", pack, pretty=False)
        report[pid] = {"lessons": len(skills), "questions": sum(len(s["items"]) for s in skills), "dropped_below_standard": dropped,
                       "bytes": (ROOT / "packs" / f"{pid}.json").stat().st_size}
        catalogue.append({"id": pid, "course": cid, "title": title, "key_stage": ks, "fields": fields, "levels": pack["isced_levels"],
                          "lessons": len(skills), "years": sorted({s["england"]["year"] for s in skills if s["england"]["year"]}),
                          "bytes": report[pid]["bytes"], "content_sha256": pack["content_sha256"]})
    for old in (ROOT / "packs").glob("oak-*.json"):                    # remove packs of an earlier layout
        if old.stem not in report:
            old.unlink()
    write_json(ROOT / "data" / "oak" / "catalogue.json", catalogue)
    write_json(ROOT / "runs" / "oak" / "courses.json", report)
    return report


if __name__ == "__main__":
    for k, v in build().items():
        print(k, v)
