# Vidya Open: Alberta (Canada) programs of study as a topic map, from the curriculum site's published JSON (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: Alberta Education, programs of study as published on https://curriculum.learnalberta.ca (JSON files under
/cdn/pos/json/<code>.json, listed by the site's own index; robots.txt of the site names only its sitemap).
The licence of the outcome text is NOT confirmed, so the official wording is kept only in the local cache
(data/_cache/curricula_src/ab/topics_text.json, never committed). The committed map holds codes, course names, levels,
fields and the address of each program, nothing more. Lessons written for these topics use their own wording.

Rule (fixed before linking): a topic is a unit of lesson size. In career, technology, apprenticeship and Green Certificate
programs (CTS, CTA, CTD, GRE) one topic per course (each is a short course on one subject, e.g. "Boiler Operation"); in the
other programs one topic per unit of a course (e.g. "Grade 8, Unit C: Light and Optical Systems"). The outcomes of the
course or unit are kept, in the cache only, as the topic's detail. Units with a generic title only ("Outcome 1",
"Program of Studies", "Objectives") are folded into their course. Project, practicum and work-experience courses
have no topic of their own and are left out.
Left out: second-language programs (French, other languages, ESL), Knowledge and Employability copies of the same courses,
career-transition and off-campus programs, special projects.
Level: a course titled "Kindergarten" -> ISCED 0; grades 1-6 -> 1; 7-9 -> 2; 10-12 and senior high courses -> 3;
apprenticeship (CTA) and Green Certificate (GRE) courses, which follow the first period of a trade, -> 4.

Usage: python3 scripts/curricula/ab_pos.py   (reads the cache written by the download of the program files)
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "ab"
OUT = ROOT / "data" / "curricula" / "ab_pos.json"
TEXT = SRC / "topics_text.json"
URL = "https://curriculum.learnalberta.ca/cdn/pos/json/{}.json"
SKIP = ("OLA", "OLC", "LANFRA", "LANKEF", "LANESL", "OFF", "OTH", "CTSCTR")
FIELD = {"CTAABA": "0716", "CTAAEA": "0716", "CTABAK": "0721", "CTACKA": "1013", "CTACMA": "0722", "CTACRA": "0732",
         "CTACTA": "0714", "CTAHEA": "0716", "CTAHSA": "1012", "CTAISA": "0714", "CTALGA": "0812", "CTAMWA": "0715",
         "CTAPDA": "0732", "CTAPLA": "0732", "CTAPTA": "0416", "CTDCJS": "1032", "CTDPEN": "0713", "CTF": "0417",
         "CTSAGR": "0811", "CTSCCS": "0922", "CTSCOM": "0211", "CTSCON": "0732", "CTSCOS": "1012", "CTSCSE": "0613",
         "CTSDES": "0212", "CTSELT": "0713", "CTSENS": "0521", "CTSENT": "0413", "CTSEST": "1012", "CTSFAB": "0715",
         "CTSFAS": "0723", "CTSFIN": "0411", "CTSFOD": "1013", "CTSFOR": "0821", "CTSHCS": "0913", "CTSHSS": "0923",
         "CTSINF": "0611", "CTSLGS": "0421", "CTSLOG": "1041", "CTSMAM": "0414", "CTSMEC": "0716", "CTSNET": "0612",
         "CTSPRS": "0724", "CTSREC": "1014", "CTSTOU": "1015", "CTSWLD": "0522", "ENV": "0521", "ETH8": "0223",
         "FAR": "0213", "FARDMA": "0215", "FARGEN": "0215", "FARIST": "0215", "FARCRL": "0215", "GRE": "0811",
         "GREGRE": "0812", "HEALTH": "0031", "LANENG": "0232", "MAT": "0541", "PDECLM": "0031", "PDEPHY": "1014",
         "SCIBIO": "0511", "SCICEM": "0531", "SCIPHY": "0533", "SCI": "0511", "SSCANT": "0314", "SSCECO": "0311",
         "SSCGEO": "0532", "SSCHIS": "0222", "SSCPHI": "0223", "SSCPOL": "0312", "SSCPSY": "0313", "SSCREL": "0221",
         "SSCSOC": "0314", "SSCABO": "0222", "SSS": "0312"}
SCIENCE = [(r"chemi|substance|atom|molecul|reaction|acid|periodic|solution|compound", "0531"),
           (r"energy|force|motion|electric|light|sound|wave|radiation|planet|solar system|universe|space|magnet|heat", "0533"),
           (r"weather|climate|earth|geolog|rock|landscape|soil", "0532")]


def plain(h: str) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", " ", h or ""))
    t = re.sub(r"\s+", " ", t).strip()
    t = re.sub(r"^(It is expected that students will|Students will|The student will|Students are expected to)\s*:\s*", "", t, flags=re.I)
    t = re.sub(r"\s*\[(?:[A-Z]{1,3}(?:, ?[A-Z]{1,3})*|ICT:[^\]]*)\]", "", t)
    return t.strip(" ;")


def field_of(pos: str, text: str) -> str:
    for k in sorted(FIELD, key=len, reverse=True):
        if pos.startswith(k):
            f = FIELD[k]
            if k in ("SCI",) or pos.startswith("SCIGEN") or pos.startswith("SCIKAE"):
                for rx, code in SCIENCE:
                    if re.search(rx, text, re.I):
                        return code
            return f
    return ""


def level_of(pos: str, course_title: str) -> int:
    if pos.startswith(("CTA", "GRE")):
        return 4
    m = re.search(r"\b(Kindergarten|Grade (\d+))\b", course_title or "")
    if m:
        if m.group(1) == "Kindergarten":
            return 0
        g = int(m.group(2))
        return 1 if g <= 6 else 2 if g <= 9 else 3
    if re.search(r"_(16|13|46|K6)$", pos):
        return 1
    if re.search(r"_(79|89|8)$", pos) or pos in ("ETH8", "CTF"):
        return 2
    return 3


def cts_outcomes(h: str) -> list[tuple[str, list[str]]]:
    """Numbered outcomes ("1. demonstrate ...") with their sub-points ("1.1 describe ...")."""
    parts = [plain(x) for x in re.split(r"</div>|</li>|</p>", h or "")]
    out: list[tuple[str, list[str]]] = []
    for p in parts:
        if re.match(r"^\d+\.\s+\S", p):
            out.append((re.sub(r"^\d+\.\s+", "", p), []))
        elif re.match(r"^\d+\.\d+\s+\S", p) and out:
            out[-1][1].append(re.sub(r"^\d+\.\d+\s+", "", p))
    return out


def main() -> None:
    names = {x["code"]: x["name"]["en-ca"] for x in json.loads((SRC / "subject-areas.json").read_text(encoding="utf-8"))}
    courses = {x["id"]: (x.get("fullName") or x.get("shortName") or {}).get("en-ca", "") for x in json.loads((SRC / "catalogue-courses.json").read_text(encoding="utf-8"))}
    pos_list = [p for p in (SRC / "pos.txt").read_text().split() if not p.startswith(SKIP) and "_KAE" not in p and "KAE_" not in p and not re.match(r"^[A-Z]+KAE", p)]
    topics, texts, programs, left = [], {}, [], {}
    for pos in pos_list:
        f = SRC / f"{pos}.json"
        if not f.exists() or f.stat().st_size < 100:
            left[pos] = "file missing"
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        n0 = len(topics)
        voc = pos.startswith(("CTS", "CTA", "CTD", "GRE"))
        for c in d.get("courses") or []:
            code = c.get("courseCode") or ""
            ctitle = courses.get(code) or (c.get("title") or {}).get("en-ca") or code
            ctitle = re.sub(r"^[A-Z]{3}\d{4}:\s*", "", ctitle).strip()
            lv = level_of(pos, (c.get("title") or {}).get("en-ca") or ctitle)
            units: list[tuple[str, list[str]]] = []
            for t in c.get("topics") or []:
                tname = plain((t.get("title") or {}).get("en-ca", ""))
                body: list[str] = []
                for g in t.get("generalOutcomes") or []:
                    sos = g.get("specificOutcomes") or []
                    body += [plain((s.get("content") or {}).get("en-ca", "")) for s in sos] or [plain((g.get("content") or {}).get("en-ca", ""))]
                if not body:
                    body = [h + (": " + "; ".join(subs) if subs else "") for h, subs in cts_outcomes((t.get("content") or {}).get("en-ca", ""))]
                    body = body or [plain((t.get("content") or {}).get("en-ca", ""))]
                body = [b for b in body if len(b.split()) >= 3 and not re.match(r"(?i)(students will be encouraged|appreciate|demonstrate basic competencies|create a transitional strategy)", b)]
                generic = (not tname) or re.match(r"(?i)^(outcome|prescribed general outcome|program of studies|general outcome|specific outcome|objective|rationale|overview|learning outcome|the learning process|learning process)s?\b", tname)
                if voc or generic:
                    if units and units[-1][0] == ctitle:
                        units[-1][1].extend(body)
                    else:
                        units.append((ctitle, body))
                else:
                    units.append((f"{ctitle}: {tname}" if ctitle and not re.match(r"(?i)grade|kindergarten", ctitle) else f"{ctitle}, {tname}", body))
            for k, (title, body) in enumerate(units, 1):
                if (not body and not voc) or re.search(r"(?i)\b(project|practicum|internship|work experience|special projects)\b", title):
                    continue                                   # project and practicum courses apply other courses; no topic of their own
                gm = re.match(r"(?i)^(grade \d+|kindergarten)(?:,\s*(.*))?$", title)
                if gm:                                         # a grade alone is not a topic name: give the program
                    title = f"{names.get(pos, pos)}: {gm.group(2)} ({gm.group(1)})" if gm.group(2) else f"{names.get(pos, pos)} ({gm.group(1)})"
                tc = f"AB-{code}-{k}"
                text = title + ". " + " ".join(body)
                texts[tc] = text[:4000]
                topics.append({"code": tc, "program": pos, "program_name": names.get(pos, pos), "course": code, "label": title[:120],
                               "isced_level": lv, "field": field_of(pos, text)})
        programs.append({"code": pos, "name": names.get(pos, pos), "url": URL.format(pos), "sha256": __import__("hashlib").sha256(f.read_bytes()).hexdigest(),
                         "topics": len(topics) - n0})
    topics = [t for t in topics if t["field"]]
    TEXT.write_text(json.dumps(texts, ensure_ascii=False, indent=0), encoding="utf-8")
    from collections import Counter
    out = {"curriculum": "Alberta (Canada): programs of study, kindergarten to grade 12, incl. career and technology studies",
           "country": "CA-AB", "publisher": "Alberta Education", "licence": "not confirmed: official wording kept in the local cache only",
           "source_document": {"site": "https://curriculum.learnalberta.ca", "retrieved_utc": "2026-12-18", "programs": programs,
                               "programs_left_out": left},
           "text_in_cache": "data/_cache/curricula_src/ab/topics_text.json",
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted codes and levels; no outcome text committed",
           "topics_by_level": dict(sorted(Counter(t["isced_level"] for t in topics).items())),
           "topics": topics}
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(programs), "programs,", len(topics), "topics", out["topics_by_level"], "left out:", left)


if __name__ == "__main__":
    sys.exit(main())
