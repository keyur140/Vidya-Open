import json, sys
p = '/home/user/vidya-open/vidya/mt_terms/oci.json'; d = json.load(open(p))
s = d['same_spelling']
for w in sys.argv[1:]:
    if w not in s: s.append(w)
json.dump(d, open(p, 'w'), ensure_ascii=False, indent=1); print(len(s))
