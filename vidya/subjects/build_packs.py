# Vidya Open: build the core-subject packs (English) with exercises, glossary, stories, activities and pictures
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Exercises are derived deterministically:
  * gap-fill (typed) from every fact marked [[answer|alternatives]]: the answer is in the fact itself, so it is
    exactly as correct as the fact (which must pass 3-source verification);
  * authored multiple choice, each wrong option carrying an explanation, tied to a fact;
  * glossary meaning questions (typed term from its definition, and choice from definitions).
Verification status is attached by vidya/verify3.py; the app hides lessons whose facts are not all verified."""
from __future__ import annotations

from pathlib import Path

import json
import random
import re
import zlib

from .. import AUTHOR, MASTER_SEED, __version__
from ..provenance import ROOT, canonical_json, sha256_bytes, write_json
from .content import SUBJECTS
from .. import standard
from .explain import EXPLAIN
from .pictures import picture

GAP = re.compile(r"\[\[([^\]|]+)(?:\|([^\]]+))?\]\]")


def clean(fact: str) -> str:
    return GAP.sub(lambda m: m.group(1), fact)


def gap_item(lesson_id, k, fact):
    m = GAP.search(fact)
    if not m:
        return None
    answer, alts = m.group(1), [a.strip() for a in (m.group(2) or "").split("|") if a.strip()]
    prompt = GAP.sub(lambda mm: "_____" if mm.start() == m.start() else mm.group(1), fact, count=0)
    prompt = fact[:m.start()] + "_____" + fact[m.end():]
    prompt = GAP.sub(lambda mm: mm.group(1), prompt)
    return {"id": f"{lesson_id}-g{k + 1}", "prompt": f"Fill the gap: {prompt}", "answer": answer, "alts": alts, "type": "text",
            "fact": k, "hint": "Look at the key facts in the lesson."}


def build(seed: int = MASTER_SEED, out_dir=None) -> dict:
    out_dir = Path(out_dir) if out_dir else ROOT / "packs"   # tests pass a temporary folder so real packs (with their verification records) are never overwritten
    out = {}
    all_terms = [(t, d) for s in SUBJECTS.values() for l in s["lessons"] for t, d in l["glossary"]]
    for sid, subj in SUBJECTS.items():
        rng = random.Random(seed ^ zlib.crc32(sid.encode()))
        skills, facts = [], []
        for l in subj["lessons"]:
            items = []
            for k, f in enumerate(l["facts"]):
                facts.append({"id": f"{l['id']}#f{k + 1}", "skill": l["id"], "text": clean(f)})
                g = gap_item(l["id"], k, f)
                if g:
                    items.append(g)
            for j, (q, correct, fk, wrong) in enumerate(l["mcq"]):
                opts = [correct] + [w for w, _ in wrong]
                rng.shuffle(opts)
                items.append({"id": f"{l['id']}-m{j + 1}", "prompt": q, "answer": correct, "type": "choice", "choices": opts,
                              "why": {w: why for w, why in wrong}, "fact": fk})
            for j, (term, d) in enumerate(l["glossary"]):
                items.append({"id": f"{l['id']}-w{j + 1}", "prompt": f"Which word means: “{d}”", "answer": term, "type": "text", "alts": [],
                              "glossary": True, "hint": "Look at the picture glossary."})
                # Wrong options come from the SAME lesson first, then the same subject, and only then from other subjects, so that
                # the question tests the idea and cannot be answered just by spotting the odd topic out (quality fix Q1, 2026-11-14).
                near = [t for t, _ in l["glossary"] if t != term]
                same = [t for ll in subj["lessons"] if ll is not l for t, _ in ll["glossary"] if t != term and t not in near]
                far = [t for t, _ in all_terms if t != term and t not in near and t not in same]
                distract = []
                for pool in (near, same, far):
                    pool = list(dict.fromkeys(pool)); rng.shuffle(pool)
                    distract += pool[:3 - len(distract)]
                    if len(distract) == 3:
                        break
                opts = [d] + [next(dd for tt, dd in all_terms if tt == x) for x in distract]
                rng.shuffle(opts)
                why = {next(dd for tt, dd in all_terms if tt == x): f"That is the meaning of “{x}”." for x in distract}
                items.append({"id": f"{l['id']}-d{j + 1}", "prompt": f"What does “{term}” mean?", "answer": d, "type": "choice", "choices": opts,
                              "why": why, "glossary": True})
            easy, deep = EXPLAIN[l["id"]]
            skills.append({"id": l["id"], "title": l["title"], "level": l["level"], "ages": l["ages"], "field": l["field"], "prereq": l["prereq"],
                           "body": l["body"], "easy": easy, "deep": deep, "story": l["story"], "activity": l["activity"],
                           "example": l["example"], "facts": [clean(f) for f in l["facts"]],
                           "glossary": [{"term": t, "definition": d} for t, d in l["glossary"]],
                           "visual": picture(l["picture"]), "items": items, "verification": {"status": "pending"}, **standard.for_subject(l["id"])})
        content = {"skills": skills, "facts": facts}
        pack = {"format": "vidya-pack/1", "id": f"{sid}-en", "title": subj["title"], "language": "eng", "direction": "ltr",
                "isced_fields": sorted(set(subj["fields"])), "isced_levels": sorted({s["level"] for s in skills}),
                "version": __version__, "licence": "CC BY-SA 4.0", "author": AUTHOR, "requires_verification": True,
                "stats": {"skills": len(skills), "items": sum(len(s["items"]) for s in skills), "facts": len(facts)},
                "content_sha256": sha256_bytes(canonical_json(content)), **content}
        gates = {"every_lesson_has_picture": all(s["visual"] for s in skills),
                 "every_lesson_has_easy_and_deep": all(s["easy"] and s["deep"] for s in skills),
                 "every_fact_has_gap": all(GAP.search(f) for l in subj["lessons"] for f in l["facts"]),
                 "every_wrong_option_explained": all(len(w) == 3 and all(why for _, why in w) for l in subj["lessons"] for _, _, _, w in l["mcq"]),
                 "mcq_grounded_in_fact": all(_answer_in_fact(c, clean(l["facts"][fk])) or _applies(q, w, l["facts"][fk])
                                             for l in subj["lessons"] for q, c, fk, w in l["mcq"]),
                 "prereqs_exist": all(set(s["prereq"]) <= {x["id"] for x in skills} for s in skills),
                 "every_lesson_meets_the_lesson_standard": all(not standard.check(s) for s in skills)}
        if not all(gates.values()):
            raise SystemExit(f"{sid}: gates failed {gates}")
        write_json(out_dir / f"{sid}-en.json", pack, pretty=False)
        out[sid] = {"lessons": len(skills), "items": pack["stats"]["items"], "facts": len(facts), "gates": gates}
    return out


def _applies(question, wrong, fact) -> bool:
    """Application question: the fact's key concept (its gap answer) is named in the question or the explanations."""
    m = GAP.search(fact)
    key = m.group(1).lower() if m else ""
    text = (question + " " + " ".join(why for _, why in wrong)).lower()
    return bool(key) and (key in text or key.rstrip("s") in text or key[:5] in text)


def _answer_in_fact(answer: str, fact: str) -> bool:
    """The MCQ's correct option must be grounded in its linked fact (shared key word)."""
    stop = {"a", "an", "the", "at", "least", "of", "to", "by", "and", "or", "that", "earned", "made", "rich", "in"}
    aw = {w for w in re.findall(r"[a-z0-9]+", answer.lower()) if w not in stop}
    fw = set(re.findall(r"[a-z0-9]+", fact.lower()))
    fw |= {w.rstrip("s") for w in fw}
    return bool(aw) and any(w in fw or w.rstrip("s") in fw for w in aw)


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
