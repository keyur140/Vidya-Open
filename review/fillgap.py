# Derive "Fill the gap: X" translations from the reviewed store entry of X.
import json, sys
iso, lf, start, end, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
base_dec = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else {}
P = {"ben": "শূন্যস্থান পূরণ করুন: "}[iso]
st = json.load(open(f"vidya/mt_review/{iso}.json", encoding="utf-8"))["items"]
lst = json.load(open(lf, encoding="utf-8")); chunk_start = int(sys.argv[7]) if len(sys.argv) > 7 else start
dec = dict(base_dec); miss = []
for i in range(start, min(end, len(lst))):
    en = lst[i][0]; b = en[len("Fill the gap: "):]
    if not en.startswith("Fill the gap: ") or b not in st: miss.append(en); continue
    dec[str(i - chunk_start)] = {"tr": P + st[b]["tr"], "why": "derived from reviewed base sentence"}
json.dump(dec, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("dec", len(dec), "missing", miss)
