# Occitan interface mini audit (1 Jan 2027, from epo_ui_mini_build.py): every interface string changed since audit 837
# (decisions/oci_ui_fix3.py), the strings held now (the changed ones that wait at the gate), and 10 decoys graded ok in 837 and unchanged since.
# Same blind format and prompt as the full interface audit; the context notes come from the key of audit 837. Usage: seed
import json, random, sys, os, runpy
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
U = json.load(open(V + 'app/data/ui/oci.json'))['strings']
G = json.load(open(V + 'runs/ui_translate/review_gated_oci.json'))
F = runpy.run_path(R + 'decisions/oci_ui_fix3.py')['F']
k837 = json.load(open(R + 'oci-seed837-ui-key.json'))['key']; EN = {v['en0']: v['en'] for v in k837.values()}
held = {x['en']: x['tr'] for x in G}
items = [('held', e, t) for e, t in sorted(held.items())]
for e in sorted(F):
    if e in held: continue
    assert U.get(e) == F[e], e
    items.append(('ui-changed', e, U[e]))
ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/audit-oci837ui/oci-seed837-ui-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
du = sorted((k837[i]['en0'], k837[i]['tr']) for i in ok if k837[i]['en0'] not in F and U.get(k837[i]['en0']) == k837[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(du); items += [('decoy-ui', e, t) for e, t in du[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'um{i:04d}'; key[iid] = {'en': EN[e], 'en0': e, 'group': g, 'tr': t}; blind.append({'id': iid, 'en': key[iid]['en'], 'ur': t})
P = R + f'audit_work/audit-oci{seed}ui/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'oci-seed{seed}-ui-a-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'shuffle_seed': seed, 'kind': 'mini', 'key': key}, open(R + f'oci-seed{seed}-ui-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
