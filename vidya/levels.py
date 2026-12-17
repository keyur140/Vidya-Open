# Vidya Open — lesson levels: the Deep map (pointers only, no text) and merging the checked Easy sentences into the app packs.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Decision D54 (levels). Each lesson gets two extra fields, added when the app is assembled:

  "levels": {
     "tier":  "young" | "middle" | "older"        (from the lesson's age band: under 9, 9-13, 14 and over / adults)
     "deep":  {"points": [{"b": j, "g": [...], "m": [...], "q": [...]}, ...],   key point j and the key words, common mistakes
                                                                                and quiz questions (by index) that belong to it
               "more": {"g": [...], "m": [...], "q": [...]},                    the rest, shown after the key points
               "prev": [lesson ids], "next": [lesson ids]},                     where the lesson sits in its course
     "easy":  {"j": "simpler sentence", ...}                                    only sentences rewritten AND passed (D54 gate)
     "easy_stats": {"rewritten": n, "already_easy": n, "kept_original": n, "not_yet_processed": n}
  }

Deep holds indices and lesson ids only, never text: the app builds the Deep view from text the same lesson already shows, so
Deep cannot add an unchecked sentence (tests/test_levels.py proves this for every lesson). Easy holds only sentences that passed
every check in vidya/easy_level.py; any other sentence is shown as in Standard.

Easy words: the "go deeper" view is a map that links each key point to its key words, mistakes and quiz questions; the "easy
words" view adds simpler sentences where three AI judges found no change, always with the exact checked words underneath (D58).
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STOP = set("the a an and or of to in on for is are was were be been it its this that these those with as by at from can will "
           "which who what how why when where not no do does did has have had they them their there than then so such into "
           "about also may more most some any all each other you your we our i he she his her".split())
MATCH_MIN = 0.15          # word overlap needed to attach a mistake or quiz question to a key point


def content_words(s: str) -> set:
    return {w for w in re.findall(r"[a-z0-9]+", (s or "").lower()) if w not in STOP and len(w) > 2}


def _jac(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def tier(ages: str | None, level: int | None) -> str:
    m = re.match(r"\s*(\d+)", ages or "")
    y = int(m.group(1)) if m else {0: 4, 1: 7, 2: 12, 3: 15}.get(level if level is not None else 9, 18)
    return "young" if y < 9 else ("middle" if y < 14 else "older")


def _norm(s: str) -> str:
    return re.sub(r"[\s\-‐–]+", " ", (s or "").lower()).strip()


def deep_map(s: dict, prev: list[str], nxt: list[str]) -> dict:
    body = s.get("body") or []
    gl = s.get("glossary") or []
    mi = s.get("mistakes") or []
    it = s.get("items") or []
    bw = [content_words(b) for b in body]
    used_g, used_m, used_q = set(), set(), set()
    points = [{"b": j, "g": [], "m": [], "q": []} for j in range(len(body))]
    for k, g in enumerate(gl):                                   # a key word belongs to every key point that uses it
        hit = [j for j, b in enumerate(body) if g.get("term") and _norm(g["term"]) in _norm(b)]
        for j in hit:
            points[j]["g"].append(k)
        if hit:
            used_g.add(k)
    for lst, key, used, text in ((mi, "m", used_m, lambda m: f"{m.get('mistake', '')} {m.get('fix', '')}"),
                                 (it, "q", used_q, lambda q: f"{q.get('prompt', '')} {q.get('answer', '')} {q.get('explain', '')}")):
        for k, x in enumerate(lst):                              # a mistake / question goes to its best-matching key point
            w = content_words(text(x))
            best = max(range(len(body)), key=lambda j: _jac(w, bw[j]), default=None)
            if best is not None and _jac(w, bw[best]) >= MATCH_MIN:
                points[best][key].append(k)
                used.add(k)
    return {"points": points,
            "more": {"g": [k for k in range(len(gl)) if k not in used_g], "m": [k for k in range(len(mi)) if k not in used_m],
                     "q": [k for k in range(len(it)) if k not in used_q]},
            "prev": prev, "next": nxt}


def course_order(pack: dict) -> dict:
    """lesson id -> (prev ids, next ids). Oak: neighbours in the same unit, in course order. Others: prerequisite links."""
    sk = pack.get("skills") or []
    out = {s["id"]: ([], []) for s in sk}
    if any(s.get("england") for s in sk):
        for a, b in zip(sk, sk[1:]):
            if (a.get("england") or {}).get("unit") == (b.get("england") or {}).get("unit"):
                out[a["id"]][1].append(b["id"])
                out[b["id"]][0].append(a["id"])
    for s in sk:
        for p in s.get("prereq") or []:
            if p in out and p not in out[s["id"]][0]:
                out[s["id"]][0].append(p)
                out[p][1].append(s["id"])
    return out


def easy_results(pack_id: str) -> dict:
    """lesson id -> {(paragraph i, sentence k): row} from runs/easy/<pack>.jsonl (last row wins)."""
    f = ROOT / "runs" / "easy" / f"{pack_id}.jsonl"
    res = {}
    if f.exists():
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                res.setdefault(r["lesson"], {})[(r["i"], r.get("k", 0))] = r
    return res


def easy_for_lesson(body: list[str], rows: dict) -> tuple[dict, dict]:
    """Paragraph index -> easier paragraph (only where at least one sentence was rewritten and passed), plus sentence counts.
    A paragraph whose sentences no longer match the processed ones is left as Standard (counted 'not yet processed')."""
    from .easy_level import split_sentences
    easy, st = {}, {"rewritten": 0, "already_easy": 0, "kept_original": 0, "not_yet_processed": 0}
    for j, par in enumerate(body):
        sents = split_sentences(par)
        got = [rows.get((j, k)) for k in range(len(sents))]
        if any(r is None or r.get("orig") != x for r, x in zip(got, sents)):
            st["not_yet_processed"] += len(sents)
            continue
        for r in got:
            st[{"rewritten": "rewritten", "already easy": "already_easy"}.get(r["status"], "kept_original")] += 1
        if any(r["status"] == "rewritten" for r in got):
            easy[str(j)] = " ".join(r["easy"] for r in got)
    return easy, st


BROKEN_RULES = [
    (re.compile(r"\b(in|written in) bold\b", re.I), "refers to bold text the app cannot show"),
    (re.compile(r"\b(shown|pictured|drawn) (below|above)\b|\bthe (picture|diagram|image|graph|chart|map) (below|above)\b", re.I), "refers to a picture that is not in the lesson"),
]


def drop_broken_items(pack: dict, log: list | None = None) -> int:
    """D59: remove questions that point at something the app cannot show (bold text, a picture 'below') when no picture is attached.
    Removed at build time, so practice, tests, filter counts, mistake retries and Go deeper can never reach them; each is logged."""
    n = 0
    for s in pack.get("skills") or []:
        keep = []
        for it in s.get("items") or []:
            pr = it.get("prompt") or ""
            why = next((w for k, (rx, w) in enumerate(BROKEN_RULES)
                        if rx.search(pr) and not it.get("svg") and not (k == 0 and "**" in pr)), None)  # bold that is really marked (**x**) is drawn by the app
            if why:
                n += 1
                if log is not None:
                    log.append({"pack": pack["id"], "lesson": s["id"], "item": it.get("id"), "prompt": it.get("prompt"), "reason": why})
            else:
                keep.append(it)
        s["items"] = keep
    return n


def enrich(pack: dict, english_pack: dict | None = None) -> dict:
    """Add "levels" to every lesson. For a translated pack, the Deep map comes from its English source (same structure);
    Easy for translations is added by the translation step (vidya/translate.py) and kept if present."""
    src = english_pack or pack
    order = course_order(src)
    ez = easy_results(src["id"]) if not pack.get("translation") else {}
    by_id = {s["id"]: s for s in src.get("skills") or []}
    for s in pack.get("skills") or []:
        e = by_id.get(s["id"], s)
        prev, nxt = order.get(s["id"], ([], []))
        lv = dict(s.get("levels") or {})
        lv["tier"] = tier(e.get("ages"), e.get("level"))
        lv["deep"] = deep_map(s if len(s.get("body") or []) == len(e.get("body") or []) else e, prev, nxt)
        if not pack.get("translation"):
            easy, st = easy_for_lesson(s.get("body") or [], ez.get(s["id"], {}))
            lv["easy"], lv["easy_stats"] = easy, st
        if pack.get("translation"):
            lv["easy"], lv["easy_stats"] = _translated_easy(pack, src, s["id"], e)
        s["levels"] = lv
    return pack


def _translated_easy(pack: dict, src: dict, sid: str, eskill: dict) -> tuple[dict, dict]:
    """Easy paragraphs for a translated lesson: only paragraphs whose whole translation passed (vidya/easy_translate.py)."""
    from .easy_level import split_sentences
    iso = pack["id"].rsplit("-", 1)[-1]
    f = ROOT / "runs" / "easy_tr" / f"{iso}.json"
    tr = (json.loads(f.read_text(encoding="utf-8")).get("easy") or {}).get(sid, {}) if f.exists() else {}
    rows = easy_results(src["id"]).get(sid, {})
    _, st = easy_for_lesson(eskill.get("body") or [], rows)
    used = {j: v for j, v in tr.items()}
    # D61 release gate: an Easy paragraph reaches learners only as a reviewed translation of exactly this English Easy text
    import hashlib
    easy_en, _ = easy_for_lesson(eskill.get("body") or [], rows)
    rf = ROOT / "vidya" / "mt_review" / f"{iso}-easy.json"
    rev = (json.loads(rf.read_text(encoding="utf-8")).get("items") or {}) if rf.exists() else {}
    gated = {}
    for j in used:
        r = rev.get(f"{sid}|{j}")
        en = easy_en.get(j) if isinstance(easy_en, dict) else None
        audit = (json.loads(rf.read_text(encoding="utf-8")).get("audit") or {}) if rf.exists() else {}
        if r and en and r.get("sha256_en") == hashlib.sha256(en.encode()).hexdigest() and audit.get("pass") and \
                (audit.get("graded") or {}).get(f"{sid}|{j}") == r["tr"]:      # and only text that a passed blind audit graded
            gated[j] = r["tr"]
    used = gated
    # sentences rewritten in English but whose paragraph translation failed are counted as "kept original" here
    lost = 0
    for j, par in enumerate(eskill.get("body") or []):
        if str(j) not in used:
            lost += sum(1 for k in range(len(split_sentences(par))) if (rows.get((j, k)) or {}).get("status") == "rewritten")
    st = dict(st); st["rewritten"] -= lost; st["kept_original"] += lost
    return used, st


def coverage(packs: list[dict]) -> dict:
    """Counts for the report: lessons, Deep links made, Easy status by tier."""
    out = {"lessons": 0, "deep_links": {"key_words": 0, "mistakes": 0, "quiz": 0}, "easy_by_tier": {}}
    for p in packs:
        if p.get("translation"):
            continue
        for s in p.get("skills") or []:
            lv = s.get("levels") or {}
            out["lessons"] += 1
            for pt in (lv.get("deep") or {}).get("points", []):
                out["deep_links"]["key_words"] += len(pt["g"])
                out["deep_links"]["mistakes"] += len(pt["m"])
                out["deep_links"]["quiz"] += len(pt["q"])
            t = out["easy_by_tier"].setdefault(lv.get("tier", "?"), {"rewritten": 0, "already_easy": 0, "kept_original": 0, "not_yet_processed": 0})
            for k, v in (lv.get("easy_stats") or {}).items():
                t[k] += v
    return out
