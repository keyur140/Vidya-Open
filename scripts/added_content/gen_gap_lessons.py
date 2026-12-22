# Vidya Open: write English starter lessons for curriculum topics that no lesson teaches yet (decision D69)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Input: gap_requests.json (made by scripts/curricula/gap_list.py --requests): one request per (field, level) chunk of
at most CHUNK planned lessons, each lesson tied to a group of curriculum topics. Same model, schema, rules and checks
as gen_lessons.py (runs a and b of 18 Dec 2026), plus: one lesson per listed topic, in order, at the given level; its
two key terms must not be terms the field already teaches (list in the request) and must differ across the chunk.

Spending: one limit for the WHOLE job (--max-usd, default 50, the user's limit of 18 Dec 2026), summed over pilot,
batch and retries. submit sends requests in priority order (school levels first, then vocational, then university)
only as far as the pilot's cost per lesson says the limit allows, keeping RESERVE for retries; the rest are listed in
left_for_cloud.json and written in the cloud session by hand under the same checks.

Commands: show | pilot | submit | status | fetch | retry | check   (the key is read from the environment or --env-file
and is never printed).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_lessons as G                                        # noqa: E402

RESERVE = 0.15
REQ = HERE / "gap_requests.json"
OUTDIR = HERE / "runs" / "gaps"

INTRO = G.SYSTEM.split("Rules for every lesson")[0]
SYSTEM = (INTRO.split("You are given one field")[0]
          + "You are given one field, one level, the lessons the field already has, and a numbered list of curriculum topics that no lesson "
            "teaches yet. Each topic comes from one or more national curricula or open course lists; their labels are given only to say what "
            "the topic is. Write exactly one lesson for each topic, in the order given, all at the given level. Each lesson teaches the core "
            "idea of its topic in its own original words; do not copy any curriculum wording. Give each lesson the topic number as \"topic\".\n\n"
          + "Rules for every lesson" + G.SYSTEM.split("Rules for every lesson")[1])
SYSTEM = SYSTEM.replace('Return JSON only, in the given schema: {"field": "<code>", "lessons": [ ... ]}.',
                        'Return JSON only, in the given schema: {"field": "<code>", "lessons": [ ... ]}, one lesson per topic, each with its "topic" number.\n'
                        "- The two key terms of a lesson must not be any of the terms listed as already taught in this field, and no two lessons in your "
                        "answer may share a key term or a title.")
LESSON = json.loads(json.dumps(G.LESSON))
LESSON["properties"]["topic"] = {"type": "integer"}
LESSON["required"] = LESSON["required"] + ["topic"]
SCHEMA = G._obj({"field": G._S, "lessons": {"type": "array", "items": LESSON}})


def user_prompt(r: dict, errors=None, previous=None) -> str:
    s = (f"Field {r['field']}: {r['name']} (narrow field: {r['narrow']}; broad field: {r['broad']}).\n"
         f"Level {r['level']}: {G.LEVELS[r['level']]}\n"
         f"Lessons this field already has: {'; '.join(r['existing']) or 'none'}.\n"
         f"Terms already taught in this field (do not use them as key terms): {', '.join(r['taught']) or 'none'}.\n"
         f"Write one lesson for each of these {len(r['topics'])} topics, in this order:\n")
    for t in r["topics"]:
        s += (f"{t['n']}. {t['hint']}" + (f" (curricula: {' | '.join(t['labels'])})" if t.get("labels") else "")
              + (f" [what it covers: {t['detail']}]" if t.get("detail") else "") + "\n")
    if r.get("note"):
        s += f"Note for this field: {r['note']}\n"
    if errors:
        s += "\nYour earlier answer failed these checks. Write the whole answer again and fix every one:\n" + "\n".join(f"- {x}" for x in errors) + "\n"
        if previous:
            s += "\nYour earlier answer:\n" + previous + "\n"
    return s


def params(r: dict, errors=None, previous=None) -> dict:
    system = [{"type": "text", "text": SYSTEM + json.dumps({"field": "0000", "lessons": [{**e, "topic": i + 1} for i, e in enumerate(G.EXAMPLES)]}, ensure_ascii=False),
               "cache_control": {"type": "ephemeral"}}]
    return dict(model=G.MODEL, max_tokens=G.MAX_TOKENS, system=system, messages=[{"role": "user", "content": user_prompt(r, errors, previous)}],
                output_config={"effort": "medium", "format": {"type": "json_schema", "schema": SCHEMA}})


def check(r: dict, data: dict, taken_ids: set) -> list[str]:
    e = []
    if data.get("field") != r["field"]:
        e.append(f"field is {data.get('field')!r}, expected {r['field']!r}")
    ls = data.get("lessons") or []
    want = [t["n"] for t in r["topics"]]
    if [l.get("topic") for l in ls] != want:
        e.append(f"topics are {[l.get('topic') for l in ls]}, expected {want}")
    from term_check import norm as tnorm                 # same spelling rule as the term gate (plural s, punctuation)
    taught = {tnorm(t) for t in r["taught"]}
    keys, titles, ids = set(), set(), set()
    for l in ls:
        if l.get("level") != r["level"]:
            e.append(f"topic {l.get('topic')}: level is {l.get('level')}, expected {r['level']}")
        e += [f"topic {l.get('topic')} ({l.get('id')}): {m}" for m in G.check_lesson(l)]
        for f in l.get("facts") or []:
            for k in G.GAP.findall(f):
                key = tnorm(k[0])
                if key in taught:
                    e.append(f"topic {l.get('topic')}: key term {key!r} is already taught in this field; choose another fact")
                if key in keys:
                    e.append(f"topic {l.get('topic')}: key term {key!r} is used by another lesson in this answer")
                keys.add(key)
        t = (l.get("title") or "").lower()
        if t in titles:
            e.append(f"topic {l.get('topic')}: title {l.get('title')!r} is used twice")
        titles.add(t)
        if l.get("id") in taken_ids or l.get("id") in ids:
            e.append(f"topic {l.get('topic')}: id {l.get('id')!r} is already used; choose another")
        ids.add(l.get("id"))
    return e


def judge(row: dict, r: dict, taken_ids: set) -> list[str]:
    if row.get("stop_reason") != "end_turn":
        return [f"stop_reason {row.get('stop_reason')}"]
    try:
        data = json.loads(row["text"])
    except Exception as ex:                                   # noqa: BLE001
        return [f"not JSON: {ex}"]
    return check(r, data, taken_ids)


def load_rows() -> dict:
    f = OUTDIR / "results.jsonl"
    return {json.loads(x)["rid"]: json.loads(x) for x in f.read_text(encoding="utf-8").splitlines() if x.strip()} if f.exists() else {}


def save_rows(rows: dict, by: dict, taken: set) -> dict:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "results.jsonl").write_text("".join(json.dumps(rows[k], ensure_ascii=False) + "\n" for k in sorted(rows)), encoding="utf-8")
    bad = {k: v for k, v in ((k, judge(r, by[k], taken)) for k, r in rows.items()) if v}
    spent = sum(G.cost(r["usage"], r.get("via") == "batch") for r in rows.values()) + sum(x for r in rows.values() for x in r.get("earlier_usd", []))
    st = state()
    spent += 0 if (st.get("pilot") or {}).get("note") else (st.get("pilot") or {}).get("usd_direct", 0)   # rounds 2+: own spend only
    s = {"model": G.MODEL, "requests": len(rows), "lessons_asked": sum(len(by[k]["topics"]) for k in rows), "requests_passing": len(rows) - len(bad),
         "requests_failing": bad, "estimated_usd_total_incl_pilot": round(spent, 2)}
    (OUTDIR / "summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
    return s


def state() -> dict:
    f = OUTDIR / "batch_state.json"
    return json.loads(f.read_text()) if f.exists() else {}


def put_state(s: dict) -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    (OUTDIR / "batch_state.json").write_text(json.dumps(s, indent=1))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["show", "pilot", "submit", "status", "fetch", "retry", "check"])
    ap.add_argument("--env-file")
    ap.add_argument("--max-usd", type=float, default=50.0, help="limit for the whole job: pilot + batch + retries")
    ap.add_argument("--round", type=int, default=1, help="2 or more: a further batch with what is left of the same limit")
    a = ap.parse_args()
    req = json.loads(REQ.read_text(encoding="utf-8"))
    reqs = req["requests"]
    by = {r["rid"]: r for r in reqs}
    taken = set(req["taken_ids"])
    if a.round > 1:
        global OUTDIR
        first = OUTDIR
        OUTDIR = first / f"r{a.round}"
        OUTDIR.mkdir(parents=True, exist_ok=True)
        spent, asked = 0.0, 0                                  # money of all earlier rounds counts against the same limit
        for k in range(1, a.round):
            sj = json.loads(((first if k == 1 else first / f"r{k}") / "summary.json").read_text(encoding="utf-8"))
            spent += sj["estimated_usd_total_incl_pilot"]      # each round's summary holds its own spend (round 1 with its pilot)
            asked += sj["lessons_asked"]
        st = state()
        if "pilot" not in st:                                  # no new pilot: price per lesson measured in earlier rounds, plus 25 %
            p1 = json.loads((first / "batch_state.json").read_text())["pilot"]  # for the longer lists of written lessons
            per = (spent - p1["usd_direct"]) / max(asked, 1) * 1.25
            st["pilot"] = {**p1, "usd_direct": round(spent, 2), "batch_usd_per_lesson": round(per, 5),
                           "note": f"spend of rounds 1..{a.round - 1} counted here; no new pilot; price per lesson from those rounds x 1.25"}
            put_state(st)
        # lessons written so far (earlier rounds and the cloud session) join each field's lists, so the new lessons
        # neither repeat their titles nor reuse their key terms and ids
        done = []
        for k in range(1, a.round):
            f = (first if k == 1 else first / f"r{k}") / "results.jsonl"
            for x in f.read_text(encoding="utf-8").splitlines():
                if x.strip():
                    row = json.loads(x)
                    try:
                        d = json.loads(row["text"])
                    except Exception:                          # noqa: BLE001
                        continue
                    done += [(d.get("field") or row["rid"].split("-")[1], l) for l in d.get("lessons") or []]
        cl = first / "cloud_lessons.jsonl"
        if cl.exists():
            done += [(x["field"], x["lesson"]) for x in (json.loads(y) for y in cl.read_text(encoding="utf-8").splitlines() if y.strip())]
        extra_t, extra_k = {}, {}
        for fld, l in done:
            extra_t.setdefault(fld, []).append(f"level {l.get('level')}: {l.get('title')}")
            extra_k.setdefault(fld, set()).update(m[0].strip().lower() for m in G.GAP.findall(" ".join(l.get("facts") or [])))
            taken.add(l.get("id"))
        for r in reqs:                                         # a request file built after 19 Dec already lists written lessons:
            have = set(r["existing"])                          # a title is listed once
            r["existing"] = r["existing"] + [t for t in extra_t.get(r["field"], []) if t not in have]
            r["taught"] = sorted(set(r["taught"]) | extra_k.get(r["field"], set()))
    st = state()
    if a.cmd == "show":
        r = reqs[0]
        print(SYSTEM[:900], "...\n\n", user_prompt(r))
        print(len(reqs), "requests;", sum(len(r["topics"]) for r in reqs), "lessons")
        return
    if a.cmd == "check":
        print(json.dumps(save_rows(load_rows(), by, taken), ensure_ascii=False, indent=1)[:4000])
        return
    c = G.client(a)
    if a.cmd == "pilot":
        r = reqs[0]
        with c.messages.stream(**params(r)) as stream:
            msg = stream.get_final_message()
        row = {"rid": r["rid"], "stop_reason": msg.stop_reason, "usage": G.usage_dict(msg.usage), "text": G.text_of(msg), "via": "direct"}
        errs = judge(row, r, taken)
        per = G.cost(row["usage"], True) / len(r["topics"])
        st["pilot"] = {"rid": r["rid"], "errors": errs, "usage": row["usage"], "usd_direct": round(G.cost(row["usage"], False), 3),
                       "batch_usd_per_lesson": round(per, 5), "lessons_all": sum(len(x["topics"]) for x in reqs)}
        put_state(st)
        OUTDIR.mkdir(parents=True, exist_ok=True)
        (OUTDIR / "pilot_output.json").write_text(row["text"], encoding="utf-8")
        print(json.dumps(st["pilot"], indent=1))
        print("PILOT", "PASSED" if not errs else "FAILED the checks")
    elif a.cmd == "submit":
        p = st.get("pilot")
        if not p:
            sys.exit("Run the pilot first.")
        if st.get("batch_id"):
            sys.exit(f"A batch was already sent: {st['batch_id']}. Use status or fetch.")
        budget = (a.max_usd - p["usd_direct"]) * (1 - RESERVE)
        chosen, est = [], 0.0
        for r in reqs:                                         # requests are already in priority order
            add = p["batch_usd_per_lesson"] * len(r["topics"])
            if est + add > budget:
                break
            chosen.append(r)
            est += add
        left = reqs[len(chosen):]
        (OUTDIR / "left_for_cloud.json").write_text(json.dumps([r["rid"] for r in left]), encoding="utf-8")
        from anthropic.types.message_create_params import MessageCreateParamsNonStreaming
        from anthropic.types.messages.batch_create_params import Request
        batch = c.messages.batches.create(requests=[Request(custom_id=r["rid"], params=MessageCreateParamsNonStreaming(**params(r))) for r in chosen])
        st.update(batch_id=batch.id, sent=[r["rid"] for r in chosen], estimated_batch_usd=round(est, 2))
        put_state(st)
        print("Batch sent:", batch.id, "requests:", len(chosen), "lessons:", sum(len(r["topics"]) for r in chosen),
              "estimated batch cost: $", round(est, 2), "| left for the cloud session:", len(left), "requests,", sum(len(r["topics"]) for r in left), "lessons")
    elif a.cmd == "status":
        b = c.messages.batches.retrieve(st["batch_id"])
        print(b.id, b.processing_status, b.request_counts)
    elif a.cmd == "fetch":
        b = c.messages.batches.retrieve(st["batch_id"])
        if b.processing_status != "ended":
            sys.exit(f"Not ended yet: {b.processing_status} {b.request_counts}")
        rows = load_rows()
        for x in c.messages.batches.results(st["batch_id"]):
            if x.custom_id in rows and rows[x.custom_id].get("via") == "direct":
                continue
            if x.result.type == "succeeded":
                m = x.result.message
                rows[x.custom_id] = {"rid": x.custom_id, "stop_reason": m.stop_reason, "usage": G.usage_dict(m.usage), "text": G.text_of(m), "via": "batch"}
            else:
                rows[x.custom_id] = {"rid": x.custom_id, "stop_reason": x.result.type, "usage": {}, "text": "", "via": "batch"}
        s = save_rows(rows, by, taken)
        print(json.dumps({k: v for k, v in s.items() if k != "requests_failing"}, indent=1), "\nfailing:", sorted(s["requests_failing"]))
    elif a.cmd == "retry":
        rows = load_rows()
        for rid in st.get("sent", []):
            row = rows.get(rid)
            errs = judge(row, by[rid], taken) if row else ["no result"]
            if not errs:
                continue
            s = save_rows(rows, by, taken)
            earlier = (st.get("pilot") or {}).get("usd_direct", 0) if (st.get("pilot") or {}).get("note") else 0   # rounds 2+
            if s["estimated_usd_total_incl_pilot"] + earlier > a.max_usd * 0.98:
                sys.exit(f"Stopped: about ${s['estimated_usd_total_incl_pilot']} spent; the limit is ${a.max_usd}. The rest goes to the cloud session.")
            if row and row["stop_reason"] == "refusal":
                print(rid, "declined by the model; left for the cloud session")
                continue
            prev = row["text"] if row and row.get("text") and len(row["text"]) < 60000 else None
            with c.messages.stream(**params(by[rid], errs if prev else None, prev)) as stream:
                msg = stream.get_final_message()
            new = {"rid": rid, "stop_reason": msg.stop_reason, "usage": G.usage_dict(msg.usage), "text": G.text_of(msg), "via": "direct",
                   "earlier_usd": ((row or {}).get("earlier_usd", []) + ([G.cost(row["usage"], row.get("via") == "batch")] if row else []))}
            rows[rid] = new
            s = save_rows(rows, by, taken)
            print(rid, "retried:", "passes" if rid not in s["requests_failing"] else s["requests_failing"][rid][:2], flush=True)
        s = save_rows(rows, by, taken)
        print("Still failing:", sorted(s["requests_failing"]), "total about $", s["estimated_usd_total_incl_pilot"])


if __name__ == "__main__":
    main()
