#!/usr/bin/env python3
# Vidya Open: Study 4b, the cross-check of the England lessons' key points, finished in several processes (decision D72)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Study 4b of the registered plan (section 6d-2, decision D36) asks, for every key point of the England lessons, how many
publisher families outside Oak's own family state the same thing. The frozen tool `python -m vidya.oak_crosscheck` does
this one key point after another in one process and had checked 7,064 key points by 21 November 2026.

This runner finishes the list. For every key point text without a result it makes the same call of the frozen checker
as the frozen tool,
    vidya.verify3.verify_fact(text, OpenStaxIndex(), vidya.oak_crosscheck.enabled())
and stores the same fields in the same file, `runs/oak/crosscheck.jsonl`. `vidya/verify3.py`, `vidya/nli.py` and
`vidya/oak_crosscheck.py` are not changed. The checker decides each key point by itself, so the order and the number of
processes do not change a result. Rows already in the file are never written again.

A key point text that occurs in several lessons is checked once. Every other place of the same text gets a row with the
same result and the field `same_text_as` (pack/lesson/number of the row that was checked), so that every lesson has a row
for each of its key points.

Usage, from the repository root (the checker's settings are its defaults: VIDYA_MATCH=meaning; the circular-fact guard G4
cannot apply, because a key point has no marked answer, and the cross-check does not read the checker's status):
  python3 scripts/confirmatory/study4b_crosscheck.py count           numbers only, changes nothing
  ... study4b_crosscheck.py shard K N    one of N processes side by side: the texts whose position in the list of texts
                                         without a result leaves the remainder K when divided by N (resumable)
  ... study4b_crosscheck.py dropped [OUT.json]
                                         which texts of this run had a live search (NASA, MedlinePlus) without a stored
                                         answer; same test as scripts/added_content/gap_factcheck_dropped.py
  ... study4b_crosscheck.py recheck IDS.json
                                         the texts that `dropped` lists are checked once more in this one process; both
                                         results are kept in runs/oak/study4b/recheck.json and the new one counts
  ... study4b_crosscheck.py merge        appends the new rows to runs/oak/crosscheck.jsonl in the order of the frozen list
                                         and writes runs/oak/study4b/contradictions.json and manifest.json
  ... study4b_crosscheck.py summary      writes runs/oak/study4b/summary.json: the numbers the plan asks for
  ... study4b_crosscheck.py selftest N   checks N texts that already have a result, writes nothing into the result files
                                         and prints only whether the stored fields have the frozen tool's names
Run the shards with PYTHON_CPU_COUNT=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 and never more than 4 of them: every text sends
one search to MedlinePlus, whose service allows 85 requests a minute from one address (see D69 addendum 21).
"""
from __future__ import annotations

import calendar
import json
import sys
import time
import urllib.parse
from collections import Counter, OrderedDict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from vidya import oak_crosscheck as C  # noqa: E402
from vidya import verify3 as V  # noqa: E402
from vidya.provenance import run_manifest, sha256_bytes, write_json  # noqa: E402

PART = ROOT / "runs" / "oak" / "study4b"
FROZEN_FIELDS = ("pack", "skill", "i", "fact_sha256", "other_families", "n_other_families", "contradictions", "supports",
                 "checked_utc", "checker")


def place(r: dict) -> str:
    return f"{r['pack']}/{r['skill']}/{r['i']}"


def file_rows() -> list[dict]:
    if not C.OUT.exists():
        return []
    return [json.loads(l) for l in C.OUT.read_text(encoding="utf-8").split("\n") if l.strip()]


def texts_to_do() -> list[dict]:
    """The first place of every key point text that has no row in the result file, in the order of the frozen list."""
    seen = {r["fact_sha256"] for r in file_rows()}
    first = OrderedDict()
    for r in C.queue():
        if r["fact_sha256"] not in seen:
            first.setdefault(r["fact_sha256"], r)
    return list(first.values())


def shard_rows() -> dict:
    """sha -> the row a shard stored (the last one, if a text was stored twice after a stop)."""
    done = {}
    for f in sorted(PART.glob("partial.shard*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                try:
                    o = json.loads(l)
                except ValueError:      # a line cut off by a stop of the machine: the text is checked again
                    continue
                done[o["fact_sha256"]] = o
    return done


def recheck_rows() -> dict:
    f = PART / "recheck.json"
    return {o["fact_sha256"]: o for o in json.loads(f.read_text(encoding="utf-8"))["second_results"]} if f.exists() else {}


def check(r: dict, ox, ena) -> dict:
    """The frozen tool's row for one key point, plus what the result file does not hold (kept beside it)."""
    res = V.verify_fact(r["raw"], ox, ena)
    fams = [f for f in res["publishers_supporting"] if f != C.OAK_FAMILY]
    row = {k: r[k] for k in ("pack", "skill", "i", "fact_sha256")} | {
        "other_families": fams, "n_other_families": len(fams), "contradictions": len(res["contradictions"]),
        "supports": [{k: s[k] for k in ("publisher", "family", "url", "window_sha256")} for s in res["supports"]],
        "checked_utc": res["checked_utc"], "checker": "verify3 v7"}
    row["_extra"] = {"contradiction_list": res["contradictions"],
                     "errors": {p: v for p, v in res["checked"].items() if str(v).startswith("error")}}
    return row


def _judges(tag: str):
    """The three judges with this process's own copy of each judgment cache, so no process overwrites another's file."""
    from vidya.nli import judge, judge2, judge3
    js = [judge(), judge2(), judge3()]
    for j in js:
        j.cache_path = j.cache_path.with_name(j.cache_path.stem + f".{tag}.json")
        if j.cache_path.exists():           # this process's own additions from before a stop
            try:
                j.cache.update(json.loads(j.cache_path.read_text()))
            except ValueError:
                pass

    def save():                             # nli.Judge.save, written to a temporary file first so a stop cannot cut it
        for j in js:
            if j.new:
                tmp = j.cache_path.with_name(j.cache_path.name + ".tmp")
                tmp.write_text(json.dumps(j.cache))
                tmp.replace(j.cache_path)
                j.new = 0
    return save


def shard(k: int, n: int):
    done = shard_rows()
    todo = [r for i, r in enumerate(texts_to_do()) if i % n == k and r["fact_sha256"] not in done]
    print(f"shard {k} of {n}: {len(todo)} key point texts to do", flush=True)
    save = _judges(f"oakshard{k}of{n}")
    ox, ena = V.OpenStaxIndex(), C.enabled()
    PART.mkdir(parents=True, exist_ok=True)
    with (PART / f"partial.shard{k}of{n}.jsonl").open("a", encoding="utf-8") as pf:
        for i, r in enumerate(todo, 1):
            pf.write(json.dumps(check(r, ox, ena), ensure_ascii=False) + "\n"); pf.flush()
            if i % 20 == 0:
                print(f"  checked {i}/{len(todo)}", flush=True)
                save()
    save()
    print("shard done", flush=True)


# ------------------------------------------------------------------ live searches without a stored answer (D69 addendum 21)
def _cfile(url: str) -> Path:
    return V.CACHE / (sha256_bytes(url.encode())[:24] + ".bin")


def _answered(url: str, t: float) -> bool:
    f = _cfile(url)
    return f.exists() and t - 24 * 3600 <= f.stat().st_mtime <= t + 120


def dropped(out: Path | None):
    raw = {r["fact_sha256"]: r["raw"] for r in C.queue()}
    rows = {**shard_rows(), **recheck_rows()}
    bad = {"medlineplus": [], "nasa_search": [], "nasa_page": []}
    for sha, o in rows.items():
        fact, key, _ = V.parse_fact(raw[sha])
        q = urllib.parse.quote(V.query_for(fact, key))
        t = calendar.timegm(time.strptime(o["checked_utc"], "%Y-%m-%dT%H:%M:%SZ"))
        m = f"https://wsearch.nlm.nih.gov/ws/query?db=healthTopics&term={q}&retmax=3"
        if not _answered(m, t) or not (b"<nlmSearchResult" in _cfile(m).read_bytes() and b"<count>" in _cfile(m).read_bytes()):
            bad["medlineplus"].append(sha)
        u = f"https://science.nasa.gov/wp-json/wp/v2/search?search={q}&per_page=2"
        if not _answered(u, t):
            bad["nasa_search"].append(sha)
            continue
        try:
            hits = json.loads(_cfile(u).read_bytes())
        except ValueError:
            hits = None
        if not isinstance(hits, list):                  # not a list of hits: not a search result
            bad["nasa_search"].append(sha)
            continue
        if any(not _cfile(h["url"]).exists() for h in hits[:2]):
            bad["nasa_page"].append(sha)
    print(json.dumps({"texts": len(rows), **{k: len(v) for k, v in bad.items()}}))
    if out:
        out.write_text(json.dumps(bad), encoding="utf-8")


def recheck(ids_file: Path):
    ids = sorted({s for v in json.loads(ids_file.read_text(encoding="utf-8")).values() for s in v})
    first = {r["fact_sha256"]: r for r in reversed(C.queue())}
    done, old = shard_rows(), recheck_rows()
    f = PART / "recheck.json"
    kept = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"first_results": [], "second_results": []}
    save = _judges("oakrecheck")
    ox, ena = V.OpenStaxIndex(), C.enabled()
    for n, sha in enumerate(ids, 1):
        if sha in old or sha not in done:
            continue
        kept["first_results"].append(done[sha])
        kept["second_results"].append(check(first[sha], ox, ena))
        write_json(f, kept)
        if n % 20 == 0:
            save()
    save()
    print(json.dumps({"listed": len(ids), "checked_again": len(kept["second_results"])}))


# ------------------------------------------------------------------ joining and counting
def merge():
    old = file_rows()
    have = {place(r) for r in old}
    by_sha = {}
    for r in old:
        by_sha.setdefault(r["fact_sha256"], r)
    new = {**shard_rows(), **recheck_rows()}
    add, contra, errors, left = [], [], Counter(), 0
    for r in C.queue():
        if place(r) in have:
            continue
        src = by_sha.get(r["fact_sha256"])
        if src is None and r["fact_sha256"] in new:
            o = new[r["fact_sha256"]]
            src = {k: o[k] for k in FROZEN_FIELDS}
            by_sha[r["fact_sha256"]] = src
            for c in o["_extra"]["contradiction_list"]:
                contra.append({"pack": o["pack"], "skill": o["skill"], "i": o["i"], "fact_sha256": o["fact_sha256"], **c})
            errors.update(o["_extra"]["errors"].keys())
        if src is None:
            left += 1
            continue
        if place(src) == place(r):
            add.append(src)
        else:
            add.append({**{k: r[k] for k in ("pack", "skill", "i", "fact_sha256")},
                        **{k: src[k] for k in FROZEN_FIELDS[4:]}, "same_text_as": place(src)})
        have.add(place(r))
    if add:
        with C.OUT.open("a", encoding="utf-8") as fh:
            for o in add:
                fh.write(json.dumps(o, ensure_ascii=False) + "\n")
    PART.mkdir(parents=True, exist_ok=True)
    if contra or not (PART / "contradictions.json").exists():
        prev = json.loads((PART / "contradictions.json").read_text(encoding="utf-8")) if (PART / "contradictions.json").exists() else []
        write_json(PART / "contradictions.json", prev + contra)
    print(json.dumps({"rows_before": len(old), "rows_added": len(add), "places_without_result": left,
                      "contradiction_entries_added": len(contra), "source_errors": dict(errors)}))
    if add:
        write_json(PART / "manifest.json", run_manifest(
            "study4b_crosscheck",
            inputs={p.stem: p for p in sorted((ROOT / "packs").glob("oak-*-ks*.json"))},
            outputs={"crosscheck": C.OUT, "contradictions": PART / "contradictions.json"},
            params={"rows_before": len(old), "rows_added": len(add), "places_without_result": left,
                    "match_mode": V.MATCH_MODE, "publishers_enabled": sorted(C.enabled()), "source_errors": dict(errors)},
            notes="Study 4b (plan section 6d-2), remaining key points, checked by processes side by side with the frozen "
                  "checker (decision D72). Not a hypothesis test."))


def _cp(k: int, n: int) -> list[float]:
    from vidya.study.stats import clopper_pearson      # the project's own exact interval, as in every other result
    lo, hi = clopper_pearson(k, n)
    return [round(lo, 6), round(hi, 6)]


def _share(rows: list[dict]) -> dict:
    n = len(rows)
    k1 = sum(r["n_other_families"] >= 1 for r in rows)
    k3 = sum(r["n_other_families"] >= 3 for r in rows)
    return {"key_points": n, "with_1_or_more_other_families": k1, "share_1_or_more": round(k1 / n, 6) if n else None,
            "ci95_1_or_more": _cp(k1, n) if n else None, "with_3_or_more_other_families": k3,
            "share_3_or_more": round(k3 / n, 6) if n else None, "ci95_3_or_more": _cp(k3, n) if n else None,
            "with_a_contradiction": sum(r["contradictions"] > 0 for r in rows)}


def summary():
    rows = {place(r): r for r in file_rows()}
    q = C.queue()
    got = [rows[place(r)] for r in q if place(r) in rows]
    packs = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "packs").glob("oak-*-ks*.json"))}
    by_ks, by_subject, by_period = {}, {}, {}
    for r in got:
        course, ks = r["pack"].rsplit("-ks", 1)
        by_ks.setdefault("Key Stage " + ks, []).append(r)
        by_subject.setdefault(course[len("oak-"):], []).append(r)
        by_period.setdefault("checked in November 2026 (before registration)" if r["checked_utc"] < "2026-12-01" else
                             "checked from 25 December 2026 (after registration)", []).append(r)
    texts = {}
    for r in got:
        texts.setdefault(r["fact_sha256"], r)
    lessons = confirmed = flagged = 0
    for pid, p in packs.items():
        for s in p["skills"]:
            rs = [rows.get(f"{pid}/{s['id']}/{i}") for i in range(len(s["facts"]))]
            if not rs or any(r is None for r in rs):
                continue
            lessons += 1
            confirmed += all(r["n_other_families"] >= 1 for r in rs)
            flagged += any(r["contradictions"] > 0 for r in rs)
    fams = Counter(f for r in texts.values() for f in r["other_families"])
    out = {"what": "Study 4b (plan section 6d-2): key points of the England lessons that publisher families outside Oak's own "
                   "family also state. Descriptive; no hypothesis is tested.",
           "key_points_in_the_lessons": len(q), "key_points_with_a_result": len(got),
           "different_key_point_texts_with_a_result": len(texts),
           "all_key_points": _share(got), "different_texts": _share(list(texts.values())),
           "by_key_stage": {k: _share(v) for k, v in sorted(by_ks.items())},
           "by_subject": {k: _share(v) for k, v in sorted(by_subject.items())},
           "by_period": {k: _share(v) for k, v in sorted(by_period.items())},
           "other_families_count_0_1_2_3plus": [sum(min(r["n_other_families"], 3) == j for r in got) for j in range(4)],
           "supporting_families_by_number_of_texts": dict(fams.most_common()),
           "lessons_with_every_key_point_checked": lessons, "lessons_official_confirmed": confirmed,
           "lessons_with_a_contradiction": flagged,
           "contradictions_listed_in": "runs/oak/study4b/contradictions.json",
           "first_check_utc": min(r["checked_utc"] for r in got), "last_check_utc": max(r["checked_utc"] for r in got)}
    PART.mkdir(parents=True, exist_ok=True)
    write_json(PART / "summary.json", out)
    print(json.dumps({k: out[k] for k in ("key_points_in_the_lessons", "key_points_with_a_result", "lessons_official_confirmed")}))


def selftest(n: int):
    done = OrderedDict()
    for r in C.queue():
        done.setdefault(r["fact_sha256"], r)
    have = {r["fact_sha256"] for r in file_rows()}
    pick = [r for r in done.values() if r["fact_sha256"] in have][:n]
    ox, ena = V.OpenStaxIndex(), C.enabled()
    t = time.time()
    ok = all(tuple(k for k in check(r, ox, ena) if k != "_extra") == FROZEN_FIELDS for r in pick)
    print(json.dumps({"texts": len(pick), "fields_as_the_frozen_tool": ok, "seconds": round(time.time() - t, 1)}))


def main(argv):
    what = argv[0] if argv else "count"
    if what == "count":
        q, rows, todo, sh = C.queue(), file_rows(), texts_to_do(), shard_rows()
        print(json.dumps({"key_points_in_the_lessons": len(q), "different_texts": len({r["fact_sha256"] for r in q}),
                          "rows_in_the_result_file": len(rows), "texts_without_a_row": len(todo),
                          "of_these_stored_by_a_shard": sum(r["fact_sha256"] in sh for r in todo)}))
    elif what == "shard":
        shard(int(argv[1]), int(argv[2]))
    elif what == "dropped":
        dropped(Path(argv[1]) if len(argv) > 1 else None)
    elif what == "recheck":
        recheck(Path(argv[1]))
    elif what == "merge":
        merge()
    elif what == "summary":
        summary()
    elif what == "selftest":
        selftest(int(argv[1]) if len(argv) > 1 else 3)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
