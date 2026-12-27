# Swedish interface review: consistency fixes after all 16 chunks. Reads decisions/zsm_ui_fix<N>.py (F {english: swedish}) and rewrites those store items.
import json, sys, runpy, hashlib, datetime
N = sys.argv[1]
F = runpy.run_path(f"/home/user/work/review/decisions/zsm_ui_fix{N}.py")["F"]
f = "/home/user/vidya-open/vidya/mt_review/zsm-ui.json"; store = json.load(open(f, encoding="utf-8"))
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest(); today = datetime.date.today().isoformat()
for k, t in F.items():
    old = store["items"].get(k)
    if old is None: print("NOT IN STORE:", k); sys.exit(1)
    store["items"][k] = {"status": "rewritten", "tr": t, "was": old.get("was", old["tr"]) if old["status"] == "rewritten" else old["tr"],
                         "reason": runpy.run_path(f"/home/user/work/review/decisions/zsm_ui_fix{N}.py").get("WHY", "AI review, consistency pass (Standard Malay)"), "chunk": f"fix{N}", "date": today, "sha256_en": H(k), "sha256_tr": H(t)}
json.dump(store, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"fix {N}: {len(F)} rewritten, store {len(store['items'])}")
