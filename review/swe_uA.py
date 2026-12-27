# Harness helper: Swedish review of list A (sentences that pass every check but were never reviewed: not in the store).
# Usage: swe_uA.py N   (decisions/swe_uA<N>.py with D {index: text}); items not in D are confirmed as they are (they passed all checks). N=-1 shows chunk 0.
import json, sys, subprocess, runpy, importlib.util
N = int(sys.argv[1]); SHOW = len(sys.argv) > 2; lf = "/home/user/work/review/swe_unreadyA_p4.json"
todo = json.load(open(lf, encoding="utf-8")); S = 100
def show(n):
    sys.argv = ["swe_where.py", lf, str(n*S), str(min((n+1)*S, len(todo)))]
    print(f"# list A chunk {n} of {(len(todo)+S-1)//S}")
    runpy.run_path("/home/user/work/review/swe_where.py", run_name="__main__")
if N >= 0:
    D = runpy.run_path(f"/home/user/work/review/decisions/swe_uA{N}.py")["D"]
    why = "AI review: model text had wrong term, grammar or meaning (Swedish)"
    df = f"/home/user/work/review/decisions/swe_uA{N}.json"
    json.dump({str(i): {"tr": t, "why": why, "revised": "leftover review"} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, "/home/user/work/review/swe_unrev.py", "swe", lf, str(N), str(S), df], capture_output=True, text=True); out = r.stdout + r.stderr
    print(out[-2500:])
    if " 0 fail checks, 0 not in store" not in out: print("CHECK FAIL"); sys.exit(1)
    r = subprocess.run([sys.executable, "/home/user/work/review/swe_unrev.py", "swe", lf, str(N), str(S), df, "--apply"], capture_output=True, text=True); print((r.stdout + r.stderr)[-400:])
    N += 1
if N*S < len(todo): show(max(N, 0))
