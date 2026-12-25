#!/usr/bin/env python3
# Vidya Open: second brake of the request-rate governor for the cross-check of the England lessons (Study 4b, D72 addendum 3)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The first brake (study4b_governor.py) puts all shard processes on one core. After the workspace was restarted on
25 December the shards reached 84 key points in 60 seconds although they were on one core, 1 under the MedlinePlus
limit of 85 searches a minute. This second brake counts in the same way. From 70 key points in the last 60 seconds on
it starts one more idle-work process on that one core (at most 4), so that the shards get a smaller share of it; at 60
or fewer it ends one. After each change it waits 30 seconds. Nothing is stopped and no web request is cut. It looks at
no result: only at the time stamps of the stored lines."""
import os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from study4b_governor import count, pids   # the same count as the first brake

LOG = "/home/user/work/gapnotes/governor4b_stage2.log"
HIGH, LOW, MOST, WAIT = 70, 60, 4, 30
BALLAST = "import os\nos.sched_setaffinity(0, {0})\nwhile True:\n    pass\n"


def log(text):
    with open(LOG, "a") as fh:
        fh.write(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()) + " " + text + "\n")


if __name__ == "__main__":
    ballast, last = [], 0.0
    log(f"second brake started: one more idle-work process on core 0 from {HIGH} key points in 60 s (at most {MOST}), one fewer at {LOW}")
    try:
        while True:
            n, now = count(time.time()), time.time()
            if now - last >= WAIT:
                if n >= HIGH and len(ballast) < MOST:
                    ballast.append(subprocess.Popen([sys.executable, "-c", BALLAST])); last = now
                    log(f"{n} key points in the last 60 s: {len(ballast)} idle-work process(es) on core 0")
                elif n <= LOW and ballast:
                    p = ballast.pop(); p.terminate(); p.wait(); last = now
                    log(f"{n} key points in the last 60 s: {len(ballast)} idle-work process(es) on core 0")
            if not pids():
                time.sleep(20)
                if not pids():
                    break
            time.sleep(2)
    finally:
        for p in ballast:
            p.terminate()
        log("second brake ended")
