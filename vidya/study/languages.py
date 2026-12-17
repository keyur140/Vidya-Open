# Vidya Open: exploratory run over every translated language (reads runs/translate/*.json and the translated packs)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Summarises machine translation quality per language. Exploratory: the checks are automatic (numbers kept, maths signs
kept, round-trip meaning kept); no native speaker has reviewed these packs yet, and the reports say so."""
from __future__ import annotations

import json

from ..provenance import ROOT
from . import stats as st


def run() -> dict:
    rows = []
    for f in sorted((ROOT / "runs" / "translate").glob("*.json")):
        r = json.loads(f.read_text(encoding="utf-8"))
        if "sentence_checks" not in r:
            continue
        sc, tot = r["sentence_checks"], r["total"]
        packs = [p for p in (ROOT / "packs").glob(f"*-{r['iso']}.json")]
        rows.append({
            "iso": r["iso"], "language": r["language"], "direction": r["direction"], "packs": len(packs),
            "lessons": tot["lessons"], "lessons_offered": tot["lessons_offered"],
            "sentences_pass": st.prop(sc["pass"], sc["unique_sentences"]),
            "fail_numbers": sc["fail_numbers"], "fail_signs": sc["fail_signs"], "fail_round_trip": sc["fail_round_trip"],
            "mean_chrf_round_trip": sc["mean_chrf"], "mean_bi_entailment": sc["mean_bi_entailment"],
            "exercises_kept": st.prop(tot["items_kept"], tot["items"]) if tot["items"] else None,
            "typed_answers_kept": st.prop(tot["gap_items_kept"], tot["gap_items"]) if tot["gap_items"] else None,
            "seconds": r["seconds"], "model": r["model"], "model_licence": r["model_licence"], "model_sha256": r.get("model_sha256"),
            "bytes": sum(p.stat().st_size for p in packs)})
    rows.sort(key=lambda x: -x["sentences_pass"]["p"])
    if not rows:
        return {"status": "not run", "languages": 0}
    return {"status": "EXPLORATORY: machine translation with automatic checks; no native-speaker review yet",
            "languages": len(rows), "languages_right_to_left": sum(r["direction"] == "rtl" for r in rows),
            "lessons_offered_total": sum(r["lessons_offered"] for r in rows), "lessons_total": sum(r["lessons"] for r in rows),
            "sentences_pass_all": st.prop(sum(r["sentences_pass"]["k"] for r in rows), sum(r["sentences_pass"]["n"] for r in rows)),
            "native_speaker_reviews": 0, "model": rows[0]["model"], "model_licence": rows[0]["model_licence"], "by_language": rows}


if __name__ == "__main__":
    print(json.dumps(run(), indent=1)[:1500])
