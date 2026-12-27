#!/usr/bin/env python3
"""Vidya Open: run one job of Claude API requests as a Message Batch, under a hard spending cap (decision D81).

Author: KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.

Runs on GitHub Actions only (.github/workflows/claude-api.yml), where the key is the repository secret ANTHROPIC_API_KEY.
The SDK reads the key from the environment. This script never reads, prints, logs or stores it.

A job is a folder that holds:
  job.json        {"name": "cat-review-0", "purpose": "one line", "model": "claude-opus-5-5", "effort": "medium",
                   "max_tokens": 8000, "system_file": "system.txt"}        (system_file is optional)
  requests.jsonl  one {"custom_id": "...", "prompt": "..."} per line; custom_id: 1 to 64 of A-Z a-z 0-9 _ -, each once

The store is a folder on the branch api-runs, which holds only ledger.json and results/. Every run is in the ledger:
the worst case is reserved and pushed BEFORE the batch is sent, and replaced by the cost measured from the usage
the API reports once the batch has ended. A run starts only if
    spent so far + worst case of this run <= cap      (CAP_USD, fixed in the workflow, not a dispatch input)
    worst case of this run <= max_usd                 (a dispatch input)
Spent so far counts the measured cost of finished runs and the reservation of every run that has not finished.

Usage:
  run_batch.py check JOB_DIR                       validate a job and print its worst case (no API, no store)
  run_batch.py run JOB_DIR --store DIR --cap USD --max-usd USD [--poll-minutes M]
  run_batch.py collect --batch-id ID --store DIR [--poll-minutes M]
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

# US dollars per million tokens at standard rates (Claude API pricing, read 27 Dec 2026). The Batches API halves all of them.
PRICES = {
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_write": 5.00, "cache_read": 0.20},
}
BATCH_FACTOR = 0.5
EFFORTS = {"low", "medium", "high", "xhigh", "max"}
ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
MAX_REQUESTS = 10_000
PER_REQUEST_OVERHEAD_TOKENS = 50   # role and message framing, added to the byte bound of each prompt


class JobError(Exception):
    pass


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_job(job_dir):
    job_dir = Path(job_dir)
    try:
        job = json.loads((job_dir / "job.json").read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise JobError(f"job.json cannot be read: {e}")
    for key in ("name", "purpose", "model", "effort", "max_tokens"):
        if key not in job:
            raise JobError(f"job.json has no {key!r}")
    if not ID_RE.match(str(job["name"])):
        raise JobError("name must be 1 to 64 of A-Z a-z 0-9 _ -")
    if job["model"] not in PRICES:
        raise JobError(f"model {job['model']!r} has no price in this script")
    if job["effort"] not in EFFORTS:
        raise JobError(f"effort must be one of {sorted(EFFORTS)}")
    if not isinstance(job["max_tokens"], int) or not 1 <= job["max_tokens"] <= 64_000:
        raise JobError("max_tokens must be a whole number from 1 to 64000")
    system = ""
    if job.get("system_file"):
        p = (job_dir / job["system_file"]).resolve()
        if job_dir.resolve() not in p.parents:
            raise JobError("system_file must be inside the job folder")
        system = p.read_text(encoding="utf-8")
    requests, seen = [], set()
    with open(job_dir / "requests.jsonl", encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except ValueError:
                raise JobError(f"requests.jsonl line {n} is not JSON")
            cid, prompt = r.get("custom_id"), r.get("prompt")
            if not isinstance(cid, str) or not ID_RE.match(cid):
                raise JobError(f"requests.jsonl line {n}: bad custom_id")
            if cid in seen:
                raise JobError(f"requests.jsonl line {n}: custom_id {cid} is used twice")
            if not isinstance(prompt, str) or not prompt.strip():
                raise JobError(f"requests.jsonl line {n}: empty prompt")
            seen.add(cid)
            requests.append({"custom_id": cid, "prompt": prompt})
    if not requests:
        raise JobError("requests.jsonl has no requests")
    if len(requests) > MAX_REQUESTS:
        raise JobError(f"more than {MAX_REQUESTS} requests")
    return job, system, requests


def worst_case_usd(job, system_tokens, requests):
    """Most the job can cost: every input token billed as a cache write, every request writing max_tokens."""
    p = PRICES[job["model"]]
    in_rate = max(p["input"], p["cache_write"]) * BATCH_FACTOR / 1e6
    out_rate = p["output"] * BATCH_FACTOR / 1e6
    total = 0.0
    for r in requests:
        # A token is at least one byte of UTF-8, so the byte count bounds the tokens of a prompt from above.
        prompt_tokens = len(r["prompt"].encode("utf-8")) + PER_REQUEST_OVERHEAD_TOKENS
        total += (system_tokens + prompt_tokens) * in_rate + job["max_tokens"] * out_rate
    return round(total, 4)


def usage_usd(model, usage):
    p = PRICES[model]
    cost = (usage.get("input_tokens", 0) * p["input"] + usage.get("output_tokens", 0) * p["output"]
            + usage.get("cache_creation_input_tokens", 0) * p["cache_write"]
            + usage.get("cache_read_input_tokens", 0) * p["cache_read"])
    return cost * BATCH_FACTOR / 1e6


def spent_usd(ledger):
    total = 0.0
    for e in ledger["entries"]:
        total += e["actual_usd"] if e.get("actual_usd") is not None else e["reserved_usd"]
    return round(total, 4)


def may_start(ledger, cap, max_usd, worst):
    """The cap rule of D81: returns (allowed, reason)."""
    spent = spent_usd(ledger)
    if worst > max_usd:
        return False, f"worst case ${worst:.2f} is above this run's limit ${max_usd:.2f}"
    if spent + worst > cap:
        return False, f"spent ${spent:.2f} + worst case ${worst:.2f} would pass the cap ${cap:.2f}"
    return True, f"spent ${spent:.2f} + worst case ${worst:.2f} is within the cap ${cap:.2f}"


# ---------------------------------------------------------------- store (branch api-runs)

def load_ledger(store):
    path = Path(store) / "ledger.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"about": "Spending of the Claude API runs on GitHub Actions (decision D81). US dollars, batch rates.",
            "entries": []}


def save_ledger(store, ledger, message):
    path = Path(store) / "ledger.json"
    path.write_text(json.dumps(ledger, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    git(store, "add", "-A")
    git(store, "commit", "-q", "-m", message)
    for attempt in range(4):
        if subprocess.run(["git", "-C", str(store), "push", "-q", "origin", "HEAD:api-runs"]).returncode == 0:
            return
        time.sleep(5 * 2 ** attempt)
    raise RuntimeError("the ledger could not be pushed")


def git(store, *args):
    subprocess.run(["git", "-C", str(store), *args], check=True)


# ---------------------------------------------------------------- API

def client():
    import anthropic  # imported here so that `check` runs without the SDK
    return anthropic.Anthropic()


def count_system_tokens(c, job, system):
    if not system:
        return 0
    try:
        n = c.messages.count_tokens(model=job["model"], system=system,
                                    messages=[{"role": "user", "content": "x"}]).input_tokens
        return int(n)
    except Exception as e:  # the byte count is a safe upper bound
        print(f"token count failed ({type(e).__name__}); the byte count of the system text is used", flush=True)
        return len(system.encode("utf-8"))


def batch_requests(job, system, requests):
    out = []
    for r in requests:
        params = {"model": job["model"], "max_tokens": job["max_tokens"],
                  "output_config": {"effort": job["effort"]},
                  "messages": [{"role": "user", "content": r["prompt"]}]}
        if system:
            params["system"] = [{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}]
        out.append({"custom_id": r["custom_id"], "params": params})
    return out


def wait(c, batch_id, minutes):
    deadline = time.time() + minutes * 60
    while True:
        b = c.messages.batches.retrieve(batch_id)
        if b.processing_status == "ended":
            return b
        if time.time() > deadline:
            return None
        print(f"{now()} processing {b.request_counts.processing}, done {b.request_counts.succeeded}", flush=True)
        time.sleep(60)


def collect_results(c, batch_id, model):
    rows, cost = [], 0.0
    counts = {"succeeded": 0, "errored": 0, "canceled": 0, "expired": 0, "refusal": 0, "max_tokens": 0}
    for res in c.messages.batches.results(batch_id):
        kind = res.result.type
        row = {"custom_id": res.custom_id, "result": kind}
        if kind == "succeeded":
            msg = res.result.message
            u = msg.usage
            usage = {"input_tokens": u.input_tokens or 0, "output_tokens": u.output_tokens or 0,
                     "cache_creation_input_tokens": getattr(u, "cache_creation_input_tokens", 0) or 0,
                     "cache_read_input_tokens": getattr(u, "cache_read_input_tokens", 0) or 0}
            cost += usage_usd(model, usage)
            row.update({"stop_reason": msg.stop_reason, "model": msg.model, "usage": usage,
                        "text": "".join(b.text for b in msg.content if b.type == "text")})
            if msg.stop_reason in ("refusal", "max_tokens"):
                counts[msg.stop_reason] += 1
        elif kind == "errored":
            err = res.result.error
            row["error"] = getattr(getattr(err, "error", None), "type", None) or "error"
        counts[kind] = counts.get(kind, 0) + 1
        rows.append(row)
    return rows, round(cost, 4), counts


def finish(store, ledger, entry, rows, cost, counts):
    folder = Path(store) / "results" / entry["job"] / str(entry["run_id"])
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "results.jsonl", "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    entry.update({"status": "ended", "ended": now(), "actual_usd": cost, "counts": counts})
    (folder / "summary.json").write_text(json.dumps(entry, indent=1) + "\n", encoding="utf-8")
    save_ledger(store, ledger, f"Claude API run {entry['run_id']} ({entry['job']}): ended, ${cost:.2f}")
    print(f"ended: {counts}; cost ${cost:.4f}; spent in all ${spent_usd(ledger):.2f}", flush=True)


# ---------------------------------------------------------------- commands

def cmd_check(a):
    job, system, requests = load_job(a.job)
    worst = worst_case_usd(job, len(system.encode("utf-8")), requests)
    print(json.dumps({"job": job["name"], "requests": len(requests), "worst_case_usd": worst}))


def cmd_run(a):
    job, system, requests = load_job(a.job)
    c = client()
    worst = worst_case_usd(job, count_system_tokens(c, job, system), requests)
    ledger = load_ledger(a.store)
    ok, why = may_start(ledger, a.cap, a.max_usd, worst)
    print(f"{job['name']}: {len(requests)} requests; {why}", flush=True)
    if not ok:
        sys.exit(2)
    entry = {"run_id": os.environ.get("GITHUB_RUN_ID", "local"), "job": job["name"], "purpose": job["purpose"],
             "job_ref": os.environ.get("JOB_REF", ""), "job_path": os.environ.get("JOB_PATH", ""),
             "job_commit": os.environ.get("JOB_COMMIT", ""), "model": job["model"], "effort": job["effort"],
             "requests": len(requests), "cap_usd": a.cap, "reserved_usd": worst, "actual_usd": None,
             "status": "reserved", "started": now(), "batch_id": None}
    ledger["entries"].append(entry)
    save_ledger(a.store, ledger, f"Claude API run {entry['run_id']} ({job['name']}): ${worst:.2f} reserved")
    try:
        batch = c.messages.batches.create(requests=batch_requests(job, system, requests))
    except Exception as e:
        # nothing was sent, so nothing is billed: the reservation is released
        entry.update({"status": "not sent", "actual_usd": 0.0, "error": type(e).__name__})
        save_ledger(a.store, ledger, f"Claude API run {entry['run_id']} ({job['name']}): not sent")
        raise
    entry.update({"batch_id": batch.id, "status": "sent"})
    save_ledger(a.store, ledger, f"Claude API run {entry['run_id']} ({job['name']}): sent as {batch.id}")
    print(f"sent as {batch.id}", flush=True)
    done = wait(c, batch.id, a.poll_minutes)
    if done is None:
        print(f"not ended after {a.poll_minutes} minutes; run the workflow again with mode collect and batch id {batch.id}")
        return
    finish(a.store, ledger, entry, *collect_results(c, batch.id, job["model"]))


def cmd_collect(a):
    ledger = load_ledger(a.store)
    entry = next((e for e in ledger["entries"] if e.get("batch_id") == a.batch_id), None)
    if entry is None:
        sys.exit(f"batch {a.batch_id} is not in the ledger")
    if entry["status"] == "ended":
        print("this batch has already been collected")
        return
    c = client()
    done = wait(c, a.batch_id, a.poll_minutes)
    if done is None:
        print("not ended yet; collect again later")
        return
    finish(a.store, ledger, entry, *collect_results(c, a.batch_id, entry["model"]))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("check")
    p.add_argument("job")
    p = sub.add_parser("run")
    p.add_argument("job")
    p.add_argument("--store", required=True)
    p.add_argument("--cap", type=float, required=True)
    p.add_argument("--max-usd", type=float, required=True)
    p.add_argument("--poll-minutes", type=int, default=320)
    p = sub.add_parser("collect")
    p.add_argument("--batch-id", required=True)
    p.add_argument("--store", required=True)
    p.add_argument("--poll-minutes", type=int, default=320)
    a = ap.parse_args(argv)
    try:
        {"check": cmd_check, "run": cmd_run, "collect": cmd_collect}[a.cmd](a)
    except JobError as e:
        sys.exit(f"job refused: {e}")


if __name__ == "__main__":
    main()
