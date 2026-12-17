# Harness: Indonesian UI review chunk. Usage: swh_ui_do.py N  (decisions/swh_ui_c<N>.py with D {index: text}); applies then shows chunk N+1
import json, sys, subprocess, runpy
_n = len(json.load(open("/home/user/work/vidya-open/app/data/ui/swh.json"))["strings"])
if _n != 1445: sys.exit(f"STOP: chunk indexes refer to the 15:20 build (1,445 strings, order in swh_ui_order_1520.json); the file now has {_n}. Apply changes by English key with ui_apply.py instead.")
N = int(sys.argv[1]); D = runpy.run_path(f"/home/user/work/review/decisions/swh_ui_c{N}.py")["D"]
df = f"/home/user/work/review/decisions/swh_ui_c{N}.json"
json.dump({str(i): {"tr": t, "why": "AI review: model text had wrong term, grammar or meaning"} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "/home/user/work/review/uirev.py", "swh", "apply", str(N), df, "100"], capture_output=True, text=True); print((r.stdout + r.stderr)[-600:])
r = subprocess.run([sys.executable, "/home/user/work/review/swh_uishow.py", str(N + 1), "100"], capture_output=True, text=True); print(r.stdout)
