# Standard Malay interface review: apply decisions/zsm_ui_c<N>.py (D {index: text}) to vidya/mt_review/zsm-ui.json, then show chunk N+1.
# Strings not in D are confirmed as they are; a string the build kept in English (tag E) must be in D unless it is listed in KEEP.
import json, sys, runpy, hashlib, datetime, subprocess
N = int(sys.argv[1]); S = 100
K = json.load(open("/home/user/work/review/zsm_ui_keys.json"))
u = json.load(open("/home/user/vidya-open/app/data/ui/zsm.json")); st = u["strings"]
D = runpy.run_path(f"/home/user/work/review/decisions/zsm_ui_c{N}.py")["D"]
KEEP = runpy.run_path(f"/home/user/work/review/decisions/zsm_ui_c{N}.py").get("KEEP", [])
part = K[N*S:(N+1)*S]
miss = [i for i, (k, w) in enumerate(part) if k not in st and i not in D and i not in KEEP]
if miss: print("MISSING (kept in English, must be written or listed in KEEP):", miss); sys.exit(1)
f = "/home/user/vidya-open/vidya/mt_review/zsm-ui.json"
try: store = json.load(open(f, encoding="utf-8"))
except FileNotFoundError:
    store = {"language": "zsm", "kind": "interface strings", "reviewer": "AI (Claude), not a native speaker",
             "rule": "each interface string compared with the English; wrong meaning, wrong word, broken placeholder or grammar -> rewritten; a rewrite must pass the deterministic checks and the meaning check, or a blind audit (D61)",
             "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "items": {}}
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest(); today = datetime.date.today().isoformat(); nr = nc = 0
for i, (k, w) in enumerate(part):
    if i in D:
        store["items"][k] = {"status": "rewritten", "tr": D[i], "was": st.get(k), "reason": "AI review: model text had wrong term, grammar or meaning, or the build kept English (Standard Malay)", "chunk": N, "date": today, "sha256_en": H(k), "sha256_tr": H(D[i])}; nr += 1
    elif k in st and (k not in store["items"] or store["items"][k]["status"] != "rewritten"):
        store["items"][k] = {"status": "confirmed", "tr": st[k], "chunk": N, "date": today, "sha256_en": H(k), "sha256_tr": H(st[k])}; nc += 1
json.dump(store, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"chunk {N}: {len(part)} reviewed, {nr} rewritten, {nc} confirmed, store {len(store['items'])}")
if (N + 1) * S < len(K): print(subprocess.run([sys.executable, "/home/user/work/review/zsm_uishow_sv.py", str(N + 1)], capture_output=True, text=True).stdout)
