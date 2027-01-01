import json, sys
sys.path.insert(0, "/home/user/vidya-open"); sys.path.insert(0, "/home/user/vidya-open/scripts/languages")
import vidya.translate as T
from translate_starter import STARTER
R = json.load(open("vidya/mt_review/epo.json", encoding="utf-8"))["items"]
seen = {}
for n in STARTER:
    pk = json.loads((T.ROOT / "packs" / f"{n}-en.json").read_text(encoding="utf-8")); subj = pk["id"].rsplit("-", 1)[0]
    for s in pk["skills"]:
        for it in s["items"]:
            p = it.get("prompt") or ""
            if p.startswith("Fill the gap: "):
                S = p[14:]; a = str(it.get("answer")); t = (R.get(f"{a}@{subj}") or R.get(a) or {}).get("tr")
                seen.setdefault(S, set()).add(f"{a}={t}@{subj}")
for S, A in sorted(seen.items()):
    tr = (R.get(S) or {}).get('tr')
    print(tr, '   ##', '; '.join(sorted(A)))
print(len(seen))
