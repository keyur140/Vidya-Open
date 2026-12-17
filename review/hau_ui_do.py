# Harness: Hausa UI review by chunk over a FROZEN order (review/hau_ui_order.json), applied by English key, so a rebuild cannot shift indexes.
# Usage: hau_ui_do.py freeze | hau_ui_do.py show N | hau_ui_do.py N   (decisions/hau_ui_c<N>.py with D {index: text}; others in the chunk are confirmed); then shows chunk N+1
import json, sys, runpy, hashlib, os
V = "/home/user/work/vidya-open/"; OF = "/home/user/work/review/hau_ui_order.json"; S = 100
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
def show(n):
    order = json.load(open(OF)); part = order[n*S:(n+1)*S]
    es = json.load(open(V + "app/data/ui/spa.json"))["strings"]
    CTX = runpy.run_path("/home/user/work/review/spa_ui_ctx.py")["CTX"]
    print(f"# chunk {n} of {(len(order)+S-1)//S} ({len(part)})")
    for i, (k, v, t) in enumerate(part): print(f'{i}|{t}| {CTX.get(k,"")}{k} | {v}  [ES: {es.get(k,"-")}]')
if sys.argv[1] == "freeze":
    if os.path.exists(OF): sys.exit("order file exists")
    u = json.load(open(V + "app/data/ui/hau.json")); so = u["source_of"]; T = {"model": "m", "glossary": "g", "ai-draft": "a", "english": "E"}
    order = [[k, v, "E" if (v == k and so.get(k) != "glossary") else T.get(so.get(k, "?"), "?")] for k, v in sorted(u["strings"].items())]
    json.dump(order, open(OF, "w"), ensure_ascii=False, indent=0); print("frozen", len(order)); sys.exit()
if sys.argv[1] == "show": show(int(sys.argv[2])); sys.exit()
N = int(sys.argv[1]); D = runpy.run_path(f"/home/user/work/review/decisions/hau_ui_c{N}.py")["D"]
order = json.load(open(OF)); part = order[N*S:(N+1)*S]
assert all(0 <= i < len(part) for i in D), "index out of chunk"
f = V + "vidya/mt_review/hau-ui.json"
st = json.load(open(f)) if os.path.exists(f) else {"language": "hau", "kind": "interface strings", "reviewer": "AI (Claude), not a native speaker",
    "rule": "each interface string compared with the English; wrong meaning, wrong word, broken placeholder or grammar -> rewritten; a rewrite must pass the deterministic checks and the meaning check of ui_translate",
    "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "items": {}}
day = os.environ.get("ADATE", "2026-12-15"); nr = 0
for i, (k, v, t) in enumerate(part):
    if i in D:
        st["items"][k] = {"status": "rewritten", "tr": D[i], "was": v, "reason": "AI review: model text had wrong term, grammar or meaning" if t != "E" else "AI review: written translation (string was kept in English)", "chunk": N, "date": day, "sha256_en": H(k), "sha256_tr": H(D[i])}; nr += 1
    elif k not in st["items"] or st["items"][k]["status"] != "rewritten":
        st["items"][k] = {"status": "confirmed", "tr": v, "chunk": N, "date": day, "sha256_en": H(k), "sha256_tr": H(v)}
json.dump(st, open(f, "w"), ensure_ascii=False, indent=1)
json.dump({part[i][0]: t for i, t in D.items()}, open(f"/home/user/work/review/decisions/hau_ui_c{N}.json", "w"), ensure_ascii=False, indent=1)
print(f"chunk {N}: {len(part)} reviewed, {nr} rewritten, store {len(st['items'])}")
show(N + 1)
