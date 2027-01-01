# Occitan mini audit builder (1 Jan 2027, from epo_mini_build.py): the lesson texts named in the decision files (argument 2, comma list; a file may be a dict or a list of English keys),
# with the frames built from them and the fill-the-gap items rebuilt from them as the app builds them; decoys: 10 items graded ok in audit 836, unchanged since. A course key (word@course) is shown with the course's own text and a note.
# No interface part.
import json, random, sys, os, re, glob, runpy
sys.path.insert(0, '/home/user/work/review'); import lesson_ctx
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
STARTER = ['arts','business','care','civics','computing','engineering','farming','geography','health','history','humanities','life','maths','money','science','services','society','teaching']
lesson_ctx.glob.glob = lambda p: [V + f'packs/{n}-en.json' for n in STARTER]; CT = lesson_ctx.build()
L = json.load(open(V + 'runs/translate/ledger/oci.json'))['ledger']
DECS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['oci_quiz1.json','oci_quiz2.json']   # lesson decision files whose keys changed
ST = json.load(open(V + 'vidya/mt_review/oci.json'))['items']
VN = {'two@health': '[answer choice in the health lesson “The heart” for the question: How many chambers does the human heart have? (Occitan: Quantas cambras a lo còr uman?); the number agrees with the feminine noun cambras] '}
ch = set().union(*[set(json.load(open(R + 'decisions/' + d))) for d in DECS])
items = []
for k in sorted(ch):
    if '@' in k:
        e, c = k.split('@'); items.append(('variant-changed', VN[k] + e, ST[k]['tr']))
    else: items.append(('lesson-changed', k, L[k]['text']))
FR = re.compile(r'^(?:What does “(.+)” mean\?|That is the meaning of “(.+)”\.|Which word means: “(.+)”|Fill the gap: (.+))$')
for k, v in sorted(L.items()):
    m = FR.match(k)
    if m and next(g for g in m.groups() if g) in ch: items.append(('frame-changed', k, v['text']))
for n in STARTER:
    en = json.load(open(V + f'packs/{n}-en.json')); tv = {s['id']: s for s in json.load(open(V + f'packs/{n}-oci.json'))['skills']}
    for sk in en['skills']:
        for it in sk.get('items', []) or []:
            fi = it.get('fact')
            if fi is None or not it['id'].split('-')[-1].startswith('g'): continue
            if sk['facts'][fi] in ch or it['answer'] in ch:
                s = next((x for x in tv.get(sk['id'], {}).get('items', []) if x['id'] == it['id']), None)
                ft, at = L[sk['facts'][fi]]['text'], L[it['answer']]['text']           # the gap as the app builds it: the answer's first place in the fact
                j = ft.lower().find(at.lower()); assert j >= 0, (it['id'], ft, at)
                pr = 'Emplena lo void: ' + ft[:j] + '_____' + ft[j + len(at):]
                if s and not s['prompt'].startswith('Fill the gap'): assert s['prompt'] == pr and s['answer'].lower() == at.lower(), (s, pr)   # same as the pack where the lesson is offered
                items.append(('gap-rebuilt', f"[fill-the-gap item as the learner sees it, with its answer] {it['prompt']} (answer: {it['answer']})", f"{pr} (respòsta: {s['answer'] if s and not s['prompt'].startswith('Fill the gap') else at})"))
UF = {}
UN = {'Pushes and pulls': '[interface: a primary science topic name in the subject map] ', 'The lesson list could not be loaded. Connect to the internet once and it stays on this device.': '[interface: an app message] '}
U = {}
for e, t in sorted(UF.items()): assert U[e] == t; items.append(('ui-changed', UN[e] + e, t))
k810 = json.load(open(R + 'oci-seed836-key.json'))['key']; ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/oci-seed836-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
dl = sorted((k810[i]['en'], k810[i]['tr']) for i in ok if '@' not in k810[i]['en'] and k810[i]['en'] not in ch and L.get(k810[i]['en'], {}).get('text') == k810[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(dl); items += [('decoy-lesson', e, t) for e, t in dl[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'm{i:04d}'; note = lesson_ctx.note(CT, e) if g in ('lesson-changed', 'frame-changed', 'decoy-lesson') else ''
    key[iid] = {'group': g, 'en': e, 'tr': t}; blind.append({'id': iid, 'en': note + e, 'tr': t})
P = R + 'audit_work/'
json.dump(blind, open(P + f'oci-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'kind': 'mini', 'key': key}, open(R + f'oci-seed{seed}-mini-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
