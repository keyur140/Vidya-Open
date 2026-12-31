# Harness helper: for each English text of a failed chunk, show glossary definitions (with Esperanto) or the item it answers.
import json, sys, glob
sys.path.insert(0, "/home/user/vidya-open"); sys.path.insert(0, "/home/user/vidya-open/scripts/languages")
from translate_starter import STARTER
st = json.load(open("/home/user/vidya-open/vidya/mt_review/epo.json", encoding="utf-8"))["items"]
lf, n = sys.argv[1], int(sys.argv[2]); part = json.load(open(lf, encoding="utf-8"))[n*100:(n+1)*100]
C = {}
for nm in STARTER:
    p = json.load(open(f"/home/user/vidya-open/packs/{nm}-en.json", encoding="utf-8")); subj = p["id"].rsplit("-", 1)[0]
    for s in p["skills"]:
        for g in s.get("glossary") or []:
            C.setdefault(g["term"], []).append(f"CARD def: {g['definition']} = {(st.get(g['definition']) or {}).get('tr')}")
        for it in s["items"]:
            if it.get("glossary"): continue
            vals = [str(it.get("answer"))] + list(it.get("choices") or [])
            for v in vals:
                C.setdefault(v, []).append(f"{'ANS' if v == str(it.get('answer')) else 'opt'} of: {it['prompt'][:90]} = {(st.get(it['prompt'][14:] if it['prompt'].startswith('Fill the gap: ') else it['prompt']) or {}).get('tr','')[:90]}")
for i, (e, t) in enumerate(part):
    c = C.get(e, [])
    if c: print(f"{i} {e}: " + " || ".join(sorted(set(c))[:3]))
