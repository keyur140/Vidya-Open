# Vidya Open: write the gap lessons that the US$50 API batch does not cover, in the cloud session (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Same requests, rules and checks as gen_gap_lessons.py; the writer is the cloud session (Claude, through workers that
each take one request at a time) instead of the API batch. An answer is stored only when it passes check() unchanged.

  python3 cloud_write.py claim [--from-end] [--level L5] [--worker NAME]   -> prints the next free request id and claims it
  python3 cloud_write.py prompt RID                             -> prints the full instructions + request for RID
  python3 cloud_write.py prompt RID --short                     -> the request only (for a writer that has read the instructions)
  python3 cloud_write.py submit RID FILE.json                   -> runs the checks; stores the answer if it passes
  python3 cloud_write.py status                                 -> counts
  python3 cloud_write.py submit RID FILE.json --replace         -> puts a corrected answer in place of the stored one
  python3 cloud_write.py submit RID FILE.json --model NAME      -> also stores the model name the writer states it runs on
Results: runs/gaps/cloud_lessons.jsonl (one line per passing lesson, with the source codes of its topic, so stored lessons
survive a rebuild of the request list: gap_requests.py leaves out topics that already have a stored lesson). A key term
must also differ from the key terms of stored lessons of the same field.
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_gap_lessons as W                                     # noqa: E402

OUT = W.OUTDIR / "cloud_lessons.jsonl"                         # one line per passing lesson, with its topic's source codes
CLAIMS = W.OUTDIR / "claims"
GAPS = HERE.parents[1] / "runs" / "curricula" / "gap_list.json"


def req_file() -> Path:
    # VIDYA_GAP_REQ names another request file of the same shape (gap_requests_split.json: sections that the gap list
    # had joined, D69 addendum 4). Its request ids start with S, so they never meet the ids of the main file.
    return Path(os.environ["VIDYA_GAP_REQ"]) if os.environ.get("VIDYA_GAP_REQ") else W.REQ


def load():
    req = json.loads(req_file().read_text(encoding="utf-8"))
    return req["requests"], {r["rid"]: r for r in req["requests"]}, set(req["taken_ids"])


def stored() -> list[dict]:
    return [json.loads(x) for x in OUT.read_text(encoding="utf-8").splitlines() if x.strip()] if OUT.exists() else []


def done_ids() -> set:
    sent = W.state().get("sent") or []                          # requests the API batch writes
    return {x.get("rid") for x in stored()} | set(sent)


def main() -> None:
    from term_check import norm as tnorm
    cmd = sys.argv[1]
    reqs, by, taken = load()
    CLAIMS.mkdir(parents=True, exist_ok=True)
    if cmd == "claim":
        done = done_ids()
        order = list(reversed(reqs)) if "--from-end" in sys.argv else reqs
        if "--level" in sys.argv:                               # for example --level L5: only that level, so that writers spread over fields
            lv = sys.argv[sys.argv.index("--level") + 1]
            order = [r for r in order if r["rid"].startswith(lv + "-")]
        for r in order:
            c = CLAIMS / r["rid"]
            if r["rid"] in done:
                continue
            if c.exists() and time.time() - c.stat().st_mtime < 3 * 3600:
                continue
            try:
                fd = os.open(c, os.O_CREAT | os.O_EXCL | os.O_WRONLY) if not c.exists() else None
            except FileExistsError:
                continue
            if fd is None:
                c.touch()
            else:
                os.write(fd, (sys.argv[sys.argv.index("--worker") + 1] if "--worker" in sys.argv else "worker").encode())
                os.close(fd)
            if r["rid"] in {x.get("rid") for x in stored()}:      # another writer stored it while this one was looking
                c.unlink(missing_ok=True)
                continue
            print(r["rid"])
            return
        print("NONE")
    elif cmd == "prompt":
        r = dict(by[sys.argv[2]])
        seen_t, seen_k = set(r["existing"]), {tnorm(t) for t in r["taught"]}
        more_t, more_k = [], []                                 # lessons stored since the request list was built: their titles and
        for x in stored():                                      # key terms join the lists, so a writer does not choose them again
            if x["field"] != r["field"]:
                continue
            t = f"level {x['lesson'].get('level')}: {x['lesson'].get('title')}"
            if t not in seen_t:
                seen_t.add(t)
                more_t.append(t)
            for fct in x["lesson"].get("facts") or []:
                for k in W.G.GAP.findall(fct):
                    if tnorm(k[0]) not in seen_k:
                        seen_k.add(tnorm(k[0]))
                        more_k.append(k[0].strip().lower())
        r["existing"] = r["existing"] + more_t
        r["taught"] = sorted(set(r["taught"]) | set(more_k))
        ex = json.dumps({"field": "0000", "lessons": [{**e, "topic": i + 1} for i, e in enumerate(W.G.EXAMPLES)]}, ensure_ascii=False)
        head = "" if "--short" in sys.argv else W.SYSTEM + ex + "\n\n"
        print(head + "=== REQUEST ===\n" + W.user_prompt(r)
              + "\nAnswer with the JSON object only. Allowed picture icons are exactly those in the list above.")
    elif cmd == "submit":                                       # submit RID FILE [--replace]
        rid, f = sys.argv[2], Path(sys.argv[3])
        r = by[rid]
        text = f.read_text(encoding="utf-8").strip()
        try:
            data = json.loads(text)
        except Exception as ex:                                  # noqa: BLE001
            print("FAIL\n- not JSON:", ex)
            return
        import fcntl                                            # several writers: one read-check-write at a time
        lockf = open(W.OUTDIR / "cloud_lessons.lock", "w")
        fcntl.flock(lockf, fcntl.LOCK_EX)
        old = stored()
        mine = [x for x in old if x.get("rid") == rid]
        if mine and "--replace" not in sys.argv:
            print("FAIL\n- this request is already stored; add --replace to put a corrected answer in its place")
            return
        rest = [x for x in old if x.get("rid") != rid]
        errs = W.check(r, data, taken | {x["lesson"]["id"] for x in rest})
        other = {}                                               # key terms of stored lessons of the same field
        import gap_collect                                       # and of the API-batch lessons (with their hand fixes)
        for x in gap_collect.collect():
            if x["writer"] != "cloud" and x["field"] == r["field"]:
                for fct in x["lesson"].get("facts") or []:
                    for k in W.G.GAP.findall(fct):
                        other[tnorm(k[0])] = x["lesson"]["id"]
        for x in rest:
            if x["field"] == r["field"]:
                for fct in x["lesson"].get("facts") or []:
                    for k in W.G.GAP.findall(fct):
                        other[tnorm(k[0])] = x["lesson"]["id"]
        for l in data.get("lessons") or []:
            for fct in l.get("facts") or []:
                for k in W.G.GAP.findall(fct):
                    if tnorm(k[0]) in other:
                        errs.append(f"topic {l.get('topic')}: key term {k[0]!r} is already taught by stored lesson {other[tnorm(k[0])]} of this field; choose another fact")
        if errs:
            print("FAIL\n" + "\n".join("- " + e for e in errs[:40]))
            return
        groups = {g["id"]: g for g in json.loads(GAPS.read_text(encoding="utf-8"))["groups"]}
        groups.update({g["id"]: g for g in json.loads(req_file().read_text(encoding="utf-8")).get("groups") or []})
        tp = {t["n"]: t for t in r["topics"]}
        now = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        recs = [{"rid": rid, "field": r["field"], "level": r["level"], "hint": tp[l["topic"]]["hint"],
                 "sources": [f"{s['curriculum']}:{s['code']}" for s in groups[tp[l["topic"]]["gid"]]["sources"]],
                 "lesson": l, "via": "cloud", "written_utc": now} for l in data["lessons"]]
        if "--model" in sys.argv:                               # the writer's own statement; records before 21 Dec 2026 have none
            for x in recs:
                x["writer_model"] = sys.argv[sys.argv.index("--model") + 1]
        tmp = OUT.with_suffix(".tmp")
        tmp.write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in rest + recs), encoding="utf-8")
        tmp.replace(OUT)
        (CLAIMS / rid).unlink(missing_ok=True)
        print("PASS", rid, len(recs), "lessons" + (" (replaced)" if mine else ""))
    elif cmd == "status":
        d = done_ids()
        n = sum(len(r["topics"]) for r in reqs if r["rid"] in d)
        print(json.dumps({"requests": len(reqs), "lessons_requested": sum(len(r["topics"]) for r in reqs), "requests_done_or_sent": len(d & set(by)),
                          "lessons_done_or_sent": n, "cloud_lessons_stored": len(stored())}, indent=1))


if __name__ == "__main__":
    main()
