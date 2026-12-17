# Spelling consistency of vowel signs (read-only): words that differ only by short/long vowel or nasal sign. Usage: matra.py iso
import json, sys, re
from collections import Counter, defaultdict
iso = sys.argv[1]
ROOT = "/home/user/work/vidya-open/"
PAIRS = {"guj": ["િી", "ુૂ", "ેૈ", "ોૌ", "ંઁ", "ઇઈ", "ઉઊ", "શષસ"],
         "hin": ["िी", "ुू", "ेै", "ोौ", "ंँ", "इई", "उऊ", "शष"],
         "ben": ["িী", "ুূ", "েৈ", "োৌ", "ংঁ", "ইঈ", "উঊ", "শষস", "নণ", "জয"]}[iso]
RNG = {"guj": "[\u0A80-\u0AE3]+", "hin": "[\u0900-\u0963\u0971-\u097F]+", "ben": "[\u0980-\u09E3\u09F0-\u09F1]+"}[iso]
def skel(w):
    for p in PAIRS:
        for c in p[1:]: w = w.replace(c, p[0])
    return w
led = json.load(open(ROOT + f"runs/translate/ledger/{iso}.json"))["ledger"]
texts = [v["text"] for v in led.values() if v.get("text")]
try: texts += [v["tr"] for v in json.load(open(ROOT + f"vidya/mt_review/{iso}.json"))["items"].values()]
except FileNotFoundError: pass
cnt = Counter(w for t in texts for w in re.findall(RNG, t))
groups = defaultdict(set)
for w in cnt: groups[skel(w)].add(w)
out = []
for k, ws in groups.items():
    if len(ws) > 1:
        out.append(sorted(((w, cnt[w]) for w in ws), key=lambda x: -x[1]))
out.sort(key=lambda g: -sum(c for _, c in g))
json.dump(out, open(f"/home/user/work/review/ortho/{iso}-matra.json", "w"), ensure_ascii=False, indent=0)
print(iso, len(cnt), "distinct words,", len(out), "groups with vowel-sign variants")
for g in out[:60]: print(g)
