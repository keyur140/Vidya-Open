# Fill-gap slot -> (lesson, English answer, Swedish answer as built from the ledger/store) for the Swedish leftover review.
import json, glob
L = json.load(open("/home/user/vidya-open/runs/translate/ledger/swe.json"))["ledger"]
ST = json.load(open("/home/user/vidya-open/vidya/mt_review/swe.json"))["items"]
M = {}
for f in sorted(glob.glob("/home/user/vidya-open/app/packs/*-en.json")):
    d = json.load(open(f))
    for sk in d["skills"]:
        for it in sk.get("items", []):
            p = it.get("prompt", "")
            if p.startswith("Fill the gap: "):
                s = p[len("Fill the gap: "):]; a = it.get("answer")
                sv = (ST.get(a) or {}).get("tr") or (L.get(a) or {}).get("text")
                M.setdefault(s, f"{f.split('/')[-1][:-8]}/{sk['id']} ANSWER “{a}” = sv “{sv}” alts={it.get('alts')}")
