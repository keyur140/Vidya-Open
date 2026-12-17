# Vidya Open: Study 3, AI-written lessons that must cite verified sources
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""A model rewrites each lesson in its own words for a given age group. Every factual line must
carry a verbatim quote from the skill's sources (verifier/3). A lesson is SHIPPABLE only if
all its lines pass and it has >= 3 fact lines. Unshippable lessons are never bundled."""
from __future__ import annotations

import json
import random

from .. import MASTER_SEED
from ..provenance import ROOT, write_json
from ..verifier import pack_sources, verify_answer
from . import stats as st

LESSON_SYS = ("You write short lessons for learners aged {ages}. Use ONLY the SOURCES. Reply with JSON only: "
              '{{"lines":[{{"type":"fact","say":"your simple sentence","quote":"exact words copied from one source","source":"source id"}}]}}. '
              "Write 3 to 6 fact lines. Copy quotes exactly. Never invent numbers.")


def skill_sources(pack, sid, all_sources):
    return {k: v for k, v in all_sources.items() if k.split("#")[0] == sid}


def generate_and_check(model, pack=None, n_skills: int | None = None, seed: int = MASTER_SEED, save_dir=None) -> dict:
    pack = pack or json.loads((ROOT / "packs" / "maths-en.json").read_text(encoding="utf-8"))
    allsrc = pack_sources(pack)
    skills = pack["skills"]
    if n_skills:
        skills = random.Random(seed).sample(skills, min(n_skills, len(skills)))
    shippable = lines_ok = lines_total = 0
    per_level, outputs = {}, []
    for s in skills:
        src = skill_sources(pack, s["id"], allsrc)
        if hasattr(model, "sources"):
            model.sources = src
        user = "SOURCES:\n" + "\n".join(f"[{k}] {v}" for k, v in src.items()) + f"\n\nTOPIC: {s['title']}"
        raw = model.chat(LESSON_SYS.format(ages=s["ages"]), user)
        v = verify_answer(raw, allsrc)
        n_fact = sum(1 for l in v["lines"] if l.get("type") == "fact" and l["ok"])
        ok = v["valid"] and v["blocked"] == 0 and n_fact >= 3
        shippable += ok
        lines_total += len(v["lines"])
        lines_ok += len(v["lines"]) - v["blocked"]
        lv = per_level.setdefault(s["level"], [0, 0])
        lv[0] += 1
        lv[1] += ok
        outputs.append({"skill": s["id"], "shippable": ok, "verdicts": v})
    if save_dir:
        write_json(save_dir / "generated_lessons.json", outputs)
    return {"model": model.name, "model_digest": getattr(model, "digest", None),
            "lessons_shippable": st.prop(shippable, len(skills)), "lines_passing": st.prop(lines_ok, lines_total),
            "by_level_shippable": {L: st.prop(v[1], v[0]) for L, v in sorted(per_level.items())}}


def validate_harness() -> dict:
    from .llm import MockLLM

    class Oracle3(MockLLM):
        def chat(self, system, user):
            items = list(self.sources.items())[:3]
            return json.dumps({"lines": [{"type": "fact", "say": t, "quote": t, "source": k} for k, t in items]})

    good = generate_and_check(Oracle3("oracle"))
    bad = generate_and_check(MockLLM("hallucinator"))
    checks = {"oracle_all_shippable": good["lessons_shippable"]["p"] == 1.0,
              "hallucinator_none_shippable": bad["lessons_shippable"]["k"] == 0}
    return {"checks": checks, "passed": all(checks.values())}
