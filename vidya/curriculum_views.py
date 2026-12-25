# Vidya Open: curriculum views for other countries: link each official topic to the lessons that teach it (plan 6e, E4; D37)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""A curriculum view re-orders the SAME lessons by another country's grades. It adds no facts and changes no check.

Input: data/curricula/<id>.json, a topic map in Vidya Open's own words (topic, grade, official code where the licence allows).
A map whose licence is not confirmed names a file under data/_cache ("text_in_cache"); its wording is read from there for
linking and never written to the committed view.
Rules, set before any result was seen and the same as the lesson matching of decision D48:
  1. a topic may be linked to a lesson only if both are in the same ISCED broad field and the levels differ by at most one;
  2. the text similarity (TF-IDF cosine, English stop words removed, sublinear tf) must be at least TOPIC_MIN = 0.30;
  3. a topic keeps at most TOP_K = 3 lessons per lesson source (Vidya Open lessons; England's Oak lessons);
  4. a topic with no lesson above the threshold is listed as "not covered yet"; it is never hidden.
The result is exploratory (E4): it is reported separately and is part of no confirmatory hypothesis."""
from __future__ import annotations

import json
from collections import defaultdict

from .curriculum_merge import TOP_K, TOPIC_MIN, curriculum_of
from .provenance import ROOT, write_json

OUT = ROOT / "runs" / "curricula"


def load_lessons() -> list[dict]:
    out = []
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith(".build_report.json") or f.name.startswith("topics-"):
            continue                                       # topic packs (D69) were written from these views' gap list and are counted apart
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("language") not in ("eng", "en", None) or p.get("translation"):
            continue
        cid, _, _ = curriculum_of(p)
        for s in p["skills"]:
            facts = [x for x in (s.get("facts") or []) if isinstance(x, str)]
            out.append({"pack": p["id"], "skill": s["id"], "title": s.get("title", ""), "level": int(s.get("level", 0)),
                        "field": s.get("field") or (p.get("isced_fields") or [""])[0] or "", "source": cid,
                        "text": " ".join([s.get("title", ""), s.get("summary", "") or ""] + list(s.get("objectives") or []) + facts)})
    return out


def link(curriculum: dict, lessons: list[dict]) -> dict:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    topics = curriculum["topics"]
    vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, min_df=1).fit([l["text"] for l in lessons] + [t["topic"] for t in topics])
    X = vec.transform([l["text"] for l in lessons])
    by = defaultdict(list)
    for i, l in enumerate(lessons):
        by[(l["source"], l["field"][:2])].append(i)
    sources = sorted({l["source"] for l in lessons})
    rows, covered = [], defaultdict(int)
    for t in topics:
        q = vec.transform([t["topic"]])
        links = []
        for src in sources:
            cand = [j for j in by.get((src, t["field"][:2]), []) if abs(lessons[j]["level"] - t["isced_level"]) <= 1]
            if not cand:
                continue
            sims = cosine_similarity(q, X[cand]).ravel()
            for k in sims.argsort()[::-1][:TOP_K]:
                if sims[k] >= TOPIC_MIN:
                    l = lessons[cand[k]]
                    links.append({"source": src, "pack": l["pack"], "skill": l["skill"], "title": l["title"], "level": l["level"], "similarity": round(float(sims[k]), 4)})
        for src in {x["source"] for x in links}:
            covered[src] += 1
        rows.append({**t, "lessons": links})
    n = len(topics)
    return {"curriculum": curriculum["curriculum"], "country": curriculum.get("country"), "rule": {"topic_min": TOPIC_MIN, "top_k": TOP_K, "level_window": 1, "same_broad_field": True},
            "topics": n, "topics_with_a_lesson": sum(1 for r in rows if r["lessons"]), "topics_not_covered_yet": sum(1 for r in rows if not r["lessons"]),
            "topics_covered_by_source": dict(covered), "status": "exploratory (plan 6e, E4)", "rows": rows}


def build() -> dict:
    lessons = load_lessons()
    OUT.mkdir(parents=True, exist_ok=True)
    summary = {}
    for f in sorted((ROOT / "data" / "curricula").glob("*.json")):
        cur = json.loads(f.read_text(encoding="utf-8"))
        cached = cur.get("text_in_cache")
        if cached:                                     # official wording whose licence is not confirmed: read from the local cache only
            p = ROOT / cached
            if not p.exists():
                summary[f.stem] = {"curriculum": cur["curriculum"], "skipped": f"local cache {cached} missing"}
                continue
            text = json.loads(p.read_text(encoding="utf-8"))
            cur = {**cur, "topics": [{**t, "topic": text.get(t["code"], t.get("label", ""))} for t in cur["topics"]]}
        res = link(cur, lessons)
        if cached:                                     # the committed view keeps codes and links, not the cached wording
            res["rows"] = [{k: v for k, v in r.items() if k != "topic"} for r in res["rows"]]
        write_json(OUT / f"{f.stem}_view.json", res, pretty=True)
        summary[f.stem] = {k: res[k] for k in ("curriculum", "topics", "topics_with_a_lesson", "topics_not_covered_yet", "topics_covered_by_source")}
    write_json(OUT / "summary.json", {"lessons_considered": len(lessons), "views": summary}, pretty=True)
    return summary


if __name__ == "__main__":
    print(json.dumps(build(), indent=1))
