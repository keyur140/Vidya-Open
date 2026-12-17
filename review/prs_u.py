# Harness helper: Persian leftover review. Usage: prs_u.py A|B N   (decisions/prs_u<L><N>.py with D {index: text}); N=-1 just shows chunk 0
import json, sys, subprocess, runpy
L, N = sys.argv[1], int(sys.argv[2]); lf = f"/home/user/work/review/prs_{'unreadyA' if L=='A' else 'failedB'}_p6.json"
todo = json.load(open(lf, encoding="utf-8")); S = 100
def show(n):
    part = todo[n*S:(n+1)*S]; print(f"# list {L} chunk {n} of {(len(todo)+S-1)//S} ({len(part)})")
    import re
    ST = json.load(open("/home/user/work/vidya-open/vidya/mt_review/prs.json", encoding="utf-8"))["items"]
    for i, (e, t) in enumerate(part):
        ref = ""
        if "_____" in e:
            rx = re.compile("^" + re.escape(e).replace("_____", "(.{1,40}?)").replace("\\ an\\ ", " an? ").replace("\\ a\\ ", " an? ") + "$", re.I)
            for k, v in ST.items():
                m = rx.match(k)
                if m: ref = f"   ## [{m.group(1)}] {v['tr']}"; break
        print(f"{i} | {e} | {t}{ref}")
if N >= 0:
    D = runpy.run_path(f"/home/user/work/review/decisions/prs_u{L}{N}.py")["D"]
    part = todo[N*S:(N+1)*S]
    if L == "B":
        miss = [i for i in range(len(part)) if i not in D]
        miss = [i for i in miss if part[i][0] not in ("for",)]
        if miss: print("MISSING (list B needs all):", miss); sys.exit(1)
    why = "AI review: model text had wrong term, grammar or meaning" if L == "A" else "AI review: written translation (model output failed checks)"
    df = f"/home/user/work/review/decisions/prs_u{L}{N}.json"
    json.dump({str(i): {"tr": t.replace("~", "\u200c"), "why": why} for i, t in D.items()}, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    r = subprocess.run([sys.executable, "/home/user/work/review/unrev.py", "prs", lf, str(N), str(S), df], capture_output=True, text=True); out = r.stdout + r.stderr
    print(out[-2500:])
    if "0 fail checks, 0 not in store" not in out: print("CHECK FAIL"); sys.exit(1)
    r = subprocess.run([sys.executable, "/home/user/work/review/unrev.py", "prs", lf, str(N), str(S), df, "--apply"], capture_output=True, text=True); print((r.stdout + r.stderr)[-400:])
    N += 1
show(max(N, 0))
