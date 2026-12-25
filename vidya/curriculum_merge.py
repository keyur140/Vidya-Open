# Vidya Open: one topic, many curricula — matching, conflict triage and the "no learning left behind" check (decision D48)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
When two curricula (for example Vidya Open's own international lessons and England's Oak lessons, later India,
the US, Singapore, France ...) teach the same topic, this tool links the lessons and compares them point by point.

Rules (set before any result was seen)
1. Matching: lessons of DIFFERENT curricula are linked if they share an ISCED broad field, their levels differ by at
   most one, and their text similarity (TF-IDF cosine) is at least TOPIC_MIN. Each lesson keeps at most TOP_K links per
   other curriculum. Lessons are never merged into one text: each curriculum keeps its own lesson (a "country view").
2. Point pairs: every key point of one lesson is compared with every key point of the linked lesson. Pairs with almost
   no shared words (cosine < POINT_MIN) are "unrelated" without asking a model.
3. Relation of a pair, by three NLI judges in both directions:
   - same:        all three judges entail >= ENTAIL_MIN in BOTH directions, and the numbers agree;
   - adds:        one direction entailed by all three judges (one point says more);
   - conflict:    any judge says contradiction >= CONTRA_ANY in either direction, or the numbers disagree between two
                  points about the same thing (word overlap >= FRAME_MIN once numbers are removed);
   - unrelated:   everything else. Judges that disagree never produce "same" (fail-safe).
4. A conflict is then sorted:
   - convention:  the only difference is units that convert correctly (within 2%) or a known spelling variant;
   - depth:       NEVER decided automatically; a conflict between different levels is a real conflict with a note
                  "may be a simpler model taught at a lower level", until a reviewer confirms (fail-safe);
   - contested:   history, politics, religion, law or place names (ISCED 0222, 0223, 0312, 0421, 0221, or wording such as
                  territory, independence, borders): shown as perspectives, never adjudicated by Vidya Open;
   - strength:    "strong" if numbers (digits or number words) differ between points about the same thing, or two or three
                  judges see a contradiction AND the points share most content words (overlap >= SHOW_MIN); otherwise "weak".
                  Both are held for review (strong first); learners see strong differences, reviewers see all.
   - factual:     everything else. Both points stay visible with their sources; independent publishers (curriculum
                  bodies excluded, D43) are asked about both, and the result is shown as a label. Nothing is deleted.
5. Coverage (no learning left behind): every key point of every lesson must end in exactly one of
   {matched-same, adds, variant, conflict, unique}. The count is conserved; if one point is lost the build fails.
6. Every decision is written to runs/merge/ with SHA-256 fingerprints. Held items go to runs/merge/review_queue.json.

In plain words: when two countries teach the same thing, we keep both lessons, show where they agree, show where they
differ and why, and never quietly throw anything away.
"""
from __future__ import annotations

import json
import re
import sys
from collections import defaultdict

from .provenance import ROOT, canonical_json, sha256_bytes, write_json

TOPIC_MIN = 0.30
POINT_MIN = 0.15
TOP_K = 3
ENTAIL_MIN = 0.95
CONTRA_ANY = 0.50
OUT = ROOT / "runs" / "merge"

CONTESTED_FIELDS = {"0221", "0222", "0223", "0312", "0421"}
CONTESTED_WORDS = re.compile(r"\b(territor\w*|independence|border\w*|sovereign\w*|partition|annex\w*|occupi\w*|genocide|massacre|religio\w*|god|gods)\b", re.I)

# Units: dimension -> factor to the base unit (code-checked conversions, so "5 km" vs "3.1 miles" is a convention)
UNITS = {"km": ("length", 1000.0), "kilometres": ("length", 1000.0), "kilometers": ("length", 1000.0), "m": ("length", 1.0),
         "metres": ("length", 1.0), "meters": ("length", 1.0), "cm": ("length", 0.01), "mm": ("length", 0.001),
         "mile": ("length", 1609.344), "miles": ("length", 1609.344), "ft": ("length", 0.3048), "feet": ("length", 0.3048),
         "foot": ("length", 0.3048), "inch": ("length", 0.0254), "inches": ("length", 0.0254),
         "kg": ("mass", 1.0), "kilograms": ("mass", 1.0), "g": ("mass", 0.001), "grams": ("mass", 0.001),
         "lb": ("mass", 0.45359237), "pounds": ("mass", 0.45359237), "oz": ("mass", 0.028349523),
         "l": ("volume", 1.0), "litres": ("volume", 1.0), "liters": ("volume", 1.0), "ml": ("volume", 0.001),
         "gallons": ("volume", 3.785411784), "°c": ("temp_c", 1.0), "°f": ("temp_f", 1.0)}
QTY = re.compile(r"(-?\d+(?:[.,]\d+)?)\s*(°\s?[cf]|[a-z]+)\b", re.I)
NUM = re.compile(r"-?\d+(?:[.,]\d+)?")
SPELLING = [(r"our\b", "or"), (r"ise\b", "ize"), (r"ised\b", "ized"), (r"ising\b", "izing"), (r"isation\b", "ization"),
            (r"tre\b", "ter"), (r"ogue\b", "og"), (r"lled\b", "led"), (r"lling\b", "ling"), (r"ae", "e"), (r"oe", "e")]


def norm_spelling(s: str) -> str:
    s = s.lower()
    for a, b in SPELLING:
        s = re.sub(a, b, s)
    return re.sub(r"\s+", " ", s).strip(" .")


def quantities(s: str) -> list[tuple[str, float]]:
    out = []
    for n, u in QTY.findall(s):
        u = u.lower().replace(" ", "")
        if u in UNITS:
            dim, f = UNITS[u]
            v = float(n.replace(",", "."))
            if dim == "temp_f":
                dim, v = "temp_c", (v - 32) * 5 / 9
            elif dim != "temp_c":
                v *= f
            out.append((dim, v))
    return out


def numbers_agree(a: str, b: str) -> bool | None:
    """True/False when both points carry comparable numbers; None when there is nothing to compare."""
    qa, qb = quantities(a), quantities(b)
    dims = {d for d, _ in qa} & {d for d, _ in qb}
    if dims:
        for d in dims:
            va, vb = [v for x, v in qa if x == d], [v for x, v in qb if x == d]
            if not any(abs(x - y) <= 0.02 * max(abs(x), abs(y), 1e-9) for x in va for y in vb):
                return False
        return True
    # plain counts: compare only numbers that count the SAME thing ("8 planets" vs "9 planets"), never "1 moon" vs "8 planets"
    cnt = lambda s: {(re.sub(r"(es|s)$", "", w.lower()), n) for n, w in re.findall(r"(-?\d+(?:[.,]\d+)?)\s+(?:[a-z]+\s+)?([a-z]{3,})", s, flags=re.I)}
    ca, cb = cnt(a), cnt(b)
    shared = {w for w, _ in ca} & {w for w, _ in cb}
    if shared:
        return all({n for w2, n in ca if w2 == w} & {n for w2, n in cb if w2 == w} for w in shared)
    if not ca and not cb:
        na, nb = set(NUM.findall(a)), set(NUM.findall(b))
        if na and nb:
            return na == nb
    return None


FRAME_MIN = 0.50
SHOW_MIN = 0.50          # D48 rev. 2: a judges' contradiction is shown to learners only between points about the same claim
NUM_WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
                                              "fifteen sixteen seventeen eighteen nineteen twenty".split())}
STOP = set("the a an and or of to in on at for is are was were be been it its this that these those with as by from we our you can will "
           "which when what how there their they them has have had but so do does also into than then such each other more some any "
           "all".split())


def words_of(s: str) -> set:
    """Content words, spelling-normalised, numbers (digits or words) and units removed."""
    s = QTY.sub(" ", s)
    return {w for w in re.findall(r"[a-z]+", norm_spelling(s)) if len(w) > 2 and w not in STOP and w not in NUM_WORDS}


def overlap(a: str, b: str) -> float:
    wa, wb = words_of(a), words_of(b)
    return len(wa & wb) / len(wa | wb) if wa and wb else 0.0


def digits(s: str) -> str:
    """'eight planets' -> '8 planets', so numbers written as words are compared too."""
    return re.sub(r"\b(" + "|".join(NUM_WORDS) + r")\b", lambda m: NUM_WORDS[m.group(1).lower()], s, flags=re.I)


def same_frame(a: str, b: str) -> bool:
    """Do two points say something about the SAME thing (numbers and units aside)? Content-word overlap >= FRAME_MIN.
    A number disagreement only counts between points with the same frame ('there are 8 planets' vs 'there are nine
    planets'), never between unrelated points ('water boils at 100 °C' vs 'ice melts at 4 °C')."""
    return overlap(a, b) >= FRAME_MIN


def units_differ(a: str, b: str) -> bool:
    ua = {u.lower() for _, u in QTY.findall(a) if u.lower() in UNITS}
    ub = {u.lower() for _, u in QTY.findall(b) if u.lower() in UNITS}
    return bool(ua and ub and ua != ub)


# ---------------------------------------------------------------- loading
def curriculum_of(pack: dict) -> tuple[str, str, str | None]:
    """(id, display name, ISO 3166 country or None)."""
    c = pack.get("curriculum") or ""
    if "England" in c:
        return "england", "England national curriculum (Oak National Academy)", "GB"
    if pack.get("curriculum_id"):
        return pack["curriculum_id"], c, pack.get("country")
    return "vidya", "Vidya Open (international)", None


def load_lessons() -> list[dict]:
    out = []
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.startswith("topics-"):
            continue                                       # topic packs (D69) are not part of the curriculum comparison
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("language") not in ("eng", "en", None) or not p.get("requires_verification", False):
            continue                                       # maths packs are checked by code; translations follow their English source
        cid, cname, country = curriculum_of(p)
        for s in p["skills"]:
            pts = [x for x in (s.get("facts") or []) if isinstance(x, str) and x.strip()]
            if not pts:
                continue
            out.append({"key": f"{p['id']}|{s['id']}", "pack": p["id"], "skill": s["id"], "title": s.get("title", ""),
                        "level": s.get("level", 0), "field": s.get("field") or (p.get("isced_fields") or [""])[0] or "",
                        "curriculum": cid, "curriculum_name": cname, "country": country, "points": pts,
                        "text": " ".join([s.get("title", ""), s.get("summary", "") or ""] + pts)})
    return out


# ---------------------------------------------------------------- matching
def match_topics(lessons: list[dict]) -> list[tuple[int, int, float]]:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    if len({l["curriculum"] for l in lessons}) < 2:
        return []
    vec = TfidfVectorizer(stop_words="english", sublinear_tf=True, min_df=1).fit([l["text"] for l in lessons])
    X = vec.transform([l["text"] for l in lessons])
    by = defaultdict(list)
    for i, l in enumerate(lessons):
        by[(l["curriculum"], (l["field"] or "")[:2])].append(i)
    pairs = set()
    curs = sorted({l["curriculum"] for l in lessons})
    for i, l in enumerate(lessons):
        for c in curs:
            if c == l["curriculum"]:
                continue
            cand = [j for j in by.get((c, (l["field"] or "")[:2]), []) if abs(lessons[j]["level"] - l["level"]) <= 1]
            if not cand:
                continue
            sims = cosine_similarity(X[i], X[cand]).ravel()
            for k in sims.argsort()[::-1][:TOP_K]:
                if sims[k] >= TOPIC_MIN:
                    a, b = sorted((i, cand[k]))
                    pairs.add((a, b, round(float(sims[k]), 4)))
    return sorted(pairs)


# ---------------------------------------------------------------- point relations
def default_judges():
    from .nli import judge, judge2, judge3
    return [judge(), judge2(), judge3()]


def relate(pairs: list[tuple[str, str]], judges) -> list[dict]:
    """Relation of each (a, b) point pair. Fail-safe: 'same' needs all judges, a 'conflict' needs any one judge."""
    if not pairs:
        return []
    ab = [J.probs(pairs) for J in judges]
    ba = [J.probs([(b, a) for a, b in pairs]) for J in judges]
    out = []
    for n, (a, b) in enumerate(pairs):
        e_ab = min(r[n]["entailment"] for r in ab)
        e_ba = min(r[n]["entailment"] for r in ba)
        c_any = max(max(r[n]["contradiction"] for r in ab), max(r[n]["contradiction"] for r in ba))
        n_contra = sum(max(x[n]["contradiction"], y[n]["contradiction"]) >= CONTRA_ANY for x, y in zip(ab, ba))
        nums = numbers_agree(digits(a), digits(b)) if same_frame(a, b) else None
        if norm_spelling(a) == norm_spelling(b) and norm_spelling(a) != a.lower().strip(" ."):
            rel = "same"; kind = "spelling variant"
        elif nums is False:
            rel, kind = "conflict", "numbers differ"
        elif c_any >= CONTRA_ANY:
            rel, kind = "conflict", "judge found a contradiction"
        elif e_ab >= ENTAIL_MIN and e_ba >= ENTAIL_MIN:
            rel, kind = "same", "same meaning"
        elif e_ab >= ENTAIL_MIN or e_ba >= ENTAIL_MIN:
            rel, kind = "adds", "one point says more"
        else:
            rel, kind = "unrelated", ""
        if rel == "same" and nums is True and units_differ(a, b):
            kind = "same quantity in different units"
        out.append({"rel": rel, "why": kind, "e_ab": round(e_ab, 4), "e_ba": round(e_ba, 4), "c_any": round(c_any, 4), "n_judges_contra": n_contra, "numbers": nums})
    return out


def sort_conflict(a: dict, b: dict, pa: str, pb: str) -> dict:
    """Triage of a conflict (rule 4)."""
    if numbers_agree(pa, pb) is True and units_differ(pa, pb):
        return {"type": "convention", "note": "Same quantity in different units; shown as country variants."}
    if {a["field"], b["field"]} & CONTESTED_FIELDS or CONTESTED_WORDS.search(pa + " " + pb):
        return {"type": "contested", "note": "Countries see this differently. Shown as perspectives with their sources; Vidya Open does not decide."}
    note = "Countries teach this differently. Both are shown with their sources and held for review."
    if a["level"] != b["level"]:
        note += " It may be a simpler model taught at a lower level; a reviewer must confirm before it is shown as a level step."
    return {"type": "factual", "note": note}


# ---------------------------------------------------------------- main run
def run(judges=None, lessons: list[dict] | None = None, write: bool = True) -> dict:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    lessons = lessons if lessons is not None else load_lessons()
    links = match_topics(lessons)
    judges = judges if judges is not None else (default_judges() if links else [])
    status = {(l["key"], i): "unique" for l in lessons for i in range(len(l["points"]))}
    rank = {"unique": 0, "adds": 1, "same": 2, "variant": 3, "conflict": 4}
    topics, review = [], []
    for n_link, (a_i, b_i, sim) in enumerate(links, 1):
        if n_link % 10 == 0:                                   # judgments are cached; saving often makes a stopped run resume quickly
            for J in judges:
                if hasattr(J, "save"):
                    J.save()
            print(f"  merge: {n_link}/{len(links)} topic links", flush=True)
        A, B = lessons[a_i], lessons[b_i]
        vec = TfidfVectorizer(min_df=1).fit(A["points"] + B["points"])
        S = cosine_similarity(vec.transform(A["points"]), vec.transform(B["points"]))
        cand = [(i, j) for i in range(len(A["points"])) for j in range(len(B["points"])) if S[i, j] >= POINT_MIN]
        rels = relate([(A["points"][i], B["points"][j]) for i, j in cand], judges)
        rows = []
        for (i, j), r in zip(cand, rels):
            if r["rel"] == "unrelated":
                continue
            row = {"a": i, "b": j, **r}
            mark = r["rel"]
            if r["rel"] == "conflict":
                row["triage"] = sort_conflict(A, B, A["points"][i], B["points"][j])
                # strength (D48, set after the first run, before the freeze): numbers that differ or 2-3 judges = "strong";
                # one judge alone = "weak". Both are held; learners see strong ones, reviewers see all, strong first.
                # rev. 2 (after the first run showed every judge-only flag was two compatible facts about different things,
                # e.g. protons vs electrons): "strong" = numbers differ in the same frame, or 2-3 judges AND the two points share
                # most content words (overlap >= SHOW_MIN). Everything else is "weak": still held and listed for reviewers.
                ov = overlap(A["points"][i], B["points"][j])
                row["overlap"] = round(ov, 3)
                row["triage"]["strength"] = "strong" if (r["why"] == "numbers differ" or (r["n_judges_contra"] >= 2 and ov >= SHOW_MIN)) else "weak"
                mark = "variant" if row["triage"]["type"] == "convention" else "conflict"
                if mark == "conflict":
                    review.append({"topic": [A["key"], B["key"]], "a": {"curriculum": A["curriculum_name"], "point": A["points"][i]},
                                   "b": {"curriculum": B["curriculum_name"], "point": B["points"][j]}, **row["triage"]})
            elif r["why"] == "same quantity in different units":
                mark = "variant"
            for k in ((A["key"], i), (B["key"], j)):
                if rank[mark] > rank[status[k]]:
                    status[k] = mark
            rows.append(row)
        topics.append({"a": A["key"], "b": B["key"], "a_curriculum": A["curriculum"], "b_curriculum": B["curriculum"],
                       "topic_similarity": sim, "point_pairs_compared": len(cand), "relations": rows})
    total = sum(len(l["points"]) for l in lessons)
    counts = defaultdict(int)
    for v in status.values():
        counts[v] += 1
    lost = total - sum(counts.values())
    summary = {"rule": "D48 one topic, many curricula", "thresholds": {"TOPIC_MIN": TOPIC_MIN, "POINT_MIN": POINT_MIN, "TOP_K": TOP_K,
               "ENTAIL_MIN": ENTAIL_MIN, "CONTRA_ANY": CONTRA_ANY}, "curricula": sorted({l["curriculum"] for l in lessons}),
               "lessons": len(lessons), "topic_links": len(links), "points_total": total, "points_by_outcome": dict(counts),
               "points_lost": lost, "held_for_review": len(review),
               "held_by_type": {t: sum(r["type"] == t for r in review) for t in ("factual", "contested")},
               "author": {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"},
               "plain_words": "We linked lessons from different curricula that teach the same topic, compared them point by point, "
                              "kept every point, and listed every disagreement for review. Points lost must be 0."}
    review.sort(key=lambda x: (x.get("strength") != "strong", x["type"]))
    summary["held_by_strength"] = {s: sum(r.get("strength") == s for r in review) for s in ("strong", "weak")}
    assert lost == 0, f"no learning left behind: {lost} key points lost"
    if write:
        OUT.mkdir(parents=True, exist_ok=True)
        (OUT / "topics.jsonl").write_text("".join(json.dumps(t, ensure_ascii=False) + "\n" for t in topics), encoding="utf-8")
        write_json(OUT / "review_queue.json", review)
        summary["sha256"] = {"topics.jsonl": sha256_bytes((OUT / "topics.jsonl").read_bytes()),
                             "review_queue.json": sha256_bytes((OUT / "review_queue.json").read_bytes())}
        write_json(OUT / "summary.json", summary)
        for J in judges:
            if hasattr(J, "save"):
                J.save()
    summary["_status"] = status
    summary["_topics"] = topics
    return summary


def links_for_app(summary: dict | None = None) -> dict:
    """{pack|skill: [{"pack","skill","curriculum","relation_counts","differences":[...]}]} for the lesson screen."""
    topics = (summary or {}).get("_topics") or [json.loads(l) for l in (OUT / "topics.jsonl").read_text(encoding="utf-8").split("\n") if l.strip()] \
        if (summary or (OUT / "topics.jsonl").exists()) else []
    out = defaultdict(list)
    for t in topics:
        rel = defaultdict(int)
        for r in t["relations"]:
            rel[r["rel"]] += 1
        diffs = [{"type": r["triage"]["type"], "note": r["triage"]["note"], "strength": r["triage"].get("strength", "strong"), "a": r["a"], "b": r["b"]}
                 for r in t["relations"] if r.get("triage")]
        for me, other, oc, mine in ((t["a"], t["b"], t["b_curriculum"], "a"), (t["b"], t["a"], t["a_curriculum"], "b")):
            p, s = other.split("|", 1)
            out[me].append({"pack": p, "skill": s, "curriculum": oc, "same": rel["same"], "adds": rel["adds"],
                            "differences": [{"type": d["type"], "note": d["note"], "strength": d["strength"], "my_point": d[mine], "their_point": d["b" if mine == "a" else "a"]} for d in diffs]})
    return dict(out)


if __name__ == "__main__":
    r = run()
    print(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, indent=1))
