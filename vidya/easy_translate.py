# Vidya Open — translate the gate-passed Easy paragraphs into the 16 lesson languages, with the same checks as the lessons.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D54 (translations). For every translated starter pack, each English Easy paragraph is translated with the same
engine (NLLB-200 via CTranslate2) and the same per-sentence checks (numbers, signs, round trip, script purity, retries) as the
lessons (vidya/translate.py, A3/A4). A translated Easy paragraph is used only if EVERY sentence passes (never half-translated);
otherwise that paragraph shows the translated Standard text. The Deep map needs no translation (it is pointers only).

Output: runs/easy_tr/<iso>.json  {lesson id: {paragraph index: translated easy paragraph}} plus counts.

Easy words: the simpler English sentences are translated with the same safety checks as the lessons; if any sentence fails,
the learner simply sees the normal translated lesson.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .levels import easy_for_lesson, easy_results
from .provenance import ROOT, write_json
from .translate import LANGS, Engine, PackTranslator, split_sentences

OUT = ROOT / "runs" / "easy_tr"


def english_easy() -> dict:
    """pack id -> lesson id -> {paragraph index: English easy paragraph} for the starter packs."""
    res = {}
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        ez = easy_results(p["id"])
        for s in p["skills"]:
            e, _ = easy_for_lesson(s.get("body") or [], ez.get(s["id"], {}))
            if e:
                res.setdefault(p["id"], {})[s["id"]] = e
    return res


def run(langs: list[str] | None = None) -> dict:
    OUT.mkdir(parents=True, exist_ok=True)
    EN = english_easy()
    paras = [t for les in EN.values() for d in les.values() for t in d.values()]
    summary = {}
    for nllb, (iso, name, _dir) in LANGS.items():
        if langs and iso not in langs:
            continue
        if not (ROOT / "runs" / "translate" / f"{iso}.json").exists():
            continue
        t0 = time.time()
        pt = PackTranslator(Engine(nllb))
        pt.prepare([s for t in paras for s in split_sentences(t)])
        out, ok, tot = {}, 0, 0
        for pid, les in EN.items():
            for sid, d in les.items():
                for j, t in d.items():
                    tot += 1
                    if pt.ok(t):
                        out.setdefault(sid, {})[j] = pt.T(t)
                        ok += 1
        pt.e.save()
        write_json(OUT / f"{iso}.json", {"language": name, "iso": iso, "paragraphs_total": tot, "paragraphs_translated": ok,
                                          "rule": "used only if every sentence passed the A3/A4 checks", "easy": out})
        summary[iso] = {"translated": ok, "total": tot, "seconds": round(time.time() - t0, 1)}
        print(f"  easy {iso}: {ok}/{tot} paragraphs", flush=True)
    write_json(OUT / "summary.json", summary)
    return summary


if __name__ == "__main__":
    import sys
    run(sys.argv[1:] or None)
