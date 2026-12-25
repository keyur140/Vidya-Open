#!/usr/bin/env python3
# Vidya Open: the lesson finder on a new set of 80 searches (registered plan, section 6d-3). Decision D72, addendum 1.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The plan: "a new set of 80 searches is written after the freeze (same kinds: spelling slips, everyday words, partial
words, questions) and the finder is not changed before it is scored."

  draw FROZEN       which lesson each search is for: drawn by seed from the 167 lessons of the frozen build, so that
                    nobody picks lessons that are easy to find. Writes data/search/confirmatory_draw.json and the two
                    files the writer gets (lesson descriptions, tasks).
  assemble FILE [EXTRA_FILE]
                    the writer's file, checked by fixed rules; the first valid searches of each kind, in draw order,
                    become data/search/confirmatory_queries.json. Nothing is reworded.
  extra FROZEN WRITER_DIR
                    only if a kind ended short of its number: twice the missing number of further lessons for that
                    kind, drawn with the next seed from the lessons not yet drawn for it. A second writer of the same
                    kind writes for them, and `assemble FILE EXTRA_FILE` is run again. There is no third round.
  score FROZEN      the unchanged finder of the frozen build on the new set (tests/js/search_eval_set.js), with exact
                    95% intervals; the development set again as a check of the scoring program; and, apart and
                    labelled, the new set on the lessons of this build.

FROZEN is a folder with the registered commit 7bdf0c5 (the registered zip unpacked, or `git archive 7bdf0c5 | tar -x`)."""
from __future__ import annotations

import hashlib
import json
import random
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.study.stats import clopper_pearson   # noqa: E402

SEED = 7967
# kind: (searches kept, tasks drawn). The numbers kept are those of the development set (D27).
KINDS = {"typo": (20, 26), "everyday": (38, 48), "question": (10, 14), "prefix": (12, 16)}
DATA, RUNS = ROOT / "data" / "search", ROOT / "runs" / "search"


def lessons(frozen: Path) -> list[dict]:
    out = []
    for f in sorted((frozen / "app" / "packs").glob("*-en.json")):
        p = json.loads(f.read_text(encoding="utf-8"))
        for s in p["skills"]:
            out.append({"id": s["id"], "subject": p["title"], "ages": s.get("ages"), "title": s["title"],
                        "what_it_teaches": s.get("summary") or "", "aims": s.get("objectives") or []})
    assert len({x["id"] for x in out}) == len(out), "lesson ids must be unique in the frozen build"
    return sorted(out, key=lambda x: x["id"])


def draw(frozen: Path, writer_dir: Path) -> None:
    ls = lessons(frozen)
    rng = random.Random(SEED)
    tasks = []
    for kind, (_, n) in KINDS.items():                      # one stream, kinds in this order; no lesson twice within a kind
        for x in rng.sample(ls, n):
            tasks.append({"task": len(tasks) + 1, "kind": kind, "lesson": x["id"]})
    DATA.mkdir(parents=True, exist_ok=True)
    desc = json.dumps(ls, indent=1, ensure_ascii=False) + "\n"
    (DATA / "confirmatory_draw.json").write_text(json.dumps({
        "about": "Lesson finder, confirmatory set (plan section 6d-3; decision D72 addendum 1): which lesson each search is for. "
                 "Drawn by seed before any search was written.",
        "seed": SEED, "lessons_in_the_frozen_build": len(ls), "kept_and_drawn_per_kind": KINDS,
        "lesson_descriptions_sha256": hashlib.sha256(desc.encode()).hexdigest(), "tasks": tasks}, indent=1) + "\n", encoding="utf-8")
    writer_dir.mkdir(parents=True, exist_ok=True)
    (writer_dir / "lessons.json").write_text(desc, encoding="utf-8")
    (writer_dir / "tasks.json").write_text(json.dumps(tasks, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"lessons": len(ls), "tasks": len(tasks), "different_lessons_drawn": len({t["lesson"] for t in tasks})}))


def extra(frozen: Path, writer_dir: Path) -> None:
    d = json.loads((DATA / "confirmatory_draw.json").read_text(encoding="utf-8"))
    kept = json.loads((DATA / "confirmatory_queries.json").read_text(encoding="utf-8"))["kept_per_kind"]
    short = {k: KINDS[k][0] - kept[k] for k in KINDS if kept[k] < KINDS[k][0]}
    if not short:
        sys.exit("no kind is short of its number: no further lessons are drawn")
    if (DATA / "confirmatory_draw_extra.json").exists():
        sys.exit("the further lessons were already drawn: there is no third round")
    ls = lessons(frozen)
    rng = random.Random(SEED + 1)
    tasks = []
    for kind in KINDS:                                      # the same order of kinds; lessons not yet drawn for the kind
        if kind in short:
            drawn = {t["lesson"] for t in d["tasks"] if t["kind"] == kind}
            for x in rng.sample([x for x in ls if x["id"] not in drawn], 2 * short[kind]):
                tasks.append({"task": len(d["tasks"]) + len(tasks) + 1, "kind": kind, "lesson": x["id"]})
    (DATA / "confirmatory_draw_extra.json").write_text(json.dumps({
        "about": "Lesson finder, confirmatory set: further lessons, drawn because a kind ended short of its number "
                 "(decision D72 addendum 1). Twice the missing number for each such kind.",
        "seed": SEED + 1, "missing_per_kind": short, "tasks": tasks}, indent=1) + "\n", encoding="utf-8")
    (writer_dir / "tasks_extra.json").write_text(json.dumps(tasks, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"missing_per_kind": short, "further_tasks": len(tasks)}))


def assemble(writer_file: Path, extra_file: Path | None = None) -> None:
    raw = writer_file.read_bytes()
    rows = json.loads(raw)
    d = json.loads((DATA / "confirmatory_draw.json").read_text(encoding="utf-8"))
    raw2 = None
    if extra_file is not None:                              # the second writer's file, for the further lessons
        raw2 = extra_file.read_bytes()
        rows = rows + json.loads(raw2)
        d["tasks"] = d["tasks"] + json.loads((DATA / "confirmatory_draw_extra.json").read_text(encoding="utf-8"))["tasks"]
    dev = {q[0].strip().lower() for q in json.loads((DATA / "dev_queries.json").read_text(encoding="utf-8"))["queries"]}
    by_task = {r["task"]: r for r in rows}
    kept, left_out, seen, count = [], [], set(), {k: 0 for k in KINDS}
    for t in d["tasks"]:                                    # draw order; the first valid ones of each kind are kept
        r, why = by_task.get(t["task"]), None
        q = (r or {}).get("query")
        if r is None or r.get("kind") != t["kind"] or r.get("lesson") != t["lesson"]:
            why = "the writer's row does not fit the task"
        elif q is None:
            why = "the writer found no sensible search of this kind: " + str(r.get("reason", ""))[:120]
        elif not isinstance(q, str) or not q.strip() or len(q.strip()) > 60:
            why = "empty or longer than 60 characters"
        elif q.strip().lower() in dev:
            why = "the same as a development search"
        elif q.strip().lower() in seen:
            why = "the same as an earlier search of this set"
        elif t["kind"] == "prefix" and not re.fullmatch(r"[a-z]{3,6}", q.strip().lower()):
            why = "a partial word must be one word of 3 to 6 letters"
        elif count[t["kind"]] >= KINDS[t["kind"]][0]:
            why = "spare: this kind already has its number of searches"
        if why:
            left_out.append({"task": t["task"], "kind": t["kind"], "lesson": t["lesson"], "why": why})
            continue
        q = q.strip().lower()
        seen.add(q); count[t["kind"]] += 1
        kept.append([q, t["lesson"], t["kind"]])
    short = {k: KINDS[k][0] - count[k] for k in KINDS if count[k] < KINDS[k][0]}
    (DATA / "confirmatory_writer_output.json").write_bytes(raw)        # the writer's file, byte for byte
    if raw2 is not None:
        (DATA / "confirmatory_writer_output_extra.json").write_bytes(raw2)
    (DATA / "confirmatory_queries.json").write_text(json.dumps({
        "about": "Lesson finder, confirmatory set (plan section 6d-3; decision D72 addendum 1). Written after the freeze by a "
                 "separate AI writer that had not seen the finder, its word list or the development searches. Each entry: what a "
                 "learner might type, the lesson it is for (drawn by seed), and the kind. Author: KEYUR SHAILESHKUMAR PATEL "
                 "(ORCID https://orcid.org/0009-0008-5261-043X); conducted independently; not an official Brunel University London project.",
        "seed": SEED, "writer_output_sha256": hashlib.sha256(raw).hexdigest(),
        **({"second_writer_output_sha256": hashlib.sha256(raw2).hexdigest()} if raw2 is not None else {}),
        "kept_per_kind": count, "left_out": left_out,
        "queries": kept}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"kept": count, "total": len(kept), "left_out": len(left_out), "kinds_short_of_their_number": short}))
    if short and raw2 is None:
        sys.exit("a kind has too few valid searches: run `extra`, a second writer writes for the further lessons, nothing is scored yet")
    if short:
        sys.exit("a kind is still short after the further lessons: nothing is scored; the author is asked")


def _score(build: Path, set_file: Path, out: Path) -> dict:
    subprocess.run(["node", str(ROOT / "tests" / "js" / "search_eval_set.js"), str(build), str(set_file), str(out)], check=True, capture_output=True)
    res = json.loads(out.read_text(encoding="utf-8"))
    for k in res["right_lesson_in_top_3"].values():         # exact 95% interval for each count
        for m in ("old", "no_word_list", "finder"):
            lo, hi = clopper_pearson(k[m], k["n"])
            k[m + "_ci95"] = [round(lo, 4), round(hi, 4)]
    res["build"] = "the frozen build (registered commit 7bdf0c5)" if build != ROOT else "this build (all English packs in app/packs)"
    res["searches"] = str(set_file.relative_to(ROOT))
    res["finder_sha256"] = {f: hashlib.sha256((build / f).read_bytes()).hexdigest() for f in ("app/js/search.js", "app/data/search_words.json")}
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return res


def score(frozen: Path) -> None:
    new, dev = DATA / "confirmatory_queries.json", DATA / "dev_queries.json"
    kept = json.loads(new.read_text(encoding="utf-8"))["kept_per_kind"]
    if kept != {k: v[0] for k, v in KINDS.items()}:
        sys.exit("the set does not have its number of searches of every kind: nothing is scored")
    a = _score(frozen, new, RUNS / "confirmatory_eval.json")
    b = _score(frozen, dev, RUNS / "dev_eval_frozen_build.json")
    c = _score(ROOT, new, RUNS / "confirmatory_eval_this_build.json")
    same = a["finder_sha256"] == c["finder_sha256"]
    print(json.dumps({"new_set_frozen_build": a["right_lesson_in_top_3"]["all"], "development_set_frozen_build": b["right_lesson_in_top_3"]["all"],
                      "new_set_this_build": {"lessons": c["lessons"], **c["right_lesson_in_top_3"]["all"]},
                      "finder_files_identical_in_both_builds": same}, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "draw" and len(sys.argv) == 4:
        draw(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve())
    elif cmd == "assemble" and len(sys.argv) in (3, 4):
        assemble(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve() if len(sys.argv) == 4 else None)
    elif cmd == "extra" and len(sys.argv) == 4:
        extra(Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve())
    elif cmd == "score" and len(sys.argv) == 3:
        score(Path(sys.argv[2]).resolve())
    else:
        sys.exit("usage: finder_check.py draw FROZEN WRITER_DIR | assemble WRITER_FILE [EXTRA_FILE] | extra FROZEN WRITER_DIR | score FROZEN")
