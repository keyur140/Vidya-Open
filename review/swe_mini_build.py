# Usage for a later round: swe_mini_build.py seed decisions1.json,decisions2.json (lesson changes only).
# Swedish mini audit after lesson audit 803 and interface mini audit 804. Usage (from the clone): swe_mini_build.py seed
# Lesson part: every review-store key changed after 803 (decisions/swe_fix803.json, swe_fixgaps.json) with its current ledger text,
# every frame built from one of them, and the fill-the-gap item the app rebuilds from each changed fact (prompt + answer, as a learner sees it).
# Interface part: the 2 strings changed after 804 (decisions/swe_ui_fix3.py). Decoys: 10 lesson items graded ok in 803, unchanged since.
import json, random, sys, os, re, glob, runpy
sys.path.insert(0, '/home/user/work/review'); import lesson_ctx
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
STARTER = ['arts','business','care','civics','computing','engineering','farming','geography','health','history','humanities','life','maths','money','science','services','society','teaching']
lesson_ctx.glob.glob = lambda p: [V + f'packs/{n}-en.json' for n in STARTER]; CT = lesson_ctx.build()
L = json.load(open(V + 'runs/translate/ledger/swe.json'))['ledger']
DECS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['swe_fix803.json', 'swe_fixgaps.json']   # lesson decision files whose keys changed
ch = set().union(*[set(json.load(open(R + 'decisions/' + d))) for d in DECS])
items = []
for k in sorted(ch):
    e = k.split('@')[0]; items.append(('lesson-changed', e, L[e]['text']))
FR = re.compile(r'^(?:What does “(.+)” mean\?|That is the meaning of “(.+)”\.|Which word means: “(.+)”|Fill the gap: (.+))$')
for k, v in sorted(L.items()):
    m = FR.match(k)
    if m and next(g for g in m.groups() if g) in ch: items.append(('frame-changed', k, v['text']))
for n in STARTER:
    en = json.load(open(V + f'packs/{n}-en.json')); sv = {s['id']: s for s in json.load(open(V + f'packs/{n}-swe.json'))['skills']}
    for sk in en['skills']:
        for it in sk.get('items', []) or []:
            fi = it.get('fact')
            if fi is None or not it['id'].split('-')[-1].startswith('g'): continue
            if sk['facts'][fi] in ch or it['answer'] in ch:
                s = next((x for x in sv.get(sk['id'], {}).get('items', []) if x['id'] == it['id']), None)
                ft, at = L[sk['facts'][fi]]['text'], L[it['answer']]['text']           # the gap as the app builds it: the answer's first place in the fact
                j = ft.lower().find(at.lower()); assert j >= 0, (it['id'], ft, at)
                pr = 'Fyll i luckan: ' + ft[:j] + '_____' + ft[j + len(at):]
                if s and not s['prompt'].startswith('Fill the gap'): assert s['prompt'] == pr and s['answer'] == at, (s, pr)   # same as the pack where the lesson is offered
                items.append(('gap-rebuilt', f"[fill-the-gap item as the learner sees it, with its answer] {it['prompt']} (answer: {it['answer']})", f"{pr} (svar: {at})"))
UF = runpy.run_path(R + 'decisions/swe_ui_fix3.py')['F'] if len(sys.argv) <= 2 else {}
UN = {'Pushes and pulls': '[interface: a primary science topic name in the subject map] ', 'The lesson list could not be loaded. Connect to the internet once and it stays on this device.': '[interface: an app message] '}
U = json.load(open(V + 'app/data/ui/swe.json'))['strings']
for e, t in sorted(UF.items()): assert U[e] == t; items.append(('ui-changed', UN[e] + e, t))
k803 = json.load(open(R + 'swe-seed803-key.json'))['key']; ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/swe-seed803-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
dl = sorted((k803[i]['en'], k803[i]['tr']) for i in ok if '@' not in k803[i]['en'] and k803[i]['en'] not in ch and L.get(k803[i]['en'], {}).get('text') == k803[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(dl); items += [('decoy-lesson', e, t) for e, t in dl[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'm{i:04d}'; note = lesson_ctx.note(CT, e) if g in ('lesson-changed', 'frame-changed', 'decoy-lesson') else ''
    key[iid] = {'group': g, 'en': e, 'tr': t}; blind.append({'id': iid, 'en': note + e, 'tr': t})
P = R + 'audit_work/'
json.dump(blind, open(P + f'swe-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'kind': 'mini', 'key': key}, open(R + f'swe-seed{seed}-mini-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
