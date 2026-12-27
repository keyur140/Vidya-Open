# Harness helper: propose each gap sentence of the unreviewed p2 list from its reviewed fact sentence (answer cut out as a whole word).
import json, sys, re
sys.path.insert(0, "/home/user/vidya-open"); sys.path.insert(0, "/home/user/vidya-open/scripts/languages")
import vidya.translate as T
from translate_starter import STARTER
R = json.load(open("/home/user/vidya-open/vidya/mt_review/cat.json", encoding="utf-8"))["items"]
G = {}
for n in STARTER:
    pk = json.loads((T.ROOT / "packs" / f"{n}-en.json").read_text(encoding="utf-8")); subj = pk["id"].rsplit("-", 1)[0]
    for s in pk["skills"]:
        for it in s["items"]:
            p = it.get("prompt") or ""
            if p.startswith("Fill the gap: "):
                G.setdefault(p[14:], []).append((str(it.get("answer")), subj))
todo = json.load(open("/home/user/work/review/cat_unrev_p2.json", encoding="utf-8")); n = int(sys.argv[1]); S = 100
part = todo[n*S:(n+1)*S]; out = {}
for i, (e, t) in enumerate(part):
    rows = []
    for a, subj in sorted(set(G.get(e, []))):
        fact = e.replace("_____", a); ft = (R.get(fact) or {}).get("tr"); at = (R.get(f"{a}@{subj}") or R.get(a) or {}).get("tr")
        if a.isdigit(): at = a
        if not ft or not at: rows.append(f"NOFACT fact={ft} ans={at}"); continue
        m = [x for x in re.finditer(r"(?<![\w-])" + re.escape(at) + r"(?![\w])", ft, flags=re.I)]
        if len(m) == 1: g = ft[:m[0].start()] + "_____" + ft[m[0].end():]; rows.append(("OK", g, at))
        else: rows.append(f"ANS x{len(m)} fact={ft} ans={at}")
    oks = {r[1] for r in rows if isinstance(r, tuple)}
    if len(oks) == 1 and len(rows) == 1: out[i] = rows[0][1]; print(f"{i} | {e} | AUTO {rows[0][1]}   [ans {rows[0][2]}]")
    else: print(f"{i} | {e} | MT {t} || {rows}")
json.dump(out, open(f"/home/user/work/review/cat_gapauto_{n}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
