# Occitan interface review view. Usage: oci_uishow.py N [size]  -> chunk N of ALL interface strings (sorted by English):
# 'i|tag| [context] English | Occitan'  tag: m = model, n = name kept, E = kept in English (must be written), r = already reviewed
import json, sys, runpy
sys.path.insert(0, "/home/user/vidya-open")
from pathlib import Path
KF = Path("/home/user/work/review/oci_ui_keys.json")
if not KF.exists():
    from vidya.ui_strings import collect
    from vidya.ui_translate import JUNK
    from vidya.translate import needs_translation
    S = collect()
    KF.write_text(json.dumps(sorted((k, sorted(set(w))[:2]) for k, w in S.items() if not JUNK.search(k) and needs_translation(k)), ensure_ascii=False), encoding="utf-8")
K = json.loads(KF.read_text(encoding="utf-8"))
N = int(sys.argv[1]); size = int(sys.argv[2]) if len(sys.argv) > 2 else 100
u = json.load(open("/home/user/vidya-open/app/data/ui/oci.json"))
so = u["source_of"]; st = u["strings"]
SW = json.load(open("/home/user/vidya-open/vidya/mt_review/cat-ui.json", encoding="utf-8"))["items"]
LS = json.load(open("/home/user/vidya-open/vidya/mt_review/oci.json", encoding="utf-8"))["items"]
CTX = runpy.run_path("/home/user/work/review/spa_ui_ctx.py")["CTX"]
T = {"model": "m", "name": "n", "reviewed-rewrite": "r", "reviewed-confirmed": "r", "reviewed-rewrite-audited": "r"}
print(f"# UI chunk {N} of {(len(K) + size - 1) // size}")
for i, (k, w) in enumerate(K[N*size:(N+1)*size]):
    t = T.get(so.get(k), "E") if k in st else "E"
    print(f"{i}|{t}| {CTX.get(k, '')}{k} | {st.get(k, '-')[:90]} | CA: {SW.get(k, {}).get('tr', '?')[:150]}" + (f" | LS: {LS[k]['tr']}" if k in LS else ""))
