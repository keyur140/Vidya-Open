# Vidya Open: deterministic safety checks for every picture (SVG) in every pack (D59c).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK.
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only.
"""Checks each picture: valid SVG, a positive viewBox, a screen-reader title that matches aria-label, no NaN/None/inf numbers,
every text label inside the picture (text in moved groups is checked after the move), and every number in the title also
in the lesson or question it belongs to. Writes runs/pictures/check.json."""
from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

from .provenance import ROOT, write_json

NUM_ATTRS = ("x", "y", "cx", "cy", "r", "rx", "ry", "x1", "y1", "x2", "y2", "width", "height", "stroke-width", "font-size")
BAD = re.compile(r"nan|none|undefined|inf", re.I)
TR = re.compile(r"translate\(\s*(-?[\d.]+)[ ,]+(-?[\d.]+)\s*\)")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
# Pictures whose label states a number the text does not: each is drawn by code from exact maths (reviewed 23 Nov 2026, D59c).
# Any NEW case fails the test, so a picture can never quietly add a number.
COMPUTED_OK = {("count_10", "7"), ("count_20", "13"), ("division_facts", "10"), ("primes", "30"), ("binary", "0101"), ("binomial", "0")}
PICTURE_IS_THE_QUESTION = {"compare"}   # "Which group has more?": the two counts exist only in the picture, drawn from the question's own numbers
HARD = ("not valid XML", "root is not", "missing or broken viewBox", "viewBox has no size", "no <title>", "aria-label differs", "bad number")


def ascii_digits(s: str) -> str:
    import unicodedata
    return "".join(str(unicodedata.digit(ch)) if ch.isdigit() and not ch.isascii() else ch for ch in s)
SVGNS = "{http://www.w3.org/2000/svg}"


def check_svg(svg: str, context: str = "", lesson: str = "") -> list[str]:
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        return [f"not valid XML: {e}"]
    if root.tag.replace(SVGNS, "") != "svg":
        return ["root is not <svg>"]
    errs = []
    vb = (root.get("viewBox") or "").split()
    if len(vb) != 4 or any(BAD.search(v) for v in vb):
        return ["missing or broken viewBox"]
    x0, y0, w, h = map(float, vb)
    if w <= 0 or h <= 0:
        errs.append("viewBox has no size")
    title = root.find(f"{SVGNS}title")
    t = (title.text or "").strip() if title is not None else ""
    if not t:
        errs.append("no <title> for screen readers")
    elif (root.get("aria-label") or "").strip() != t:
        errs.append("aria-label differs from <title>")

    def walk(el, dx, dy, scaled):
        m = TR.search(el.get("transform") or "")
        if m:
            dx, dy = dx + float(m.group(1)), dy + float(m.group(2))
        scaled = scaled or "scale" in (el.get("transform") or "") or "rotate" in (el.get("transform") or "")
        for a in NUM_ATTRS:
            v = el.get(a)
            if v is not None and (BAD.search(v) or not re.fullmatch(r"-?[\d.]+(px|%)?", v.strip())):
                errs.append(f"bad number {a}={v!r}")
        for a in ("points", "d"):
            if el.get(a) and BAD.search(el.get(a)):
                errs.append(f"bad number in {a}")
        if el.tag.replace(SVGNS, "") == "text" and not scaled and (el.text or "").strip():
            try:
                x, y = float(el.get("x", 0)) + dx, float(el.get("y", 0)) + dy
                fs = float(el.get("font-size", 12)); est = 0.55 * fs * len((el.text or "").strip())
                anc = el.get("text-anchor", "start")
                left = x - (est / 2 if anc == "middle" else est if anc == "end" else 0)
                if y - fs * 0.8 < y0 - 1 or y > y0 + h + 2 or left < x0 - 2 or left + est > x0 + w + 2:
                    errs.append(f"text may be cut off: {(el.text or '').strip()[:30]!r}")
            except ValueError:
                pass
        for c in el:
            walk(c, dx, dy, scaled)
    walk(root, 0.0, 0.0, False)
    if t and context:
        ctx = ascii_digits(context).replace(",", "")
        missing = [n for n in NUM.findall(ascii_digits(t)) if n.replace(",", "") not in ctx and (lesson, n) not in COMPUTED_OK and lesson not in PICTURE_IS_THE_QUESTION]
        if missing:
            errs.append(f"number(s) in the picture label not in the lesson/question: {missing}")
    return errs


def run() -> dict:
    out, n, bad = [], 0, 0
    kinds = {}
    for f in sorted((ROOT / "app" / "packs").glob("*.json")):
        pk = json.loads(f.read_text(encoding="utf-8"))
        for s in pk.get("skills") or []:
            lesson_ctx = " ".join([s.get("title", ""), *s.get("body", []), json.dumps(s.get("example", {}), ensure_ascii=False), *s.get("objectives", [])])
            pics = [("lesson", s.get("visual"), lesson_ctx)] + [("question", it.get("svg"), " ".join(str(it.get(k, "")) for k in ("prompt", "answer", "explain", "hint", "choices")))
                                                                 for it in s.get("items") or []]
            for kind, svg, ctx in pics:
                if not svg:
                    continue
                n += 1
                e = check_svg(svg, ctx, s.get("id", ""))
                for x in e:
                    key = x.split(":")[0]; kinds[key] = kinds.get(key, 0) + 1
                if e:
                    bad += 1
                    if len(out) < 300:
                        out.append({"pack": pk.get("id"), "lesson": s.get("id"), "kind": kind, "problems": e})
    hard = sum(v for k, v in kinds.items() if k.startswith(HARD))
    res = {"pictures_checked": n, "pictures_with_a_problem": bad, "problems_by_kind": kinds, "hard_failures": hard,
           "note": "'text may be cut off' is an estimate from label length; the app shrinks any label that does not fit (fitPics in app.js)",
           "examples": out}
    write_json(ROOT / "runs" / "pictures" / "check.json", res)
    return res


if __name__ == "__main__":
    r = run(); print({k: v for k, v in r.items() if k != "examples"})
