# Harness: add reviewed same-spelling words to vidya/mt_terms/zsm.json. Usage: zsm_same.py word [word ...]
import json, sys
p = '/home/user/vidya-open/vidya/mt_terms/zsm.json'; T = json.load(open(p))
for w in sys.argv[1:]:
    if w not in T['same_spelling']: T['same_spelling'].append(w)
json.dump(T, open(p, 'w'), ensure_ascii=False, indent=1); print(len(T['same_spelling']))
