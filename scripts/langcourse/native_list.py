# Vidya Open: the course texts that a native speaker should look at first
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Collects, for every language with a full course, what the writer and the editors were not sure about (data/langcourse/review/), the
words that no dictionary confirms, and the remarks of the blind audits that were not followed (data/langcourse/review/audit_remarks_kept.txt).

    python3 scripts/langcourse/native_list.py          # writes review/native/courses/<iso>.json"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.langcourse import core  # noqa: E402
from vidya.langcourse.check import NLLB, dictionary_status  # noqa: E402

REVIEW, OUT, AUDIT = ROOT / "data" / "langcourse" / "review", ROOT / "review" / "native" / "courses", ROOT / "runs" / "langcourse" / "audit"


MORE = {"prs": " The dictionaries that we used describe Persian in general, mostly the Persian of Iran. So a word can be in them and still not be the everyday word in Afghanistan.",
        "pbt": " One of the word lists that we used (NorthEuraLex) is Northern Pashto, while the course is written as Southern Pashto. So a word can be in it and still not be the everyday word in the south."}


def main():
    want, OUT_N = {x["id"]: x for x in core.core_texts()}, 0
    OUT.mkdir(parents=True, exist_ok=True)
    ANY = "|".join(rf"{re.escape(i)}(?![\w])" for i in sorted(want, key=len, reverse=True))       # the longest id first: "dry season" is not "dry"
    kept = {(a, i): why for a, i, why in ([x.strip() for x in l.split("|", 2)] for l in (REVIEW / "audit_remarks_kept.txt").read_text(encoding="utf-8").splitlines() if l and l[0] != "#")}
    for iso in NLLB:
        if not (core.CORE / f"{iso}.txt").exists():
            continue
        T = core.translation(iso)
        items, seen = [], set()

        def add(ids, why, source):
            found = re.findall(ANY, ids.replace("w:describing:tired", "w:health:tired"))                # a slip in one Swahili note
            if not found:
                raise SystemExit(f"{iso}: this note names no text of the course: {ids} | {why}")
            for i in found:
                if (i, why) not in seen:
                    seen.add((i, why))
                    items.append({"id": i, "en": want[i]["en"], "text": T["texts"][i]["t"], "why": why, "from": source})
        for f in sorted(REVIEW.glob(f"core-{iso}.json")):
            for step, r in json.loads(f.read_text(encoding="utf-8"))["steps"].items():
                for u in (r or {}).get("uncertain", []):
                    add(u["id"], u["why"], {"write": "writer", "correct": "chief editor"}.get(step, step))
        for i, n in dictionary_status(iso, T).items():
            if n == "none":
                add(i, "no dictionary that we use gives this word for this meaning; " + T["keep"].get(i, ""), "dictionary check")
        lessons = []
        for f in sorted(REVIEW.glob(f"lessons-{iso}.json")):
            for step, r in json.loads(f.read_text(encoding="utf-8"))["steps"].items():
                lessons += [{"lesson": u.get("lesson", ""), "why": u["why"]} if isinstance(u, dict) else {"lesson": "", "why": u} for u in (r or {}).get("uncertain", [])]
        minor = [{**x, "why_not_followed": kept[(f.stem, x["id"])]} for f in sorted(AUDIT.glob(f"*-{iso}.json")) for a in [json.loads(f.read_text(encoding="utf-8"))]
                 for x in a["serious"] + a["minor"] if (f.stem, x["id"]) in kept]
        d = {"language": iso, "note": "Texts of the language course that a native speaker should look at first. All texts were written by AI and checked by machine only." + MORE.get(iso, ""),
             "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "conventions": T["conventions"], "items": items, "lessons": lessons,
             "audit_remarks": [{k: x.get(k) for k in ("id", "problem", "fix", "why_not_followed")} for x in minor]}
        (OUT / f"{iso}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(iso, len(items), "texts,", len(lessons), "points in the lessons,", len(minor), "remarks of audits that were not followed")


if __name__ == "__main__":
    main()
