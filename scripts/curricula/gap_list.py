# Vidya Open: one merged list of curriculum topics that no Vidya Open lesson teaches yet (plan 6e, decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Rules, fixed before the list was looked at:
  1. Covered = the linking rule of vidya/curriculum_views.py (same broad field, level +-1, TF-IDF cosine >= 0.30) finds at
     least one Vidya Open lesson (packs of this project, not Oak). Only uncovered topics enter the list.
  2. Uncovered topics of all curricula are merged when they say the same thing: same broad field, same ISCED level, and
     sentence-embedding cosine (all-MiniLM-L6-v2, normalised) >= MERGE_MIN between EVERY two members (complete linkage).
     A curriculum does not list one topic twice, so two topics of the same source merge only if they are near-identical
     (cosine >= SAME_SOURCE_MIN, e.g. the same unit in two grades of one level). Each group is one planned lesson; it
     keeps every source code so a curriculum view can link to it later.
  4. (revision 18 Dec 23:15, before any lesson was written from the list) Groups that would make the same lesson are
     joined: the same title hint (any field, any level), or the same first 100 characters of open outcome text (one aim
     repeated in several programmes). The joined group takes the lowest level of its topics; its field is the most
     frequent one, and a tie goes to the field whose ISCED name is closest to the title hint (MiniLM cosine).
  Guidance notes and cross-references of a programme ("non-statutory", "see English appendix", "Examples") are not topics.
  3. A group's field is the most frequent detailed field of its topics (ties: lowest code); its title hint is the shortest
     label among its topics. Wording of maps whose licence is not confirmed (text_in_cache) is used for merging only;
     the committed list carries their codes and short labels, never their outcome text.
Output: runs/curricula/gap_list.json (committed) and data/_cache/curricula_src/gap_detail.json (local, with outcome text).
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("HF_HUB_OFFLINE", "1")
MERGE_MIN = 0.70
SAME_SOURCE_MIN = 0.85
OUT = ROOT / "runs" / "curricula" / "gap_list.json"
DETAIL = ROOT / "data" / "_cache" / "curricula_src" / "gap_detail.json"


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def label_of(t: dict) -> str:
    if t.get("label"):
        p = t.get("program_name") or ""                       # Alberta: short course names need their program
        if p and len(t["label"]) < 40 and p.lower() not in t["label"].lower():
            return f"{t['label']} ({p})"
        return t["label"]
    if t.get("stage") and t.get("heading"):                   # England: "Year 3: Number - fractions"
        return re.sub(r"(?i)\s*programme of study", "", t["stage"]).strip() + ": " + t["heading"]
    s = t["topic"]
    return (s.split(":")[0] if 8 <= len(s.split(":")[0]) <= 90 else s[:90]).strip()


def main() -> None:
    from vidya import curriculum_views as V
    lessons = [l for l in V.load_lessons() if l["source"] == "vidya"]
    uncovered, per_cur = [], {}
    for f in sorted((ROOT / "data" / "curricula").glob("*.json")):
        cur = json.loads(f.read_text(encoding="utf-8"))
        cached = cur.get("text_in_cache")
        text = json.loads((ROOT / cached).read_text(encoding="utf-8")) if cached else {}
        topics = [{**t, "topic": text.get(t["code"], t.get("label", "")) if cached else t["topic"]} for t in cur["topics"]]
        res = V.link({**cur, "topics": topics}, lessons)
        n = 0
        for i, r in enumerate(res["rows"]):
            if not r["lessons"]:
                t = topics[i]
                if re.search(r"(?i)non-statutory|see english appendix|^examples\b", label_of(t) + " " + (t.get("heading") or "")):
                    continue                                   # guidance and cross-references, not topics
                code = t.get("code") or f"{f.stem}-{i + 1}"
                uncovered.append({"curriculum": f.stem, "code": code, "field": t["field"], "level": int(t["isced_level"]),
                                  "label": label_of(t), "text": t["topic"], "public_text": not cached,
                                  "detail": "" if cached else t["topic"][:400]})
                n += 1
        per_cur[f.stem] = {"topics": len(topics), "uncovered": n}
    from sentence_transformers import SentenceTransformer
    import numpy as np
    from sklearn.cluster import AgglomerativeClustering
    model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    FIELD_NAMES = {b["field"]: b["name"] for b in json.loads((ROOT / "scripts" / "added_content" / "boxes.json").read_text(encoding="utf-8"))["boxes"]}
    groups = []
    by = defaultdict(list)
    for u in uncovered:
        by[(u["field"][:2], u["level"])].append(u)
    for key in sorted(by):
        items = by[key]
        if len(items) == 1:
            groups.append(items)
            continue
        emb = model.encode([u["text"][:1000] for u in items], normalize_embeddings=True, batch_size=64)
        sim = emb @ emb.T
        src = np.array([u["curriculum"] for u in items])
        same = src[:, None] == src[None, :]
        dist = 1 - sim
        dist[same & (sim < SAME_SOURCE_MIN)] = 2.0              # same source, not near-identical: never in one group
        np.fill_diagonal(dist, 0)
        dist = np.clip(dist, 0, None)
        cl = AgglomerativeClustering(n_clusters=None, metric="precomputed", linkage="complete", distance_threshold=1 - MERGE_MIN).fit(dist)
        part = defaultdict(list)
        for u, c in zip(items, cl.labels_):
            part[c].append(u)
        groups += [part[c] for c in sorted(part)]
    # Rule 4 (revision 18 Dec 23:15, before any lesson was written from the list): groups that would make the same lesson
    # are joined. The same title hint (any field, any level), or the same first 100 characters of open
    # outcome text (any field: one competence aim repeated in several programmes). The joined group takes the lowest level.
    # (Title hints are compared across all fields.)
    parent = list(range(len(groups)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    seen: dict = {}
    for i, g in enumerate(groups):
        keys = {("hint", norm(min((u["label"] for u in g), key=len)))}
        keys |= {("text", norm(u["text"][:100])) for u in g if u["public_text"] and len(norm(u["text"][:100])) >= 40}
        for key in keys:
            if key in seen:
                parent[find(i)] = find(seen[key])
            else:
                seen[key] = i
    joined = defaultdict(list)
    for i, g in enumerate(groups):
        joined[find(i)] += g
    groups = [sorted(v, key=lambda u: u["level"]) for v in joined.values()]
    out, detail = [], {}
    for k, g in enumerate(sorted(groups, key=lambda g: (g[0]["level"], g[0]["field"], g[0]["label"])), 1):
        fc = Counter(u["field"] for u in g)
        top = [x for x in fc if fc[x] == max(fc.values())]
        if len(top) == 1:
            field = top[0]
        else:                                                 # tie: the field whose name is closest to the title hint
            hint = min((u["label"] for u in g), key=len)
            e = model.encode([hint] + [FIELD_NAMES[x] for x in top], normalize_embeddings=True)
            field = top[int(np.argmax(e[1:] @ e[0]))]
        gid = f"G{k:05d}"
        out.append({"id": gid, "level": g[0]["level"], "field": field, "title_hint": min((u["label"] for u in g), key=len),
                    "sources": [{"curriculum": u["curriculum"], "code": u["code"], "label": u["label"]} for u in g],
                    "detail": next((u["detail"] for u in g if u["detail"] and norm(u["detail"]) != norm(u["label"])), "")})
        detail[gid] = [u["text"][:1500] for u in g]
    summ = {"rule": __doc__.split("Output:")[0].strip(), "merge_min": MERGE_MIN, "same_source_min": SAME_SOURCE_MIN, "lessons_considered": len(lessons),
            "by_curriculum": per_cur, "topics_uncovered": len(uncovered), "planned_lessons": len(out),
            "planned_by_level": dict(sorted(Counter(g["level"] for g in out).items())),
            "planned_by_broad_field": dict(sorted(Counter(g["field"][:2] for g in out).items())), "groups": out}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(summ, ensure_ascii=False, indent=1), encoding="utf-8")
    DETAIL.write_text(json.dumps(detail, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in summ.items() if k not in ("groups", "rule")}, indent=1))


if __name__ == "__main__":
    main()
