# Swedish interface mini audit after audit 802: every string changed since 802 (decisions/swe_ui_fix2.py), the strings held now,
# and 10 decoys graded ok in 802 and unchanged since. Same blind format and prompt as the full interface audit. Usage: seed
import json, random, sys, os, re, runpy
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
U = json.load(open(V + 'app/data/ui/swe.json'))['strings']
G = json.load(open(V + 'runs/ui_translate/review_gated_swe.json'))
F = runpy.run_path(R + 'decisions/swe_ui_fix2.py')['F']
CTX = runpy.run_path(R + 'spa_ui_ctx.py')['CTX']
held = {x['en']: x['tr'] for x in G}
items = [('held', e, t) for e, t in sorted(held.items())]
for e in sorted(F):
    if e in held: continue
    assert U.get(e) == F[e], e
    items.append(('ui-changed', e, U[e]))
k802 = json.load(open(R + 'swe-seed802-ui-key.json'))['key']; ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/audit-swe802ui/swe-seed802-ui-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
du = sorted((k802[i]['en0'], k802[i]['tr']) for i in ok if k802[i]['en0'] not in F and U.get(k802[i]['en0']) == k802[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(du); items += [('decoy-ui', e, t) for e, t in du[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'um{i:04d}'; key[iid] = {'en': '[interface] ' + CTX.get(e, '') + e, 'en0': e, 'group': g, 'tr': t}; blind.append({'id': iid, 'en': key[iid]['en'], 'ur': t})
P = R + f'audit_work/audit-swe{seed}ui/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'swe-seed{seed}-ui-a-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'shuffle_seed': seed, 'kind': 'mini', 'key': key}, open(R + f'swe-seed{seed}-ui-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
