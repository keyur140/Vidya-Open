# Vidya Open: ESCO knowledge concepts as a topic map for ISCED levels 4 and 5 (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: ESCO (European Skills, Competences, Qualifications and Occupations), European Commission, CC BY 4.0, read
through its public API (https://ec.europa.eu/esco/api). ESCO files every "knowledge" concept under an ISCED-F 2013
detailed field, the same classification Vidya Open uses, so the field is ESCO's own.

Rule (fixed before linking): one topic per ESCO knowledge concept found under an ISCED-F detailed field, including the
narrower concepts below it. Level: knowledge filed under vocational fields (07, 08, 10 and 0211, 0212, 0214, 0415,
0416, 0417, 0721) -> ISCED 4; all others -> ISCED 5. Topic text = preferred label + ESCO description.

Usage: python3 scripts/curricula/esco_knowledge.py [--fetch]   (answers cached in data/_cache/curricula_src/esco/)
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "esco"
OUT = ROOT / "data" / "curricula" / "esco_knowledge.json"
API = "https://ec.europa.eu/esco/api/resource/"
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
VOC = ("07", "08", "10", "0211", "0212", "0214", "0415", "0416", "0417", "0721")
ATTRIBUTION = "ESCO classification, European Commission, https://esco.ec.europa.eu, CC BY 4.0."


def get(kind: str, uri: str) -> dict:
    f = SRC / (hashlib.sha1(f"{kind}|{uri}".encode()).hexdigest() + ".json")
    if f.exists():
        return json.loads(f.read_text(encoding="utf-8"))
    url = API + kind + "?" + urllib.parse.urlencode({"uri": uri, "language": "en"})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r:
                data = r.read()
            break
        except Exception:                                      # noqa: BLE001
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))
    time.sleep(0.2)
    SRC.mkdir(parents=True, exist_ok=True)
    f.write_bytes(data)
    return json.loads(data)


def main() -> None:
    boxes = json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["boxes"]
    fields = sorted({b["field"] for b in boxes})
    topics, seen = [], set()
    for fc in fields:
        try:
            g = get("concept", f"http://data.europa.eu/esco/isced-f/{fc}")
        except Exception as ex:                                # noqa: BLE001
            print(fc, "no ESCO group:", ex)
            continue
        queue = [x["uri"] for x in (g.get("_links", {}).get("narrowerSkill") or [])]
        while queue:
            u = queue.pop(0)
            if u in seen:
                continue
            seen.add(u)
            try:
                s = get("skill", u)
            except Exception as ex:                            # noqa: BLE001
                print("skipped (server error):", u, ex)
                continue
            links = s.get("_links", {})
            queue += [x["uri"] for x in (links.get("narrowerSkill") or [])]
            label = (s.get("preferredLabel") or {}).get("en") or s.get("title", "")
            desc = ((s.get("description") or {}).get("en") or {}).get("literal", "") if isinstance((s.get("description") or {}).get("en"), dict) else ""
            topics.append({"code": "ESCO-" + u.rsplit("/", 1)[-1][:13], "uri": u, "isced_level": 4 if fc.startswith(VOC) else 5, "field": fc,
                           "label": label, "topic": (label + ". " + desc).strip()})
        print(fc, len(topics), flush=True)
    out = {"curriculum": "ESCO knowledge concepts (levels 4 and 5)", "country": "EU", "publisher": "European Commission (ESCO)",
           "licence": "CC BY 4.0", "required_notice": ATTRIBUTION, "source_document": {"api": API, "retrieved_utc": "2026-12-18"},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "ESCO labels and descriptions (CC BY 4.0)",
           "topics_by_level": dict(Counter(t["isced_level"] for t in topics)), "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(topics), "topics", out["topics_by_level"])


if __name__ == "__main__":
    sys.exit(main())
