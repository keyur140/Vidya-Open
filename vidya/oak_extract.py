# Vidya Open: Oak National Academy lessons -> structured records (decision D35)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Oak National Academy (the UK Department for Education's curriculum body) publishes each lesson with its year group, key
stage, learning outcome, key learning points, keywords, common misconceptions and starter / exit quizzes with the correct
answers marked. Each page states: "licensed on Open Government Licence version 3.0 except where otherwise stated".

This reads the pages already saved by the polite crawler (vidya/sources3/govsources.py) and keeps only TEXT written by Oak:
questions that need a picture, audio or video are dropped (those may be third-party material). Every record keeps its source
URL. Required attribution (OGL v3): "Contains public sector information licensed under the Open Government Licence v3.0."
"""
from __future__ import annotations

import json
import re

from .provenance import ROOT, sha256_bytes, sha256_file

OUT = ROOT / "data" / "oak"
ATTRIBUTION = ("Contains public sector information licensed under the Open Government Licence v3.0. "
               "Source: Oak National Academy (www.thenational.academy). Adapted for Vidya Open.")


def _payload(html: str) -> str:
    chunks = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)', html, re.S)
    out = []
    for c in chunks:
        try:
            out.append(json.loads('"' + c + '"'))
        except json.JSONDecodeError:
            continue
    return "".join(out)


def _value(data: str, key: str, near: int | None = None):
    """The JSON value that follows "key": in the page payload (balanced brackets), or None. With `near`, the occurrence
    closest to that position is used (the page also contains menus that repeat some keys)."""
    hits = [m.start() for m in re.finditer(re.escape(f'"{key}":'), data)]
    if not hits:
        return None
    i = min(hits, key=lambda h: abs(h - near)) if near is not None else hits[0]
    j = i + len(key) + 3
    if data[j] in "[{":
        depth, k, inq, esc = 0, j, False, False
        while k < len(data):
            ch = data[k]
            if inq:
                esc = (not esc and ch == "\\"); inq = not (ch == '"' and not esc) if not esc or ch != '"' else inq
                if ch == '"' and not esc:
                    inq = False
            elif ch == '"':
                inq = True
            elif ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
                if depth == 0:
                    break
            k += 1
        try:
            return json.loads(data[j:k + 1])
        except json.JSONDecodeError:
            return None
    m = re.match(r'("(?:[^"\\]|\\.)*"|null|true|false|-?\d+)', data[j:])
    return json.loads(m.group(1)) if m else None


def _text(parts) -> tuple[str, bool]:
    """Join a stem / answer made of parts; also say whether it contains anything that is not text (an image)."""
    if not parts:
        return "", False
    txt, media = [], False
    for p in parts:
        if p.get("type") == "text":
            txt.append(p.get("text", ""))
        else:
            media = True
    s = " ".join(txt)
    pieces = re.split(r"(```.*?```)", s, flags=re.S)                 # keep code exactly as written (line breaks, indentation)
    return "".join(x if x.startswith("```") else re.sub(r"\s+", " ", x) for x in pieces).strip(), media


def _quiz(qs) -> list[dict]:
    out = []
    for q in qs or []:
        stem, media = _text(q.get("questionStem"))
        if media or not stem or "```" in stem and q.get("questionType") != "multiple-choice":
            continue
        kind, ans = q.get("questionType"), q.get("answers") or {}
        rec = {"id": q.get("questionUid"), "type": kind, "stem": stem, "hint": q.get("hint") or "", "feedback": q.get("feedback") or ""}
        if kind == "multiple-choice":
            opts = []
            for a in ans.get("multiple-choice", []):
                t, m = _text(a.get("answer"))
                if m or not t:
                    opts = None; break
                opts.append({"text": t, "correct": bool(a.get("answerIsCorrect"))})
            if not opts or sum(o["correct"] for o in opts) != 1 or len(opts) < 2:
                continue                                          # pictures, or more than one right answer: not used
            rec["options"] = opts
        elif kind == "short-answer":
            alts = [_text(a.get("answer"))[0] for a in ans.get("short-answer", [])]
            alts = [a for a in alts if a]
            if not alts:
                continue
            rec["answers"] = alts
        else:
            continue                                              # order / match questions: not used yet
        out.append(rec)
    return out


def parse(url: str, html: str) -> dict | None:
    d = _payload(html)
    if '"keyLearningPoints"' not in d:
        return None
    at = d.find('"keyLearningPoints"')
    v = lambda k: _value(d, k, at)
    kp = [x.get("keyLearningPoint", "").strip() for x in (v("keyLearningPoints") or [])]
    prog = url.split("/programmes/")[1].split("/")[0] if "/programmes/" in url else ""
    rec = {
        "url": url, "subject": v("subjectTitle"), "subject_slug": re.sub(r"-(primary|secondary).*", "", prog), "key_stage": v("keyStageTitle"),
        "year": v("yearGroupTitle") or v("yearTitle"), "exam_board": v("examBoardTitle"), "tier": v("tierTitle"),
        "unit": v("unitTitle"), "lesson": (v("lesson") or {}).get("title") or v("lessonTitle"),
        "outcome": v("pupilLessonOutcome"), "key_points": [k for k in kp if k],
        "keywords": [{"term": k.get("keyword", ""), "meaning": k.get("description", "")} for k in (v("lessonKeywords") or []) if k.get("keyword")],
        "misconceptions": [{"mistake": m.get("misconception", ""), "fix": m.get("response", "")} for m in (v("misconceptionsAndCommonMistakes") or []) if m.get("misconception")],
        "content_guidance": v("contentGuidance"), "starter_quiz": _quiz(v("starterQuiz")), "exit_quiz": _quiz(v("exitQuiz")),
        "licence": "OGL v3.0" if "Open Government Licence" in html else None,
    }
    return rec if rec["key_points"] and rec["licence"] else None


def build() -> dict:
    from .sources3.corpora import DIR
    from .verify3 import CACHE
    OUT.mkdir(parents=True, exist_ok=True)
    from .sources3.govsources import _sitemap_urls
    from .verify3 import _get
    # every lesson page in Oak's sitemap; only pages the crawler has already saved are read (nothing is fetched here)
    urls = [u for u in _sitemap_urls("https://www.thenational.academy/sitemap.xml", _get) if "/lessons/" in u]
    seen, recs, stats = set(), [], {"pages": 0, "lessons": 0, "questions_kept": 0, "no_data": 0}
    for order, f in enumerate(urls or []):
        p = CACHE / (sha256_bytes(f.encode())[:24] + ".bin")
        if not p.exists():
            continue
        stats["pages"] += 1
        r = parse(f, p.read_bytes().decode("utf-8", "replace"))
        if not r:
            stats["no_data"] += 1; continue
        key = (r["subject"], r["unit"], r["lesson"], r["exam_board"], r["tier"])
        if key in seen:
            continue
        r["order"] = order                                             # position in Oak's own sitemap = Oak's teaching order
        seen.add(key); recs.append(r); stats["lessons"] += 1; stats["questions_kept"] += len(r["starter_quiz"]) + len(r["exit_quiz"])
    dest = OUT / "lessons.jsonl"
    with dest.open("w", encoding="utf-8") as fh:
        for r in recs:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    stats.update({"attribution": ATTRIBUTION, "sha256": sha256_file(dest)})
    (OUT / "manifest.json").write_text(json.dumps(stats, indent=1), encoding="utf-8")
    return stats


if __name__ == "__main__":
    print(build())
