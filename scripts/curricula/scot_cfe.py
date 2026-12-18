# Vidya Open: Scotland's Curriculum for Excellence experiences and outcomes as a topic map (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Source: the eight English "experiences and outcomes" documents of Education Scotland (education.gov.scot, robots.txt
allows them; terms of use: Crown copyright, re-use under the Open Government Licence). Statements are kept as published
with their official codes (for example SCN 1-01a), with the required attribution.

Rule (fixed before linking): one topic per coded statement. The words of a statement are read from the PDF table by
column (Early, First, Second, Third, Fourth), so statements in neighbouring columns are not mixed. Level from the code:
0 (early) -> ISCED 0; 1 and 2 (first, second) -> ISCED 1; 3 and 4 (third, fourth) -> ISCED 2. Field by curriculum area
(sciences by organiser). A statement shared by two codes is kept once with both codes. Statements that span two columns in the PDF cannot be read
reliably this way: a statement with a line whose words run from one column into the next without the column gap, or
text that starts in lower case, holds pieces of codes or has fewer than 6 words, is left out and counted. Words are given
to a column by their left edge against the column's line start (revision of 18 Dec 23:10, after one-letter words at line
starts were found in the neighbouring column).

Usage: python3 scripts/curricula/scot_cfe.py   (reads the PDFs saved in data/_cache/curricula_src/scot/)
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "curricula_src" / "scot"
BASE = "https://education.gov.scot/media/"
DOCS = {"sciences-eo": ("hpidflxa", "sciences", "0511"), "numeracy-maths-eo": ("sz2lnh1g", "numeracy and mathematics", "0541"),
        "social-studies-eo": ("rh3fq1gi", "social studies", "0222"), "technologies-es-os": ("nqgj0egw", "technologies", "0613"),
        "expressive-arts-eo": ("ogyjyehk", "expressive arts", "0213"), "health-and-wellbeing-eo": ("5p4dvqvm", "health and wellbeing", "0912"),
        "rme-eo": ("hg0nltic", "religious and moral education", "0221"), "literacy-english-eo": ("qhxmxnfq", "literacy and English", "0232")}
PREFIX_FIELD = {"SCN": None, "MNU": "0541", "MTH": "0541", "SOC": None, "TCH": "0613", "EXA": "0213", "ART": "0213", "DAN": "0215",
                "DRA": "0215", "MUS": "0215", "HWB": "0912", "RME": "0221", "LIT": "0232", "ENG": "0232"}
SOC_FIELD = {"01": "0222", "02": "0222", "03": "0222", "04": "0222", "05": "0222", "06": "0222", "07": "0532", "08": "0532",
             "09": "0532", "10": "0532", "11": "0532", "12": "0532", "13": "0532", "14": "0532", "15": "0312", "16": "0312",
             "17": "0312", "18": "0312", "19": "0311", "20": "0311", "21": "0311", "22": "0311"}
CODE = r"[A-Z]{3,4} [0-4]-\d{2}[a-z]"
COLS = ["Early", "First", "Second", "Third", "Fourth"]
ATTRIBUTION = ("© Crown copyright. Education Scotland, Curriculum for Excellence experiences and outcomes. Re-used under the "
               "Open Government Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).")


def _science_field(code: str) -> str:
    n = int(code.split("-")[1][:2])
    if n <= 3 or 12 <= n <= 14:
        return "0511" if n not in (5, 6) else "0532"
    if 4 <= n <= 6:
        return "0533" if n != 6 else "0532"
    if 7 <= n <= 11:
        return "0533"
    if 15 <= n <= 19:
        return "0531"
    return "0511"


def _level(code: str) -> int:
    d = int(code.split(" ")[1][0])
    return 0 if d == 0 else (1 if d <= 2 else 2)


def statements(pdf_path: Path) -> list[dict]:
    import pdfplumber
    out = []
    with pdfplumber.open(pdf_path) as pdf:
        for pg in pdf.pages:
            words = pg.extract_words(use_text_flow=False, keep_blank_chars=False)
            heads = {w["text"]: w for w in words if w["text"] in COLS}
            if len(heads) < 3:
                continue
            cs = sorted(((h["x0"] + h["x1"]) / 2, name) for name, h in heads.items())   # column labels are centred
            head_bottom = max(h["bottom"] for h in heads.values())
            edges = [cs[0][0] - (cs[1][0] - cs[0][0]) / 2] + [(cs[i][0] + cs[i + 1][0]) / 2 for i in range(len(cs) - 1)]
            def col(w):
                xm = (w["x0"] + w["x1"]) / 2
                c = None
                for e, (_, name) in zip(edges, cs):
                    if xm >= e:
                        c = name
                return c
            body = [w for w in words if w["top"] > head_bottom and col(w)]
            # Column text is left-aligned while the labels are centred, so a one-letter word ("I") at the start of a
            # line can have its middle left of the label edge. Assign words by their left edge against each column's
            # line start (the smallest left edge shared by at least two words of that column).
            starts = []
            for _, name in cs:
                xs = [round(w["x0"], 1) for w in body if col(w) == name]
                rep = sorted(x for x in set(xs) if xs.count(x) >= 2)
                if rep:
                    starts.append((rep[0], name))
            starts.sort()
            def col2(w):
                c = None
                for x, name in starts:
                    if w["x0"] >= x - 1.0:
                        c = name
                return c or col(w)
            percol: dict[str, list] = {}
            for w in body:
                percol.setdefault(col2(w), []).append(w)
            # A statement printed across two columns cannot be split by column: on such a line the last word of one
            # column and the first word of the next are only a word space apart. Words of those lines are marked, and
            # a statement holding a marked word is left out (counted as unreadable).
            order = [name for _, name in starts]
            span = set()
            for i in range(1, len(order)):
                for w in percol.get(order[i], []):
                    for v in percol.get(order[i - 1], []):
                        if abs(v["top"] - w["top"]) < 2 and 0 <= w["x0"] - v["x1"] < 6:
                            span |= {id(v), id(w)}
            for ws in percol.values():
                for w in ws:
                    if id(w) in span:
                        w["text"] = "\u2063" + w["text"]
            for c, ws in percol.items():
                ws.sort(key=lambda w: (round(w["top"] / 3), w["x0"]))
                text = " ".join(w["text"] for w in ws)
                text = re.sub(r"(" + CODE + r")\s*/\s*(?=" + CODE + ")", r"\1 / ", text)
                pos = 0
                for m in re.finditer(r"((?:" + CODE + r")(?:\s*/\s*" + CODE + r")*)", text):
                    st = text[pos:m.start()].strip(" .;")
                    pos = m.end()
                    codes = re.findall(CODE, m.group(1))
                    ok = len(st.split()) >= 6 and st[:1].isupper() and not re.search(r"\d-\d{2}[a-z]|(^|\s)/(\s|$)|\u2063", st)
                    st = re.sub(r"(?<=[a-z][.,;])\d\b", "", st)        # footnote numbers ("learn.3")
                    out.append({"codes": codes, "column": c, "statement": re.sub(r"\s+", " ", st.replace("\u2063", "")), "readable": ok})
    return out


def build() -> dict:
    topics, pages, left_out = [], [], {}
    for name, (mid, area, field) in DOCS.items():
        f = SRC / f"{name}.pdf"
        pages.append({"url": f"{BASE}{mid}/{name}.pdf", "sha256": hashlib.sha256(f.read_bytes()).hexdigest()})
        seen = set()
        allst = statements(f)
        unread = {c for s in allst if not s["readable"] for c in s["codes"]} - {c for s in allst if s["readable"] for c in s["codes"]}
        left_out[area] = sorted(unread)
        for s in (x for x in allst if x["readable"]):
            key = tuple(s["codes"])
            if key in seen:
                continue
            seen.add(key)
            code = s["codes"][0]
            pre = code.split(" ")[0]
            fld = PREFIX_FIELD.get(pre) or field
            if pre == "SCN":
                fld = _science_field(code)
            if pre == "SOC":
                fld = SOC_FIELD.get(code.split("-")[1][:2], "0222")
            if pre == "EXA":                                  # expressive arts: 01 performing, 02-07 art and design, 08-19 dance, drama, music
                fld = "0213" if 2 <= int(code.split("-")[1][:2]) <= 7 else "0215"
            topics.append({"code": " / ".join(s["codes"]), "area": area, "isced_level": _level(code), "field": fld,
                           "topic": s["statement"]})
    doc = {"curriculum": "Scotland: Curriculum for Excellence, experiences and outcomes (early to fourth level)", "country": "GB-SCT",
           "publisher": "Education Scotland", "licence": "Open Government Licence v3.0 (Crown copyright)", "required_notice": ATTRIBUTION,
           "source_document": {"pages": pages, "index": "https://education.gov.scot/curriculum-for-excellence/experiences-and-outcomes/"},
           "rule": __doc__.split("Rule (fixed before linking): ")[1].split("\n\nUsage")[0].replace("\n", " "),
           "status": "exploratory (plan 6e, E4)", "written_by": "machine-extracted statements as published (no paraphrase)",
           "codes_left_out_unreadable_layout": left_out, "topics": topics}
    (ROOT / "data" / "curricula" / "scot_cfe.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"topics": len(topics), "codes_left_out": sum(len(v) for v in left_out.values()), "by_area": {a: sum(t["area"] == a for t in topics) for _, a, _ in DOCS.values()}}


if __name__ == "__main__":
    print(build())
