# usage: epo_same.py "text" ...  -> adds texts to same_spelling of vidya/mt_terms/epo.json
import json, sys
p = '/home/user/vidya-open/vidya/mt_terms/epo.json'; t = json.load(open(p))
for s in sys.argv[1:]:
    if s not in t['same_spelling']: t['same_spelling'].append(s)
json.dump(t, open(p, 'w'), ensure_ascii=False, indent=1); print(len(t['same_spelling']))
