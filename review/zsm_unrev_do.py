# Harness helper: apply decisions/zsm_unB<N>.py (D {index: text}) to unreviewed chunk N; unlisted items are confirmed.
import json, sys, subprocess, runpy
N = int(sys.argv[1]); lf = "/home/user/work/review/zsm_unrev_p1.json"
D = runpy.run_path(f"/home/user/work/review/decisions/zsm_unB{N}.py")["D"]
why = "AI review: rewritten (Standard Malay unreviewed list)"
df = f"/home/user/work/review/decisions/zsm_unB{N}.json"
json.dump({str(i): {"tr": t, "why": why, "revised": "unreviewed review"} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "/home/user/work/review/zsm_unrev.py", "zsm", lf, str(N), "100", df], capture_output=True, text=True); out = r.stdout + r.stderr; print(out[-1500:])
if " 0 fail checks, 0 not in store" not in out: print("CHECK FAIL"); sys.exit(1)
r = subprocess.run([sys.executable, "/home/user/work/review/zsm_unrev.py", "zsm", lf, str(N), "100", df, "--apply"], capture_output=True, text=True); print((r.stdout + r.stderr)[-300:])
