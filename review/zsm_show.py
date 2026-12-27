# Harness: show one Standard Malay review batch with where each sentence is used (short ones get the lesson id as context).
import json, sys
b = int(sys.argv[1]); size = int(sys.argv[2]) if len(sys.argv) > 2 else 100; lo = int(sys.argv[3]) if len(sys.argv) > 3 else 0
q = json.load(open("/home/user/vidya-open/runs/translate/review_queue/zsm.json"))["items"]
items = q[b * size:(b + 1) * size]
print(f"# batch {b} of {(len(q) + size - 1) // size} ({len(items)} items)")
for i, x in enumerate(items):
    if i < lo: continue
    ctx = (" [" + x["used_in"][0] + "]") if len(x["en"].split()) <= 4 and x.get("used_in") else ""
    print(f"{i} | {x['en']} | {x['tr']}{ctx}")
