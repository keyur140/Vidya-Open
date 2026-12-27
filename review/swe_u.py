# Harness helper: Swedish leftover review of the failed list. Usage: swe_u.py N  (decisions/swe_uB<N>.py with D {index: text}); N=-1 shows chunk 0
# Every item of the failed list must be in D (as in hau_u.py list B): a confirmed failed item stays failed, so a correct machine text is written out again as a rewrite (27 Dec fix: 47 such items rewritten via decisions/swe_uB_fix47.json).
import json, sys, subprocess, runpy
N = int(sys.argv[1]); lf = "/home/user/work/review/swe_failedB_p2.json"
todo = json.load(open(lf, encoding="utf-8")); S = 100
F = {x["en"]: x for x in json.load(open("/home/user/vidya-open/runs/translate/failed/swe.json", encoding="utf-8"))["items"]}
def show(n):
    part = todo[n*S:(n+1)*S]; print(f"# failed list chunk {n} of {(len(todo)+S-1)//S} ({len(part)})")
    for i, (e, t) in enumerate(part):
        w = F[e]["why"]; bad = [k for k in ("t1", "t2", "pure") if w.get(k) is False]
        print(f"{i} | {e} | {t} [{','.join(F[e]['used_in'][:2])}]{' FAILS ' + ','.join(bad) if bad else ''}")
if N >= 0:
    D = runpy.run_path(f"/home/user/work/review/decisions/swe_uB{N}.py")["D"]
    part = todo[N*S:(N+1)*S]
    miss = [i for i in range(len(part)) if i not in D]
    if miss: print("MISSING (machine text failed a deterministic check, must be rewritten):", miss); sys.exit(1)
    why = "AI review: written translation (model output failed checks) (Swedish)"
    df = f"/home/user/work/review/decisions/swe_uB{N}.json"
    json.dump({str(i): {"tr": t, "why": why, "revised": "leftover review"} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, "/home/user/work/review/swe_unrev.py", "swe", lf, str(N), str(S), df], capture_output=True, text=True); out = r.stdout + r.stderr
    print(out[-2500:])
    if "fail checks, 0 not in store" not in out or " 0 fail checks" not in out: print("CHECK FAIL"); sys.exit(1)
    r = subprocess.run([sys.executable, "/home/user/work/review/swe_unrev.py", "swe", lf, str(N), str(S), df, "--apply"], capture_output=True, text=True); print((r.stdout + r.stderr)[-400:])
    N += 1
if N*S < len(todo): show(max(N, 0))
