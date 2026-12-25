#!/usr/bin/env python3
# Vidya Open: request-rate governor for the 3-source verification of the gap lessons (decision D69, addendum 21)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Keeps the gap fact check under the MedlinePlus limit of 85 requests a minute (D69 addendum 21).
Every 3 s it counts the facts stamped in the current clock minute by all shards. From 72 on it puts all shard processes on
one core until the minute ends, then gives them all cores again. Nothing is stopped, so no web request is cut."""
import glob, os, subprocess, time
OUT = "/home/user/work/vidya-open-020/runs/verify3_gaps"
LOG = "/home/user/work/gapnotes/governor.log"
CAP = 72
ALL = set(range(os.cpu_count() or 4))

def pids():
    r = subprocess.run(["pgrep", "-f", "verify_gaps.py shard"], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]

def count(minute):
    n = 0
    for f in glob.glob(OUT + "/partial_real.shard*.jsonl"):
        with open(f, "rb") as fh:
            fh.seek(0, 2); size = fh.tell(); fh.seek(max(0, size - 400000))
            for line in fh.read().decode("utf-8", "replace").splitlines():
                i = line.find('"checked_utc": "')
                if i >= 0 and line[i + 16:i + 32] == minute:
                    n += 1
    return n

def setaff(cores):
    for p in pids():
        try:
            os.sched_setaffinity(p, cores)
        except OSError:
            pass

slow = None
while True:
    minute = time.strftime("%Y-%m-%dT%H:%M", time.gmtime())
    if slow and slow != minute:
        setaff(ALL); slow = None
    if not slow:
        n = count(minute)
        if n >= CAP:
            setaff({0}); slow = minute
            open(LOG, "a").write(f"{minute} {n} facts in this minute: one core until the minute ends\n")
    if not pids():
        time.sleep(20)
        if not pids():
            break
    time.sleep(3)
setaff(ALL)
