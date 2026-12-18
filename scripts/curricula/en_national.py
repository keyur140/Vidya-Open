# Vidya Open: England's national curriculum (key stages 1 to 4) as a topic map (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: the twelve subject programmes of study in the collection "National curriculum" on GOV.UK (Department for
Education), read through the GOV.UK content API (www.gov.uk/api/content/...), robots.txt checked, honest User-Agent.
Licence: Open Government Licence v3.0, which allows copying and adapting with attribution. So each topic keeps the
statutory statements as published (no paraphrase) and the required attribution is stored in the file.

Rule (fixed before linking): a topic is one heading of a programme of study (for example "Year 3 · Number - fractions")
with the statutory statements listed under it; statements with no heading of their own are one topic each. "Notes and guidance (non-statutory)" and the general parts (purpose of
study, aims, attainment targets, introduction, working scientifically/mathematically) are left out. Level: years 1-6 and
key stages 1-2 -> ISCED 1; key stage 3 -> ISCED 2; key stage 4 -> ISCED 3. Field: by subject (science and maths by heading).

Usage: python3 scripts/curricula/en_national.py [--fetch]   (without --fetch it reads the saved pages in data/_cache/curricula_src/en_nc/)
"""
from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "en_nc"  # page copies stay out of the repository (addresses + SHA-256 only)
UA = "VidyaOpen/0.1 (open-science education research; https://orcid.org/0009-0008-5261-043X)"
COLLECTION = "/government/collections/national-curriculum"
ATTRIBUTION = ("Contains public sector information licensed under the Open Government Licence v3.0 "
               "(https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). "
               "Source: Department for Education, National curriculum in England, www.gov.uk.")
SUBJECT_FIELD = {"english": "0232", "mathematics": "0541", "science": "0511", "art-and-design": "0213",
                 "citizenship": "0312", "computing": "0613", "design-and-technology": "0715", "geography": "0532",
                 "history": "0222", "languages": "0231", "music": "0215", "physical-education": "1014"}
SCIENCE_FIELD = [(r"chemistry|material|rock|state|matter|atom|reaction|periodic|substance|mixture", "0531"),
                 (r"physic|force|magnet|light|sound|electric|energy|earth and space|space|motion|wave|radioactiv", "0533"),
                 (r"plant|animal|living|habitat|evolution|inheritance|cell|organism|biolog|ecosystem|genetic|health", "0511")]
SKIP = re.compile(r"^(purpose of study|aims|attainment targets?|introduction|information and communication|spoken language|"
                  r"school curriculum|notes and guidance|working (scientifically|mathematically)|develop fluency|reason mathematically|"
                  r"solve problems|subject content|pupils should be taught|key stage \d+ - years|lower key stage|upper key stage|"
                  r"spoken language - years|non-statutory|programme of study for key stage \d$)", re.I)


def _get(url: str) -> bytes:
    r = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60)
    time.sleep(2)
    return r.read()


def fetch() -> None:
    SRC.mkdir(parents=True, exist_ok=True)
    coll = json.loads(_get("https://www.gov.uk/api/content" + COLLECTION))
    man = {"collection": COLLECTION, "retrieved_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "pages": []}
    for doc in coll["links"]["documents"]:
        if "programmes-of-study" not in doc["base_path"] and "progammes-of-study" not in doc["base_path"]:
            continue
        pub = json.loads(_get("https://www.gov.uk/api/content" + doc["base_path"]))
        for a in pub["details"].get("attachments", []):
            if a.get("attachment_type") != "html":
                continue
            d = json.loads(_get("https://www.gov.uk/api/content" + a["url"]))
            body = d["details"].get("body", "").encode("utf-8")
            name = a["url"].rsplit("/", 1)[1]
            (SRC / f"{name}.html").write_bytes(body)
            man["pages"].append({"url": "https://www.gov.uk" + a["url"], "file": f"{name}.html", "sha256": hashlib.sha256(body).hexdigest(),
                                 "public_updated_at": d.get("public_updated_at")})
    (SRC / "manifest.json").write_text(json.dumps(man, indent=1) + "\n", encoding="utf-8")


def _text(s: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def _subject(name: str) -> str:
    for k in SUBJECT_FIELD:
        if f"-{k}-pro" in name or f"-{k}-progammes" in name:
            return k
    raise KeyError(name)


def _level(stage: str) -> int | None:
    s = stage.lower()
    m = re.search(r"year (\d+)", s)
    if m:
        return 1 if int(m.group(1)) <= 6 else (2 if int(m.group(1)) <= 9 else 3)
    if "key stage 1" in s or "key stage 2" in s or "years 1" in s:
        return 1
    if "key stage 3" in s:
        return 2
    if "key stage 4" in s:
        return 3
    return None


def parse(name: str, body: str) -> list[dict]:
    subj = _subject(name)
    toks = re.split(r"(<h[2-4][^>]*>.*?</h[2-4]>)", body, flags=re.S)
    stage, head, skip_block, rows, cur = "", "", False, [], None
    for t in toks:
        m = re.match(r"<(h[2-4])[^>]*>(.*?)</\1>", t, flags=re.S)
        if m:
            lvl, title = m.group(1), _text(m.group(2))
            if lvl == "h2" or re.match(r"(key stage \d|year \d|lower key stage|upper key stage)", title, re.I):
                if _level(title) is not None:
                    stage, skip_block = title, False     # statements straight under a key-stage heading count (small subjects)
                else:
                    skip_block = True
                head = ""
                continue
            skip_block = bool(SKIP.match(title))
            head = "" if skip_block else title
            cur = None
            continue
        if skip_block or not stage:
            continue
        items = [_text(x) for x in re.findall(r"<li>(.*?)</li>", t, flags=re.S)]
        items = [x for x in items if len(x.split()) >= 3]
        if not items:
            continue
        key = (stage, head or "general")
        if cur is None or cur["key"] != key:
            cur = {"key": key, "items": []}
            rows.append(cur)
        cur["items"] += items
    out = []
    for r in rows:
        stage, head = r["key"]
        field = SUBJECT_FIELD[subj]
        if subj == "science":
            for pat, f in SCIENCE_FIELD:
                if re.search(pat, head + " " + " ".join(r["items"][:3]), re.I):
                    field = f
                    break
        if subj == "mathematics" and re.search(r"statistic|probabilit", head, re.I):
            field = "0542"
        parts = [(head, r["items"])] if head != "general" else [("", [x]) for x in r["items"]]   # no heading: one topic per statement
        for h, items in parts:
            out.append({"subject": subj.replace("-", " "), "stage": stage, "heading": h, "isced_level": _level(stage),
                        "field": field, "topic": (f"{h}: " if h else "") + " ".join(items), "statements": len(items)})
    return out


def build() -> dict:
    man = json.loads((SRC / "manifest.json").read_text(encoding="utf-8"))
    topics = []
    for p in man["pages"]:
        topics += parse(p["file"], (SRC / p["file"]).read_text(encoding="utf-8"))
    for i, t in enumerate(topics, 1):
        t["code"] = f"EN-NC-{i:03d}"
    doc = {"curriculum": "England: National curriculum, key stages 1 to 4 (programmes of study)", "country": "GB-ENG",
           "publisher": "Department for Education (England)", "licence": "Open Government Licence v3.0",
           "required_notice": ATTRIBUTION, "source_document": {"collection": "https://www.gov.uk" + COLLECTION,
                                                               "retrieved_utc": man["retrieved_utc"], "pages": man["pages"]},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted statutory statements (no paraphrase)",
           "topics": topics}
    out = ROOT / "data" / "curricula" / "en_national.json"
    out.write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"topics": len(topics), "by_level": {L: sum(t["isced_level"] == L for t in topics) for L in (1, 2, 3)}}


if __name__ == "__main__":
    if "--fetch" in sys.argv:
        fetch()
    print(build())
