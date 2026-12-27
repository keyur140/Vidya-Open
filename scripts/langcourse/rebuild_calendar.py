# Vidya Open: write the weekday and month names of every language-course module again (ISSUES.md, row LC1)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Changes only `days`, `months` and `direction` of the modules that have calendar names, and the `dir` of the same languages in
modules.json (the direction was worked out from the words and the weekday names together). Letters, numbers, words and
sentences stay exactly as they are. Writes runs/langcourse/calendar_rebuild.json: every language, before and after.

    python3 scripts/langcourse/rebuild_calendar.py"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import babel
from babel import localedata

from vidya.langcourse import module_file
from vidya.langcourse.all_languages import direction_of, registry, to639_3
from vidya.langcourse.build import LANG, OUT, cldr_calendar
from vidya.provenance import ROOT, sha256_bytes, write_json


def locales() -> dict:
    """ISO 639-3 code -> CLDR locale, by the same rule as vidya/langcourse/all_languages.py."""
    reg = registry()
    valid, two = {r["code"] for r in reg}, {r["alpha_2"]: r["code"] for r in reg if r.get("alpha_2")}
    out = {iso: v[1] for iso, v in LANG.items()}
    for loc in localedata.locale_identifiers():
        iso = to639_3(loc.split("_")[0], two, valid)
        if iso and iso not in LANG and iso not in out and "_" not in loc:
            out[iso] = loc
    return out


def main():
    loc, reg = locales(), {r["code"]: r for r in registry()}
    index = json.loads((OUT / "modules.json").read_text(encoding="utf-8"))
    log = {}
    for x in index:
        iso, f = x["code"], OUT / module_file(x["code"])
        if not f.exists():
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        if not (d.get("days") or d.get("months")):
            continue
        cal = cldr_calendar(loc[iso]) if iso in loc else {"days": [], "months": []}
        before = {"days": d["days"], "months": d["months"], "direction": x["dir"]}
        d["days"], d["months"] = cal["days"], cal["months"]
        if iso not in LANG:
            x["dir"] = d["direction"] = direction_of([w["word"] for w in d["items"]] + d["days"], reg[iso]["direction"])
        else:
            d["content_sha256"] = sha256_bytes(json.dumps({k: d[k] for k in ("letters", "numbers", "days", "months", "items", "sentences")},
                                                          ensure_ascii=False, sort_keys=True).encode())
        write_json(f, d, pretty=False)
        after = {"days": d["days"], "months": d["months"], "direction": x["dir"]}
        log[iso] = {"name": x["name"], "locale": loc.get(iso), "changed": [k for k in before if before[k] != after[k]], "before": before, "after": after}
    write_json(OUT / "modules.json", index, pretty=False)
    s = {"babel": babel.__version__, "languages": len(log), **{f"{k}_changed": sum(k in v["changed"] for v in log.values()) for k in ("days", "months", "direction")},
         "any_changed": sum(bool(v["changed"]) for v in log.values()), "app_languages_changed": sorted(k for k, v in log.items() if v["changed"] and k in LANG)}
    write_json(ROOT / "runs" / "langcourse" / "calendar_rebuild.json", {**s, "log": log})
    print(json.dumps(s, indent=1))


if __name__ == "__main__":
    main()
