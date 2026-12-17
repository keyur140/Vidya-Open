# Harness: Indonesian UI review chunk. Usage: ind_ui_do.py N  (decisions/ind_ui_c<N>.py with D {index: text}); applies then shows chunk N+1
import json, sys, subprocess, runpy
N = int(sys.argv[1]); D = runpy.run_path(f"/home/user/work/review/decisions/ind_ui_c{N}.py")["D"]
df = f"/home/user/work/review/decisions/ind_ui_c{N}.json"
json.dump({str(i): {"tr": t, "why": "AI review: model text had wrong term, grammar or meaning"} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "/home/user/work/review/uirev.py", "ind", "apply", str(N), df, "100"], capture_output=True, text=True); print((r.stdout + r.stderr)[-600:])
r = subprocess.run([sys.executable, "/home/user/work/review/ind_uishow.py", str(N + 1), "100"], capture_output=True, text=True); print(r.stdout)
