#!/usr/bin/env python3
# Vidya Open: request-rate governor for the cross-check of the England lessons (Study 4b, decision D72)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Keeps the cross-check of the England lessons under the MedlinePlus limit of 85 requests a minute. Same rule as
version 2 of scripts/added_content/gap_factcheck_governor.py (D69 addendum 22): every 2 s it counts the key points that all
shards stamped in the last 60 seconds (a sliding window). From 66 on it puts all shard processes on one core; when the
count is back at 58 or lower it gives them all cores again. Nothing is stopped, so no web request is cut. A key point
sends at most one search to MedlinePlus, so the number of key points in 60 seconds is an upper bound of the searches."""
import calendar, glob, os, subprocess, time
OUT = "/home/user/work/vidya-open-020/runs/oak/study4b"
LOG = "/home/user/work/gapnotes/governor4b.log"
HIGH, LOW = 66, 58
ALL = set(range(os.cpu_count() or 4))

def pids():
    r = subprocess.run(["pgrep", "-f", "study4b_crosscheck.py shard"], capture_output=True, text=True)
    return [int(x) for x in r.stdout.split()]

def count(now):
    """Key points stamped in the 60 seconds before now, from the ends of the shards' files."""
    n = 0
    for f in glob.glob(OUT + "/partial.shard*.jsonl"):
        with open(f, "rb") as fh:
            fh.seek(0, 2); size = fh.tell(); fh.seek(max(0, size - 600000))
            for line in fh.read().decode("utf-8", "replace").splitlines():
                i = line.find('"checked_utc": "')
                if i < 0:
                    continue
                try:
                    t = calendar.timegm(time.strptime(line[i + 16:i + 36], "%Y-%m-%dT%H:%M:%SZ"))
                except ValueError:
                    continue
                if now - 60 < t <= now + 2:
                    n += 1
    return n

def setaff(cores):
    for p in pids():
        try:
            os.sched_setaffinity(p, cores)
        except OSError:
            pass

def log(text):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + text + "\n")

if __name__ == "__main__":
    setaff(ALL); slow = False
    log(f"governor started: one core from {HIGH} key points in 60 s, all cores again at {LOW}")
    while True:
        n = count(time.time())
        if not slow and n >= HIGH:
            setaff({0}); slow = True; log(f"{n} key points in the last 60 s: one core")
        elif slow and n <= LOW:
            setaff(ALL); slow = False; log(f"{n} key points in the last 60 s: all cores again")
        elif slow:
            setaff({0})          # a shard started after the switch is put on the one core too
        if not pids():
            time.sleep(20)
            if not pids():
                break
        time.sleep(2)
    setaff(ALL)
