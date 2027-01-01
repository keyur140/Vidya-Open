# Where is an English word used as an exact string in the English packs (card term, answer, choice, keyword, other)?
import json, sys
sys.path.insert(0, "/home/user/vidya-open"); sys.path.insert(0, "/home/user/vidya-open/scripts/languages")
from translate_starter import STARTER
want = set(sys.argv[1:]); low = {w.lower() for w in want}
out = {}
def walk(o, path, subj, sk):
    if isinstance(o, dict):
        for k, v in o.items(): walk(v, path + [k], subj, sk)
    elif isinstance(o, list):
        for v in o: walk(v, path, subj, sk)
    elif isinstance(o, str) and o.lower() in low:
        out.setdefault(o, set()).add(f"{subj}/{sk}:{'.'.join(p for p in path[-2:])}")
for nm in STARTER:
    p = json.load(open(f"/home/user/vidya-open/packs/{nm}-en.json", encoding="utf-8")); subj = p["id"].rsplit("-", 1)[0]
    for s in p["skills"]:
        walk(s, [], subj, s.get("id", "?"))
for w in sorted(out): print(w, "::", " | ".join(sorted(out[w])))
