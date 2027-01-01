# Esperanto interface mini audit (31 Dec 2026, from swe_ui_mini_build.py): every interface string changed since audit 829
# (decisions/epo_ui_fix3.py), the strings held now (none after 829), and 10 decoys graded ok in 829 and unchanged since.
# Same blind format and prompt as the full interface audit; the context notes come from the key of audit 829. Usage: seed
import json, random, sys, os, runpy
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
U = json.load(open(V + 'app/data/ui/epo.json'))['strings']
G = json.load(open(V + 'runs/ui_translate/review_gated_epo.json'))
F = runpy.run_path(R + 'decisions/epo_ui_fix3.py')['F']
k829 = json.load(open(R + 'epo-seed829-ui-key.json'))['key']; EN = {v['en0']: v['en'] for v in k829.values()}
held = {x['en']: x['tr'] for x in G}
items = [('held', e, t) for e, t in sorted(held.items())]
for e in sorted(F):
    if e in held: continue
    assert U.get(e) == F[e], e
    items.append(('ui-changed', e, U[e]))
ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/audit-epo829ui/epo-seed829-ui-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
du = sorted((k829[i]['en0'], k829[i]['tr']) for i in ok if k829[i]['en0'] not in F and U.get(k829[i]['en0']) == k829[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(du); items += [('decoy-ui', e, t) for e, t in du[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'um{i:04d}'; key[iid] = {'en': EN[e], 'en0': e, 'group': g, 'tr': t}; blind.append({'id': iid, 'en': key[iid]['en'], 'ur': t})
P = R + f'audit_work/audit-epo{seed}ui/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'epo-seed{seed}-ui-a-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'shuffle_seed': seed, 'kind': 'mini', 'key': key}, open(R + f'epo-seed{seed}-ui-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
