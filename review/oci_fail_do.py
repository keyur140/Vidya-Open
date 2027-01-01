# Harness helper: apply decisions/oci_fN.py (D {index: text}, optional K {"word@course": text}) to chunk N of the failed-text list.
import json, sys, subprocess, runpy
N = int(sys.argv[1]); part = json.load(open("/home/user/work/review/oci_failed_p.json", encoding="utf-8"))[N*100:(N+1)*100]
m = runpy.run_path(f"/home/user/work/review/decisions/oci_f{N}.py"); D = m["D"]; K = m.get("K", {})
miss = [i for i in range(len(part)) if i not in D]
if miss: print("MISSING", miss); sys.exit(1)
rev = {part[i][0]: {"tr": t, "why": "AI review: written (machine text failed the checks)", "revised": "failed-text review"} for i, t in D.items()}
for k, t in K.items(): rev[k] = {"tr": t, "why": "AI review: course-specific word", "revised": "failed-text review"}
df = f"/home/user/work/review/decisions/oci_f{N}.json"; json.dump(rev, open(df, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "/home/user/work/review/swe_revise.py", "oci", df, "--add"], capture_output=True, text=True); out = r.stdout + r.stderr; print(out[-1500:])
if " 0 fail checks" not in out: print("CHECK FAIL"); sys.exit(1)
r = subprocess.run([sys.executable, "/home/user/work/review/swe_revise.py", "oci", df, "--add", "--apply"], capture_output=True, text=True); print((r.stdout + r.stderr)[-300:])
