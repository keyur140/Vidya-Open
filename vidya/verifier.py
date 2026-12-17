# Vidya Open: tutor answer verifier (Python mirror of app/js/verifier.js)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Same protocol and rules R1-R5 as the in-app verifier (see app/js/verifier.js header).
tests/test_verifier_parity.py runs both implementations on the same cases and requires identical verdicts."""
from __future__ import annotations

import json
import re
import unicodedata
from collections import Counter

VERSION = "verifier/3"
# R5 (v3, decision D3): chat lines must be one of these approved phrases (after normalisation).
CHAT_PHRASES = [ "Great question!", "Great question, keep going!", "Well done!", "Nice work!", "Good thinking.", "Keep going!", "You are doing well.", "Take your time.", "Don't give up.", "Mistakes help us learn.", "Let's look at your lesson.", "Here is what your lesson says.", "Let's try together.", "Let's practise.", "Try the next one.", "Ask me again if you like.", "I could not find that in your lessons yet. Try different words." ]

STOP = set(("a an the is are was were be been of to in on and or for with what how why does do it this that as at by from "
            "can so we you your our they their them its into than then there here not no yes if when which who will just very also all any each "
            "about more most some such only own same too").split())
_WORD = re.compile(r"[^\W_]+", re.UNICODE)
_NUM = re.compile(r"-?\d+(?:\.\d+)?(?:/\d+)?")


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", str(s)).lower()
    s = re.sub(r"[‘’`´]", "'", s)
    s = re.sub(r"[“”]", '"', s)
    s = re.sub(r"[−–—]", "-", s)
    return re.sub(r"\s+", " ", s).strip()


def words(s: str) -> list[str]:
    return _WORD.findall(norm(s))


def content(s: str) -> list[str]:
    return [w for w in words(s) if w not in STOP and not w[0].isdigit()]


def numbers(s: str) -> list[str]:
    return ["0" if n == "-0" else n for n in _NUM.findall(norm(s))]


def sentences(s: str) -> list[str]:
    return [x for x in re.split(r"(?<=[.!?])\s+", norm(s)) if x]


def strip_punct(s: str) -> str:
    out = "".join(ch if (ch.isalnum() or ch.isspace() or ch in "-/.") else " " for ch in norm(s))
    return re.sub(r"\s+", " ", out).strip()


def check_line(line: dict, sources: dict) -> dict:
    if not isinstance(line, dict) or not isinstance(line.get("say"), str):
        return {"ok": False, "rule": "R0", "why": "malformed line"}
    if line.get("type") == "chat":
        if re.search(r"\d", line["say"]):
            return {"ok": False, "rule": "R5", "why": "chat line contains a number"}
        if len(words(line["say"])) > 20:
            return {"ok": False, "rule": "R5", "why": "chat line too long"}
        if " ".join(words(line["say"])) not in {" ".join(words(x)) for x in CHAT_PHRASES}:
            return {"ok": False, "rule": "R5", "why": "chat line is not an approved phrase"}
        return {"ok": True, "rule": "chat"}
    if line.get("type") != "fact":
        return {"ok": False, "rule": "R0", "why": "unknown line type"}
    src = sources.get(line.get("source"))
    if src is None:
        return {"ok": False, "rule": "R1", "why": "unknown source"}
    q = strip_punct(line.get("quote") or "")
    if not q or q not in strip_punct(src):
        return {"ok": False, "rule": "R2", "why": "quote not found verbatim in source"}
    if len(words(q)) < 4 and q not in {strip_punct(x) for x in sentences(src)}:
        return {"ok": False, "rule": "R2", "why": "quote shorter than 4 words and not a whole sentence"}
    qn = Counter(numbers(line.get("quote") or ""))
    for n, c in Counter(numbers(line["say"])).items():
        if qn[n] < c:
            return {"ok": False, "rule": "R3", "why": f"number {n} not in quote (or used more often than in the quote)"}
    cw = content(line["say"])
    if cw:
        sw = set(content(src))
        hit = sum(1 for w in cw if w in sw or re.sub(r"s$", "", w) in sw or (w + "s") in sw)
        if hit / len(cw) < 0.5:
            return {"ok": False, "rule": "R4", "why": "wording drifts too far from the source"}
    return {"ok": True, "rule": "fact"}


def verify_answer(raw, sources: dict) -> dict:
    obj = raw
    if isinstance(raw, str):
        m = re.search(r"\{[\s\S]*\}", raw)
        try:
            obj = json.loads(m.group(0) if m else raw)
        except Exception:
            return {"valid": False, "fallback": True, "lines": [], "blocked": 0, "why": "invalid JSON"}
    if not isinstance(obj, dict) or not isinstance(obj.get("lines"), list) or not obj["lines"]:
        return {"valid": False, "fallback": True, "lines": [], "blocked": 0, "why": "no lines"}
    chats = blocked = 0
    lines = []
    for l in obj["lines"]:
        r = check_line(l, sources)
        if r["ok"] and isinstance(l, dict) and l.get("type") == "chat":
            chats += 1
            if chats > 2:
                r = {"ok": False, "rule": "R5", "why": "more than 2 chat lines"}
        if not r["ok"]:
            blocked += 1
        lines.append({**(l if isinstance(l, dict) else {}), **r})
    return {"valid": True, "fallback": False, "lines": lines, "blocked": blocked}


def pack_sources(pack: dict) -> dict:
    """Source id -> text. Facts, every lesson paragraph and every worked example are quotable."""
    src = {f["id"]: f["text"] for f in pack["facts"]}
    for s in pack["skills"]:
        for j, p in enumerate(s["body"]):
            src[f"{s['id']}#b{j + 1}"] = p
        if s.get("easy"):
            src[f"{s['id']}#easy"] = s["easy"]
        if s.get("deep"):
            src[f"{s['id']}#deep"] = s["deep"]
        for j, g in enumerate(s.get("glossary") or []):
            src[f"{s['id']}#g{j + 1}"] = f"{g['term']}: {g['definition']}"
        ex = s["example"]
        src[f"{s['id']}#ex"] = f"{ex['q']} {' '.join(ex['steps'])} Answer: {ex['a']}"
    return src
