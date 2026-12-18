# Vidya Open: Norway's national curricula (LK20) as a topic map, from the Grep open data API (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: the Norwegian Directorate for Education and Training (Udir), database Grep, https://data.udir.no/kl06/v201906/
(open data; terms on data.udir.no: Norwegian Licence for Open Government Data, NLOD, which allows copying, changing and
commercial use with attribution). Only the published LK20 curricula that Udir offers with an English title are used, and
only the official English text of each competence aim (no own translation).

Rule (fixed before linking): one topic per competence aim. Level from the stage of its aim set: after year 1-7 -> ISCED 1;
after year 8-10 -> ISCED 2; upper secondary (vg1, vg2, vg3) -> ISCED 3. Field by curriculum code (science aims by keyword).
Aims without an English text are counted and left out.

Usage: python3 scripts/curricula/no_lk20.py [--fetch]   (fetch caches every answer in data/_cache/curricula_src/no/; resumable)
"""
from __future__ import annotations

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "no"
API = "https://data.udir.no/kl06/v201906/"
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
ATTRIBUTION = ("Contains data under the Norwegian Licence for Open Government Data (NLOD) made available by the Norwegian "
               "Directorate for Education and Training (Utdanningsdirektoratet), Grep, data.udir.no.")
FIELD = {"NAT": "0511", "MAT": "0541", "ENG": "0231", "NOR": "0232", "KHV": "0213", "KRO": "1014", "MHE": "1013", "MUS": "0215",
         "SAF": "0312", "SAK": "0312", "HIS": "0222", "GEO": "0532", "FSP": "0231", "BAT": "0732", "ELE": "0713", "SSR": "0416",
         "IKM": "0611", "TIP": "0715", "FBI": "1012", "RMF": "1013", "HSF": "0913", "DTH": "0214", "NAB": "0811"}
SCIENCE = [(r"chemi|substance|atom|molecul|reaction|acid|periodic|material", "0531"),
           (r"energy|force|motion|electric|light|sound|wave|radiation|planet|solar system|universe|space|magnet", "0533"),
           (r"weather|climate|earth|geolog|rock|landscape", "0532")]


def _get(path: str) -> dict:
    f = SRC / (re.sub(r"[^A-Za-z0-9._-]", "_", path) + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    req = urllib.request.Request(API + path, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
    time.sleep(1)
    SRC.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)
    return json.loads(data)


def _eng(t) -> str | None:
    items = t.get("tekst") if isinstance(t, dict) else t
    for x in items or []:
        if x.get("spraak") == "eng":
            return x["verdi"].strip()
    return None


def _level(aimset: dict) -> int | None:
    codes = [x.get("kode", "") for x in (aimset.get("etter-aarstrinn") or [])]
    lv = None
    for c in codes:
        m = re.match(r"aarstrinn(\d+)", c)
        if m:
            n = int(m.group(1))
            lv = 1 if n <= 7 else 2
        elif re.match(r"vg\d", c):
            lv = 3
    return lv


def collect(fetch: bool) -> dict:
    allc = _get("laereplaner-lk20")
    use = [c for c in allc if c["status"].endswith("publisert") and _eng(c["tittel"]) and c["kode"][:3] in FIELD]
    topics, missing = [], 0
    for c in use:
        cur = _get(f"laereplaner-lk20/{c['kode']}")
        for ks in (cur.get("kompetansemaal-kapittel") or {}).get("kompetansemaalsett", []):
            if not ks["status"].endswith("publisert"):
                continue
            aimset = _get(f"kompetansemaalsett-lk20/{ks['kode']}")
            lv = _level(aimset)
            for km in aimset.get("kompetansemaal") or []:
                aim = _get(f"kompetansemaal-lk20/{km['kode']}")
                en = _eng(aim["tittel"])
                if not en or lv is None:
                    missing += 1
                    continue
                pre = c["kode"][:3]
                field = FIELD[pre]
                if pre == "NAT":
                    for pat, f in SCIENCE:
                        if re.search(pat, en, re.I):
                            field = f
                            break
                topics.append({"code": km["kode"], "curriculum_code": c["kode"], "subject": _eng(c["tittel"]),
                               "stage": ks.get("tittel"), "isced_level": lv, "field": field, "topic": en})
    return {"curricula": [c["kode"] for c in use], "topics": topics, "aims_left_out_no_english_or_stage": missing}


def build(fetch: bool = False) -> dict:
    r = collect(fetch)
    seen, topics = set(), []
    for t in r["topics"]:                      # the same aim can be reused by two curricula: keep it once
        if t["code"] in seen:
            continue
        seen.add(t["code"])
        topics.append(t)
    doc = {"curriculum": "Norway: national curricula LK20 (English versions), competence aims", "country": "NO",
           "publisher": "Norwegian Directorate for Education and Training (Udir)", "licence": "Norwegian Licence for Open Government Data (NLOD)",
           "required_notice": ATTRIBUTION, "source_document": {"api": API, "curricula": r["curricula"],
                                                               "retrieved_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "official English texts of the aims (no paraphrase)",
           "aims_left_out_no_english_or_stage": r["aims_left_out_no_english_or_stage"], "topics": topics}
    (ROOT / "data" / "curricula" / "no_lk20.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"curricula": len(r["curricula"]), "topics": len(topics), "left_out": r["aims_left_out_no_english_or_stage"],
            "by_level": {L: sum(t["isced_level"] == L for t in topics) for L in (1, 2, 3)}}


if __name__ == "__main__":
    print(build("--fetch" in sys.argv))
