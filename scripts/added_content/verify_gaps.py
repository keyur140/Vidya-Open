# Vidya Open: 3-source verification of the gap lessons (decision D69, plan rule 6d-5)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Runs the FROZEN verifier (vidya/verify3.py, unchanged) over every fact of the gap lessons.

Same settings and same run loop as verify_added.py (VIDYA_MATCH=meaning, VIDYA_G4=1, publishers =
verify3.DEFAULT_ENABLED). The lessons are read from runs/gaps/all_gap_lessons.jsonl, the list that gap_collect.py
writes after all corrections and moves; its SHA-256 goes into the manifest. Planted false facts: same generators as
verify_added.py, seed MASTER_SEED + 796, a seeded sample of 600, both fixed before any result of this run was seen.
This run is NOT part of the registered confirmatory analysis.

Usage: VIDYA_MATCH=meaning VIDYA_G4=1 python3 scripts/added_content/verify_gaps.py real|planted|count   (resumable)
       ... verify_gaps.py shard K N    one of N processes side by side: the facts whose position in the list leaves the
                                       remainder K when divided by N and that are not yet in a partial file (D69 addendum 20)
       ... verify_gaps.py merge        joins the partial files of the shards into partial_real.jsonl; then run `real`,
                                       which finds every fact done and writes fact_verification.json and the manifest
       ... verify_gaps.py recheck IDS.json [planted]
                                       D69 addendum 21: the facts listed by gap_factcheck_dropped.py (a live search that got
                                       no answer) are checked once more in this one process; both results are kept in
                                       recheck_real.json (or recheck_planted.json). Then run merge and real (or planted) again.
       ... verify_gaps.py changed REFS.json
                                       D69 addendum 19: "a lesson changed later is checked again in full". Every fact of the
                                       lessons that REFS.json names, as the list holds them now, is checked once more in this
                                       one process; both results are kept in changed_lessons.json and the new one counts. The
                                       manifest of the main run is kept as manifest_real_main_run.json. Then run merge and real.
The full result file (fact_verification.json, about 2.9 kB a fact) is larger than the 100 MB that GitHub accepts for one
file. `real` therefore also writes fact_verification.json.gz, and that copy is the one the repository holds; the manifest
names both, and unpacking the copy gives the full file byte for byte.
The verifier decides each fact by itself, so the order and the number of processes do not change a result. Each shard
loads the shared judgment caches and saves its own copy (<cache>.shardKofN.json), so no process overwrites another's file.
Run the shards with PYTHON_CPU_COUNT=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1: N processes with one thread each instead of N
processes with as many threads as cores each (see addendum 20 for what this can and cannot change).
"""
from __future__ import annotations

import json
import os
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from vidya import MASTER_SEED  # noqa: E402
from vidya import verify3 as V  # noqa: E402
from vidya import verify3_run as R  # noqa: E402
from vidya.provenance import write_json, run_manifest  # noqa: E402
import verify_added as A  # noqa: E402

LESSONS = HERE / "runs" / "gaps" / "all_gap_lessons.jsonl"
OUT = ROOT / "runs" / "verify3_gaps"
SEED = MASTER_SEED + 796
PLANTED_SAMPLE = 600      # fixed before any result


def real_rows():
    rows = []
    for line in LESSONS.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        d = json.loads(line)
        l = d["lesson"]
        for k, fact in enumerate(l["facts"]):
            rows.append({"pack": f"gap-{d['field']}", "skill": f"{d['field']}:{d['level']}:{l['id']}", "ref": d["ref"],
                         "fact_id": f"{d['ref']}#f{k + 1}", "raw": fact, "planted_false": False})
    return rows


def planted_rows(rows):
    """verify_added.planted_rows with this run's seed."""
    rng = random.Random(SEED)
    out, keys = [], {}
    for r in rows:
        k = V.parse_fact(r["raw"])[1]
        if k:
            keys.setdefault(r["pack"], []).append(k)
    for r in rows:
        f2 = V.plant_false(r["raw"], rng)
        if f2 and f2 != r["raw"]:
            out.append({**r, "fact_id": r["fact_id"] + "-FALSE", "raw": f2, "planted_false": True, "planted_kind": "curated swap or number change"})
        f3 = V.plant_cross(r["raw"], keys.get(r["pack"], []), rng)
        if f3 and f3 != r["raw"]:
            out.append({**r, "fact_id": r["fact_id"] + "-FALSEX", "raw": f3, "planted_false": True, "planted_kind": "key answer of another fact"})
    out += R.traps(rows, rng)
    return out


def _partials():
    return sorted(OUT.glob("partial_real*.jsonl"))


def _done():
    done = {}
    for f in _partials():
        for l in f.read_text(encoding="utf-8").splitlines():
            if l.strip():
                try:
                    o = json.loads(l)
                except ValueError:      # a line cut off by a stop of the machine: the fact is checked again
                    continue
                done[o["fact_id"]] = o
    return done


def shard(rows, k: int, n: int):
    """verify_added._run for one shard: same call of the frozen verifier, own partial file, own copy of the caches."""
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    done = _done()
    todo = [r for i, r in enumerate(rows) if i % n == k and not (r["fact_id"] in done and done[r["fact_id"]]["raw"] == r["raw"])]
    print(f"shard {k} of {n}: {len(todo)} facts to do", flush=True)
    from vidya.nli import judge, judge2, judge3
    js = [judge(), judge2(), judge3()]
    for j in js:
        j.cache_path = j.cache_path.with_name(j.cache_path.stem + f".shard{k}of{n}.json")
        if j.cache_path.exists():           # this shard's own additions from before a stop
            try:
                j.cache.update(json.loads(j.cache_path.read_text()))
            except ValueError:
                pass

    def save(j):                            # nli.Judge.save, written to a temporary file first so a stop cannot cut it
        if j.new:
            tmp = j.cache_path.with_name(j.cache_path.name + ".tmp")
            tmp.write_text(json.dumps(j.cache))
            tmp.replace(j.cache_path)
            j.new = 0
    ox = V.OpenStaxIndex()
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / f"partial_real.shard{k}of{n}.jsonl").open("a", encoding="utf-8") as pf:
        for i, r in enumerate(todo, 1):
            o = {**r, **V.verify_fact(r["raw"], ox, set(enabled))}
            pf.write(json.dumps(o) + "\n"); pf.flush()
            if i % 20 == 0:
                print(f"  verified {i}/{len(todo)}", flush=True)
                for j in js:
                    save(j)
    for j in js:
        save(j)
    print("shard done", flush=True)


def write_gz(path: Path) -> Path:
    """A gzip copy beside the file, with no file name and no time inside it. The repository holds this copy of the full
    result file, which is over the 100 MB that GitHub accepts for one file."""
    import gzip
    data = path.read_bytes()
    gz = path.with_name(path.name + ".gz")
    with gz.open("wb") as fh, gzip.GzipFile(filename="", mode="wb", fileobj=fh, compresslevel=9, mtime=0) as g:
        g.write(data)
    if gzip.decompress(gz.read_bytes()) != data:
        sys.exit(f"{gz.name} does not unpack to {path.name}")
    return gz


def merge(rows):
    done = _done()
    ok = [done[r["fact_id"]] for r in rows if r["fact_id"] in done and done[r["fact_id"]]["raw"] == r["raw"]]
    tmp = OUT / "partial_real.jsonl.tmp"
    tmp.write_text("".join(json.dumps(o) + "\n" for o in ok), encoding="utf-8")
    tmp.replace(OUT / "partial_real.jsonl")
    print(json.dumps({"facts": len(rows), "done": len(ok), "left": len(rows) - len(ok)}))


def recheck(rows, ids_file: Path, what: str):
    """Addendum 21: one more check, in one process, of every fact whose live search left no cached answer. The second result
    is stored after the first (read last by merge, or as the last line of the planted file), so it replaces the first for
    these facts only; recheck_<set>.json keeps both."""
    bad = json.loads(ids_file.read_text(encoding="utf-8"))
    ids = sorted({i for v in bad.values() for i in v})
    by = {r["fact_id"]: r for r in rows}
    first = {}
    for f in sorted(OUT.glob(f"partial_{what}*.jsonl")):
        for l in f.read_text(encoding="utf-8").splitlines():
            try:
                o = json.loads(l)
            except ValueError:
                continue
            first[o["fact_id"]] = o
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    log = []
    if ids:
        ox = V.OpenStaxIndex()
        # real: a file of its own that merge reads last; planted: the one partial file of that run (its last line counts)
        target = OUT / ("partial_real.zrecheck.jsonl" if what == "real" else "partial_planted.jsonl")
        with target.open("a", encoding="utf-8") as pf:
            for i in ids:
                second = {**by[i], **V.verify_fact(by[i]["raw"], ox, set(enabled))}
                pf.write(json.dumps(second) + "\n"); pf.flush()
                log.append({"fact_id": i, "no_cached_answer_for": sorted(k for k, v in bad.items() if i in v),
                            "first": first.get(i), "second": second})
    write_json(OUT / f"recheck_{what}.json", {
        "rule": "D69 addendum 21: a fact whose live search left no cached answer is checked once more; the second result counts",
        "facts_tested": len(first), "facts_checked_again": len(ids),
        "status_changed": sum(1 for x in log if x["first"] and x["first"]["status"] != x["second"]["status"]), "rows": log})
    print(json.dumps({"set": what, "facts_tested": len(first), "checked_again": len(ids)}))


CHANGED_RULE = ("D69 addendum 19: a lesson changed after the list of the run was fixed is checked again in full; every "
                "fact of it, as the lesson holds it now, is checked once more and the new result counts")


def changed(rows, refs_file: Path):
    """Addendum 19: every fact of the lessons named in refs_file is checked once more, in this one process, with the same
    call of the frozen verifier. The new result is stored after the earlier one (partial_real.zzchanged.jsonl, which merge
    reads last); changed_lessons.json keeps both results of every fact, for each time this command ran."""
    import time
    from vidya.provenance import sha256_file
    d = json.loads(refs_file.read_text(encoding="utf-8"))
    items = (d.get("fixes") or d.get("refs") or []) if isinstance(d, dict) else d
    refs = sorted({x["ref"] if isinstance(x, dict) else x for x in items})
    man, keep, rec = OUT / "manifest_real.json", OUT / "manifest_real_main_run.json", OUT / "changed_lessons.json"
    src = keep if keep.exists() else man
    if not src.exists():
        sys.exit("no manifest_real.json: run `real` first")
    main_sha = json.loads(src.read_text(encoding="utf-8"))["inputs"]["lessons"]["sha256"]
    now_sha = sha256_file(LESSONS)
    if now_sha == main_sha:
        sys.exit("the lesson list is the one the main run read: no lesson has changed")
    todo = [r for r in rows if r["ref"] in set(refs)]
    missing = sorted(set(refs) - {r["ref"] for r in todo})
    if missing or not todo:
        sys.exit(f"not in the lesson list: {missing}")
    if not keep.exists():
        keep.write_bytes(man.read_bytes())          # the record of the main run, before any lesson changed
    first = _done()
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    ox = V.OpenStaxIndex()
    log = []
    with (OUT / "partial_real.zzchanged.jsonl").open("a", encoding="utf-8") as pf:
        for r in todo:
            second = {**r, **V.verify_fact(r["raw"], ox, set(enabled))}
            pf.write(json.dumps(second) + "\n"); pf.flush()
            a = first.get(r["fact_id"])
            log.append({"fact_id": r["fact_id"], "fact_text_same_as_checked_before": bool(a and a["raw"] == r["raw"]),
                        "first": a, "second": second})
    run = {"utc_time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "named_by": refs_file.name,
           "lesson_list_sha256_of_the_main_run": main_sha, "lesson_list_sha256_now": now_sha,
           "lessons": refs, "facts_checked_again": len(log),
           "fact_texts_changed": sum(1 for x in log if not x["fact_text_same_as_checked_before"]),
           "status_changed": sum(1 for x in log if x["first"] and x["first"]["status"] != x["second"]["status"]),
           "publisher_families_changed": sum(1 for x in log if x["first"] and sorted(x["first"].get("publishers_supporting") or [])
                                             != sorted(x["second"].get("publishers_supporting") or [])),
           "rows": log}
    old = json.loads(rec.read_text(encoding="utf-8")) if rec.exists() else {"rule": CHANGED_RULE, "runs": []}
    old["runs"].append(run)
    write_json(rec, old)
    print(json.dumps({k: v for k, v in run.items() if k != "rows"}))


def main(argv):
    what = argv[0] if argv else "real"
    real = real_rows()
    if what == "changed":
        if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
            sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
        return changed(real, Path(argv[1]))
    if what == "recheck":
        if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
            sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
        if "planted" in argv[2:]:
            return recheck(random.Random(SEED).sample(planted_rows(real), PLANTED_SAMPLE), Path(argv[1]), "planted")
        return recheck(real, Path(argv[1]), "real")
    if what == "merge":
        return merge(real)
    if what == "shard":
        if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
            sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
        return shard(real, int(argv[1]), int(argv[2]))
    if what == "count":
        print(json.dumps({"lessons": len({r["ref"] for r in real}), "facts": len(real)}))
        return None
    if os.environ.get("VIDYA_MATCH") != "meaning" or os.environ.get("VIDYA_G4") != "1":
        sys.exit("set VIDYA_MATCH=meaning and VIDYA_G4=1 (registered settings)")
    enabled = [p for p in V.DEFAULT_ENABLED if p not in set(os.environ.get("VIDYA_DROP", "").split(","))]
    planted = planted_rows(real)
    sample = random.Random(SEED).sample(planted, PLANTED_SAMPLE)
    rows = real if what == "real" else sample
    OUT.mkdir(parents=True, exist_ok=True)
    print(f"{what}: {len(rows)} rows (true facts {len(real)}, planted made {len(planted)}, planted sample {len(sample)})  publishers: {len(enabled)}", flush=True)
    name = "fact_verification" if what == "real" else "planted_verification"
    res = A._run(rows, enabled, OUT / f"partial_{what}.jsonl")
    write_json(OUT / f"{name}.json", res)
    outputs = {"results": OUT / f"{name}.json"}
    params = {"publishers_enabled": enabled, "publishers_dropped": sorted(set(V.DEFAULT_ENABLED) - set(enabled)),
              "match": "meaning", "g4": True, "planted_seed": SEED, "planted_made": len(planted), "planted_sample": PLANTED_SAMPLE}
    notes = ("Gap-lesson check (D69, plan rule 6d-5); reported apart from the confirmatory run. Local publisher copies as "
             "rebuilt on 18 Dec 2026 (runs/sources3/rebuild_20261218.md; FOLDOC not built, DEV-2); NASA and MedlinePlus "
             "are asked over the web during the run, as the verifier always does (D69 addendum 21).")
    if what == "real":
        notes += " The facts were checked by four processes side by side (shard, addendum 20) and joined with merge."
        outputs["results_gzip"] = write_gz(OUT / f"{name}.json")
        notes += (" The repository holds the gzip copy of the results, because the full file is over the 100 MB that GitHub "
                  "accepts for one file; unpacked it is the full file byte for byte.")
        keep, rec = OUT / "manifest_real_main_run.json", OUT / "changed_lessons.json"
        if keep.exists() and rec.exists():
            runs = json.loads(rec.read_text(encoding="utf-8"))["runs"]
            params["main_run"] = {"manifest": "runs/verify3_gaps/manifest_real_main_run.json",
                                  "lessons_sha256": json.loads(keep.read_text(encoding="utf-8"))["inputs"]["lessons"]["sha256"]}
            params["lessons_changed_after_the_main_run"] = {
                "record": "runs/verify3_gaps/changed_lessons.json", "lessons": sum(len(x["lessons"]) for x in runs),
                "facts_checked_again": sum(x["facts_checked_again"] for x in runs)}
            notes += (" Lessons changed after the main run were checked again in full (changed_lessons.json, addendum 19); "
                      "the lesson list named under inputs is the list after those changes.")
    write_json(OUT / f"manifest_{what}.json", run_manifest(
        "verify3_gaps_" + what, {"verifier": ROOT / "vidya/verify3.py", "lessons": LESSONS}, outputs, params, notes=notes))
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
