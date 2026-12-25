# Vidya Open: collect every gap lesson (API batch rounds + cloud) into one list and check it as a whole (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Writes runs/gaps/all_gap_lessons.jsonl (one line per lesson: field, level, source codes, writer, lesson) and
runs/gaps/gap_check.json. Batch rounds are read with the request file they were sent from (batch_sent*.json names it;
the (rid, topic number) pairs map to source codes). Checks across ALL gap lessons and the existing lessons:
  ids        an id used by two lessons, or by an existing lesson
  titles     the same title (case-insensitive) twice in one field
  terms      a key term (first form, term-gate spelling) taught by two lessons of one field, or by an existing lesson
  near       two lessons of one field whose title+body sentence embeddings have cosine >= NEAR (MiniLM)
  shape      gen_lessons.check_lesson errors
  answers    an accepted alternative that is another lesson's key term or accepted answer; two lessons that teach one term under two names
  sentences  a text that is word for word the same in two lessons of one field (D69 addendum 7)
  length     limits of the writing prompt that check_lesson does not test: body paragraphs of 2 or 3 sentences, easy and deep of 1 or 2
Moves to another field (gap_refile.py, runs/gaps/gap_refile.jsonl; D69 addendum 3) are applied first.
A joined section that got a lesson of its own (gap_split.py, request ids S...; D69 addendum 4) takes its source codes with it:
the lesson it was joined to keeps only the other codes (the removed ones stay visible as sources_split_off).
Hand fixes (scripts/added_content/gap_fix.py, runs/gaps/gap_fixes.jsonl, keyed by the lesson's original reference
writer:rid:id) are applied before the checks.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import gen_lessons as G                                         # noqa: E402
from term_check import norm                                     # noqa: E402

GAPS = HERE / "runs" / "gaps"
NEAR = 0.90


REQUEST_INDEX = GAPS / "batch_requests_index.json"


def request_file(commit: str) -> dict:
    """The request file a batch round was sent from, read from the git history. A copy without that history (the release
    zip, a shallow clone) uses runs/gaps/batch_requests_index.json: the field and level of every request of that commit,
    the only two values that are read here (written and compared with the history by `gap_collect.py request-index`)."""
    repo = ROOT if (ROOT / ".git").exists() else Path(os.environ.get("VIDYA_GIT", "/home/user/vidya-open"))   # work copy: the clone
    try:
        out = subprocess.run(["git", "-C", str(repo), "show", f"{commit}:scripts/added_content/gap_requests.json"],
                             capture_output=True, text=True, check=True).stdout
    except (subprocess.CalledProcessError, FileNotFoundError):
        idx = json.loads(REQUEST_INDEX.read_text(encoding="utf-8"))["commits"][commit]["requests"]
        return {rid: {"rid": rid, "field": f, "level": lv} for rid, (f, lv) in idx.items()}
    return {r["rid"]: r for r in json.loads(out)["requests"]}


def request_index() -> None:
    """Write runs/gaps/batch_requests_index.json from the git history, or compare the file with the history when it exists."""
    import hashlib
    repo = ROOT if (ROOT / ".git").exists() else Path(os.environ.get("VIDYA_GIT", "/home/user/vidya-open"))
    commits = {}
    for bs in (GAPS / "batch_sent.json", GAPS / "batch_sent_r2.json"):
        c = json.loads(bs.read_text(encoding="utf-8"))["request_file_commit"]
        out = subprocess.run(["git", "-C", str(repo), "show", f"{c}:scripts/added_content/gap_requests.json"],
                             capture_output=True, text=True, check=True).stdout
        commits[c] = {"batch_file": bs.name, "gap_requests_sha256": hashlib.sha256(out.encode("utf-8")).hexdigest(),
                      "requests": {r["rid"]: [r["field"], r["level"]] for r in json.loads(out)["requests"]}}
    new = {"what": "Field and level of every request in scripts/added_content/gap_requests.json as it was at the commit a batch "
                   "round was sent from. gap_collect.request_file() reads it when the git history is not there.",
           "columns": ["field", "level"], "commits": commits}
    if REQUEST_INDEX.exists():
        same = json.loads(REQUEST_INDEX.read_text(encoding="utf-8")) == new
        print("batch_requests_index.json:", "equals the git history" if same else "DIFFERS from the git history")
        sys.exit(0 if same else 1)
    REQUEST_INDEX.write_text(json.dumps(new, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("written", REQUEST_INDEX, {c: len(v["requests"]) for c, v in commits.items()})


def fixes() -> dict:
    f = GAPS / "gap_fixes.jsonl"
    out = {}
    if f.exists():
        for x in f.read_text(encoding="utf-8").splitlines():
            if x.strip():
                d = json.loads(x)
                out[d["ref"]] = d                               # the last fix of a lesson counts
    return out


def collect(apply_fixes: bool = True) -> list[dict]:
    rows = _collect()
    fx = fixes() if apply_fixes else {}
    for r in rows:
        r["ref"] = f"{r['writer']}:{r['rid']}:{r['lesson'].get('id')}"
        if r["ref"] in fx:
            r["lesson"], r["fixed"] = fx[r["ref"]]["lesson"], fx[r["ref"]].get("why", "fixed")
    mv = moves2()
    for r in rows:
        to = mv.get(r["ref"])
        if to and to != r["field"]:                             # D69 addendum 11: two blind readers named the same other field
            r["filed_as"], r["field"] = r.get("filed_as") or r["field"], to
    split_sources(rows)
    return rows


def moves2() -> dict:
    """Moves decided after the blind reading (gap_refile.py apply2, runs/gaps/gap_refile2.jsonl): lesson reference -> field."""
    f = GAPS / "gap_refile2.jsonl"
    if not f.exists() or "--no-moves2" in sys.argv:
        return {}
    return {m["ref"]: m["to"] for m in map(json.loads, filter(str.strip, f.read_text(encoding="utf-8").splitlines()))}


def split_sources(rows: list[dict]) -> None:
    """D69 addendum 4: a joined section that got a lesson of its own takes its source codes with it. The lesson it was
    joined to (named by gap_split.json) loses one entry per code (some sources use one code for several statements)."""
    sp, dec = HERE / "gap_requests_split.json", GAPS / "gap_split.json"
    for r in rows:
        if str(r["rid"]).startswith("S"):
            r["split"] = True
    if not (sp.exists() and dec.exists()):
        return
    by_ref = {r["ref"]: r for r in rows}
    was = {d["item"]: d["lesson_ref"] for d in json.loads(dec.read_text(encoding="utf-8"))["decisions"]}
    for g in json.loads(sp.read_text(encoding="utf-8"))["groups"]:
        r = by_ref[was[g["id"].split("+")[1].rstrip("F")]]
        for s in g["sources"]:
            code = f"{s['curriculum']}:{s['code']}"
            if code in r["sources"]:
                r["sources"] = list(r["sources"])
                r["sources"].remove(code)
                r.setdefault("sources_split_off", []).append(code)
            else:
                r.setdefault("split_code_not_found", []).append(code)


def _collect() -> list[dict]:
    rows = []
    for bs, res in ((GAPS / "batch_sent.json", GAPS / "results.jsonl"), (GAPS / "batch_sent_r2.json", GAPS / "r2" / "results.jsonl")):
        if not (bs.exists() and res.exists()):
            continue
        b = json.loads(bs.read_text(encoding="utf-8"))
        src = {(t["rid"], t["n"]): t["sources"] for t in b["topics"]}
        reqs = request_file(b["request_file_commit"])
        for x in res.read_text(encoding="utf-8").splitlines():
            if not x.strip():
                continue
            row = json.loads(x)
            r = reqs[row["rid"]]
            for l in json.loads(row["text"])["lessons"]:
                rows.append({"writer": f"api_round{b.get('round', 1)}", "rid": row["rid"], "field": r["field"], "level": r["level"],
                             "sources": src.get((row["rid"], l["topic"]), []), "lesson": l})
    cl = GAPS / "cloud_lessons.jsonl"
    mv = moves()
    for x in cl.read_text(encoding="utf-8").splitlines():
        if x.strip():
            c = json.loads(x)
            row = {"writer": "cloud", "rid": c.get("rid") or c.get("rid_v1"), "field": c["field"], "level": c["level"], "sources": c["sources"], "lesson": c["lesson"]}
            to = mv.get((c.get("rid"), c["lesson"].get("topic")))
            if to and to != c["field"]:                         # D69 addendum 3: two independent readings named the same other field
                row["filed_as"], row["field"] = c["field"], to
            rows.append(row)
    return rows


def moves() -> dict:
    f = GAPS / "gap_refile.jsonl"
    if not f.exists() or "--no-moves" in sys.argv:
        return {}
    return {(m["rid"], m["topic"]): m["to"] for m in map(json.loads, filter(str.strip, f.read_text(encoding="utf-8").splitlines()))}


ABBR = re.compile(r"\b(e\.g|i\.e|etc|vs|Dr|Mr|Mrs|Ms|St|Jr|Sr|Prof|approx|cf|Fig|U\.S|U\.K)\.|\bNo\.(?=\s\d)|\bc\.(?=\s\d)")
VERSUS = re.compile(r"(\b[A-Z][\w'\u2019]+[.\u2027]?\s)v\.(?=\s[A-Z])")           # Brown v. Board of Education
COMPANY = re.compile(r"(\b[A-Z][a-z]+\s)(Co|Inc|Corp)\.")                  # New York Times Co. v. Sullivan
INITIALS = re.compile(r"(?:\b[A-Z]\.\s?){2,}")                           # H. G. Wells, W. E. B. Du Bois
MIDDLE = re.compile(r"(\b[A-Z][a-z]+\s)([A-Z])\.(?=\s[A-Z][a-z])")        # George H. Bush
FIRST = re.compile(r"(^|[.!?]\s+)([A-Z])\.(?=\s[A-Z])|\b([A-Z])\.(?=\s[A-Z][a-z]+\s[A-Z][a-z])")   # C. Wright Mills


def sentences(text: str) -> int:
    """How many sentences a text has: a full stop, ! or ? followed by a space and a capital letter or digit ends one.
    Common abbreviations, initials of names and the "v." of case names do not (the first version of 22 Dec 15:20 UTC
    counted initials as sentence ends and took every "c." and "v." for an abbreviation; corrected the same day,
    D69 addendum 6). A count, not a parser: a text it flags is read by a person before it is changed."""
    dot = "\u2027"
    t = (text or "").strip()
    t = ABBR.sub(lambda m: m.group(0).replace(".", dot), t)
    t = COMPANY.sub(lambda m: m.group(1) + m.group(2) + dot, t)
    t = VERSUS.sub(lambda m: m.group(1) + "v" + dot, t)
    t = INITIALS.sub(lambda m: m.group(0).replace(".", dot), t)
    t = MIDDLE.sub(lambda m: m.group(1) + m.group(2) + dot, t)
    t = FIRST.sub(lambda m: m.group(0).replace(".", dot) if m.group(3) else (m.group(1) or "") + m.group(2) + dot, t)
    return len([x for x in re.split(r"(?<=[.!?])[\"'\u2019\u201d)\]]*\s+(?=[\"'\u2018\u201c(\[]*[A-Z0-9])", t) if x.strip()])


def length(l: dict) -> list[str]:
    """The length limits of the writing prompt that gen_lessons.check_lesson does not check (D69 addendum 6)."""
    out = []
    body = l.get("body") or []
    for i, p in enumerate(body, 1):
        n = sentences(p)
        if not 2 <= n <= 3:
            out.append(f"body paragraph {i} has {n} sentences: each of the 2 paragraphs has 2 or 3")
    for k in ("easy", "deep"):
        if sentences(l.get(k) or "") > 2:
            out.append(f"'{k}' has {sentences(l.get(k) or '')} sentences: 1 or 2")
    return out


ORDER = {"api_round1": 0, "api_round2": 1, "cloud": 2}
NUMBER = re.compile(r"^[0-9 .,%\u00b0/-]+$")


def rank(r: dict) -> tuple:
    """Keeper order of a repeat: the lowest level, then API round 1, API round 2, cloud, then request id."""
    return (r["level"], ORDER.get(r["writer"], 9), r["rid"], r["lesson"].get("id", ""))


def forms(l: dict) -> list[list[str]]:
    """Every accepted answer of each blank, normalised; the key term first."""
    return [[norm(m[0])] + [norm(a) for a in m[1].split("|") if a.strip()] for f in l.get("facts") or [] for m in G.GAP.findall(f)]


def answers(rows: list[dict]) -> dict:
    """D69 addendum 7, rules 1 to 4. Returns drop (ref -> alternatives to remove, with the reason) and same_term (ref -> reason)."""
    idx = json.loads((ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
    exc = {k for k, v in json.loads((ROOT / "data" / "added" / "term_exceptions.json").read_text(encoding="utf-8"))["keys"].items() if v.get("all")}
    old_key, old_any = defaultdict(dict), defaultdict(dict)
    for l in idx:
        for k in l.get("keys") or []:
            old_key[l["field"]][k] = l["id"]
        for t in l.get("terms") or []:
            old_any[l["field"]].setdefault(norm(t), l["id"])
    skip = lambda t: bool(NUMBER.match(t)) or t in exc              # noqa: E731
    byf = defaultdict(list)
    for r in rows:
        byf[r["field"]].append(r)
    drop, same = defaultdict(dict), defaultdict(list)
    for f, rs in byf.items():
        rs = sorted(rs, key=rank)
        key_of = {}
        for r in rs:
            for fs in forms(r["lesson"]):
                key_of.setdefault(fs[0], (r, fs))
        alt_seen = {}
        for r in rs:
            for fs in forms(r["lesson"]):
                k = fs[0]
                if skip(k):
                    continue
                if k in old_any[f] and k not in old_key[f]:
                    same[r["ref"]].append(f"key term {k!r} is accepted as another name by the existing lesson {old_any[f][k]}: replace this fact with another true fact on another key term")
                for a in fs[1:]:
                    if a == k or skip(a):
                        continue
                    if a in old_key[f]:
                        drop[r["ref"]][a] = f"key term of the existing lesson {old_key[f][a]}"
                    elif a in key_of and key_of[a][0]["ref"] != r["ref"]:
                        other, of = key_of[a]
                        if k in of:                             # each accepts the other's key term: one term, two names
                            if rank(r) > rank(other):
                                same[r["ref"]].append(f"key term {k!r} is the same term as {a!r} of {other['ref']} ({other['lesson'].get('title')}; each lesson accepts the other's key term): replace this fact with another true fact on another key term")
                        else:
                            drop[r["ref"]][a] = f"key term of {other['ref']}"
                    elif a in old_any[f]:
                        drop[r["ref"]][a] = f"accepted answer of the existing lesson {old_any[f][a]}"
                    elif a in alt_seen and alt_seen[a] != r["ref"]:
                        drop[r["ref"]][a] = f"accepted answer of {alt_seen[a]}"
                    else:
                        alt_seen.setdefault(a, r["ref"])
    return {"drop": {k: v for k, v in drop.items()}, "same_term": dict(same)}


PARTS = (("fact", lambda l: l.get("facts") or []), ("example question", lambda l: [(l.get("example") or {}).get("q", "")]),
         ("'Some people think' sentence", lambda l: [(l.get("mistake") or {}).get("mistake", "")]), ("quiz question", lambda l: [(l.get("mcq") or {}).get("q", "")]),
         ("'easy' text", lambda l: [l.get("easy", "")]), ("summary", lambda l: [l.get("summary", "")]), ("body paragraph", lambda l: l.get("body") or []))


def sentences_twice(rows: list[dict]) -> dict:
    """D69 addendum 7, rule 5: ref -> texts that are word for word those of the keeper in the same field."""
    from term_check import sent
    seen, out = defaultdict(list), defaultdict(list)
    for r in rows:
        for kind, get in PARTS:
            for t in get(r["lesson"]):
                if sent(t):
                    seen[(r["field"], kind, sent(t))].append(r)
    for (f, kind, t), rs in seen.items():
        if len({r["ref"] for r in rs}) > 1:
            keep = min(rs, key=rank)
            for r in rs:
                if r["ref"] != keep["ref"]:
                    out[r["ref"]].append(f"its {kind} is word for word that of {keep['ref']} ({keep['lesson'].get('title')}): write a different one that fits this lesson" + (" (another true fact on another key term)" if kind == "fact" else ""))
    return dict(out)


def keys(l: dict) -> list[str]:
    return [norm(m[0]) for f in l.get("facts") or [] for m in G.GAP.findall(f)]


def main() -> None:
    rows = collect()
    (GAPS / "all_gap_lessons.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    idx = json.loads((ROOT / "runs" / "added" / "term_index.json").read_text(encoding="utf-8"))
    old_ids = {l["id"] for l in idx}
    old_terms = defaultdict(dict)
    for l in idx:
        for t in l.get("keys") or []:
            old_terms[l["field"]][t] = l["id"]
    ref = lambda r: r["ref"]                                     # noqa: E731
    ids, titles, terms = defaultdict(list), defaultdict(list), defaultdict(list)
    shape = {}
    for r in rows:
        l = r["lesson"]
        ids[l.get("id")].append(ref(r))
        titles[(r["field"], (l.get("title") or "").strip().lower())].append(ref(r))
        for k in keys(l):
            terms[(r["field"], k)].append(ref(r))
        e = G.check_lesson(l)
        if e:
            shape[ref(r)] = e
    out = {
        "lessons": len(rows), "fixed": sum(1 for r in rows if r.get("fixed")), "moved": sum(1 for r in rows if r.get("filed_as")), "split": sum(1 for r in rows if r.get("split")), "lessons_that_gave_sources_to_a_split": sum(1 for r in rows if r.get("sources_split_off")), "without_sources": [r["ref"] for r in rows if not r["sources"]], "split_code_not_found": sum(len(r.get("split_code_not_found") or []) for r in rows), "by_writer": {w: sum(r["writer"] == w for r in rows) for w in sorted({r["writer"] for r in rows})},
        "ids_twice": {k: v for k, v in ids.items() if len(v) > 1},
        "ids_existing": sorted(k for k in ids if k in old_ids),
        "titles_twice": {f"{f}|{t}": v for (f, t), v in titles.items() if len(v) > 1},
        "terms_twice": {f"{f}|{t}": v for (f, t), v in terms.items() if len(v) > 1},
        "terms_existing": {f"{f}|{t}": v + [old_terms[f][t]] for (f, t), v in terms.items() if t in old_terms[f]},
        "shape": shape,
        "length": {ref(r): m for r in rows for m in [length(r["lesson"])] if m},
    }
    ans = answers(rows)
    out["answers_to_remove"] = ans["drop"]
    out["same_term_two_names"] = ans["same_term"]
    out["sentences_twice"] = sentences_twice(rows)
    if "--no-near" not in sys.argv:
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        from sentence_transformers import SentenceTransformer
        import numpy as np
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        byf = defaultdict(list)
        for r in rows:
            byf[r["field"]].append(r)
        near = []
        for f, rs in sorted(byf.items()):
            if len(rs) < 2:
                continue
            e = model.encode([r["lesson"].get("title", "") + ". " + " ".join(r["lesson"].get("body") or []) for r in rs],
                             normalize_embeddings=True, batch_size=64)
            s = e @ e.T
            ii, jj = np.where(np.triu(s, 1) >= NEAR)
            near += [{"field": f, "a": ref(rs[i]), "b": ref(rs[j]), "a_title": rs[i]["lesson"].get("title"), "b_title": rs[j]["lesson"].get("title"),
                      "a_level": rs[i]["level"], "b_level": rs[j]["level"], "cos": round(float(s[i, j]), 3)} for i, j in zip(ii, jj)]
        out["near"] = sorted(near, key=lambda x: -x["cos"])
        out["near_min"] = NEAR
    (GAPS / "gap_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: (len(v) if isinstance(v, (dict, list)) else v) for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    request_index() if "request-index" in sys.argv[1:] else main()
