# Vidya Open: an honest quality card for each lesson language (decision D32)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Collects, from the run records, what is actually known about each language in the app: how many lessons are offered, how
many sentences passed the automatic translation checks, how much of the menus is translated, how numbers are written, and
whether a native speaker has reviewed it. No score or star rating is invented: the card shows the counts themselves."""
import json

from .provenance import ROOT, sha256_file


def build() -> dict:
    out = {}
    ui = json.loads((ROOT / "runs/ui_translate/summary.json").read_text(encoding="utf-8"))["languages"]
    loc = json.loads((ROOT / "app/data/locales.json").read_text(encoding="utf-8"))["languages"]
    rev = ROOT / "reviews" / "language_reviews.json"
    reviews = json.loads(rev.read_text(encoding="utf-8")) if rev.exists() else {}
    for f in sorted((ROOT / "runs/translate").glob("???.json")):
        d = json.loads(f.read_text(encoding="utf-8")); iso, t, u = d["iso"], d["total"], ui.get(d["iso"], {})
        out[iso] = {"lessons": t["lessons"], "lessons_offered": t["lessons_offered"], "sentences": t["sentences"], "sentences_ok": t["sentences_ok"],
                    "menus": u.get("strings_total", 0), "menus_translated": u.get("translated", 0),
                    "own_digits": "nu" in loc.get(iso, {}), "reviewed_by": reviews.get(iso, {}).get("reviewer"), "method": "machine translation with automatic checks"}
    dest = ROOT / "app" / "data" / "language_quality.json"
    dest.write_text(json.dumps({"about": "What is known about each lesson language (decision D32). Counts from the run records; no invented score.", "languages": out},
                               ensure_ascii=False, indent=0), encoding="utf-8")
    return {"languages": len(out), "reviewed_by_a_native_speaker": sum(1 for v in out.values() if v["reviewed_by"]), "sha256": sha256_file(dest)}


if __name__ == "__main__":
    print(build())
