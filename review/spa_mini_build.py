# Spanish mini audit: every text changed or held since audits 661 (lesson) and 662 (UI), plus decoys. Usage: spa_mini_build.py seed
# Lesson part = every ledger text that differs from the pass-7 ledger (the one audit 661 graded), so frames built from
# changed definitions are included; plus the perspective gap item as the app will build it once the fact is released.
import json, random, sys, os, re, runpy
seed = int(sys.argv[1]); iso = 'spa'; V = '/home/user/work/vidya-open/'; R = '/home/user/work/review/'
U = json.load(open(V + 'app/data/ui/spa.json'))
G = json.load(open(V + 'runs/ui_translate/review_gated_spa.json'))
fix662 = json.load(open(R + 'decisions/spa_ui_fix662.json'))
items = []
# UI held (not yet graded as this exact text)
gate = json.load(open(V + 'runs/ui_translate/audit/spa-gate.json'))['graded']
for x in G:
    if gate.get(x['en']) != x['tr']: items.append(('ui-held', '[interface] ' + x['en'], x['tr']))
held_en = {x['en'] for x in G}
# UI changed after audit 662 and shown now
for en in fix662:
    if en in U['strings'] and en not in held_en:
        items.append(('ui-changed', '[interface] ' + en, U['strings'][en]))
# lesson: every text changed since the pass-7 ledger
L = json.load(open(V + 'runs/translate/ledger/spa.json'))['ledger']
P7 = json.load(open(R + 'spa_ledger_p7.json'))['ledger']
f661 = json.load(open(R + 'decisions/spa_fix661.json'))
ch = {k for k in L if k in P7 and L[k]['text'] != P7[k]['text']} | {k.split('@')[0] for k in f661}
for en in sorted(ch):
    v = L.get(en)
    if not v: print('not in ledger', en); continue
    g = 'lesson-gated-new' if v['method'] == 'reviewed-rewrite-gated' and not v['ready'] else 'lesson-changed'
    items.append((g, en, v['text']))
# the perspective gap item (lesson is English fallback until its gated fact is released)
pf = L['In one-point perspective, parallel lines meet at a vanishing point.']['text']
assert pf.count('punto de fuga') == 1
items.append(('lesson-gap', 'Fill the gap: In one-point perspective, parallel lines meet at a _____.',
              'Completa el espacio: ' + pf.replace('punto de fuga', '_____')))
# decoys: graded ok in 661 / 662 and unchanged
rnd = random.Random(seed)
k661 = json.load(open(R + 'spa-seed661-key.json'))['key']
ok661 = set()
for h in 'abcd':
    for gr in json.load(open(R + f'audit_work/spa-seed661-{h}-grades.json'))['grades']:
        if gr['grade'] == 'ok': ok661.add(gr['id'])
dl = [(k661[i]['en'], k661[i]['tr']) for i in sorted(ok661) if k661[i]['en'] in L and L[k661[i]['en']]['text'] == k661[i]['tr'] and k661[i]['en'] not in ch]
rnd.shuffle(dl); items += [('decoy-lesson', e, t) for e, t in dl[:10]]
k662 = json.load(open(R + 'spa-seed662-ui-key.json'))['key']
ok662 = set()
for h in 'abcd':
    for gr in json.load(open(R + f'audit_work/audit-spa662ui/spa-seed662-ui-{h}-grades.json'))['grades']:
        if gr['grade'] == 'ok': ok662.add(gr['id'])
du = []
for i in sorted(ok662):
    e = re.sub(r'^\[interface\] (\[[^\]]*\] )?', '', k662[i]['en'])
    if U['strings'].get(e) == k662[i]['tr'] and e not in fix662: du.append(('[interface] ' + e, k662[i]['tr']))
rnd.shuffle(du); items += [('decoy-ui', e, t) for e, t in du[:10]]
rnd.shuffle(items)
CTX = runpy.run_path(R + 'spa_ui_ctx.py')['CTX']
CTX.update({
 'New': '[lesson progress filter label, one of: New / Started / Mastered / Due for review] ',
 'Mastered': '[lesson progress filter label, one of: New / Started / Mastered / Due for review] ',
 '⭐ Mastered.': '[lesson status line] ',
 'Best next for me': '[lesson sort option, one of: Best next for me / A to Z / Shortest first / Easiest to read first / By level / Due for review first] ',
 'Easiest to read first': '[lesson sort option, one of: Best next for me / A to Z / Shortest first / Easiest to read first / By level / Due for review first] ',
 'Due for review first': '[lesson sort option, one of: Best next for me / A to Z / Shortest first / Easiest to read first / By level / Due for review first] ',
 '⬇ Save all {0} for offline ({1})': '[button; {0} is the number of England curriculum courses not yet saved, {1} their size such as 12 MB] ',
 'Each source sentence is fingerprinted, so anyone can repeat the check.': '[in the "Why trust this?" panel under a fact, after the list of publishers that confirm it] ',
 'Last checked': '[label before a date in the fact-check panel] ',
 '· re-check due': '[tag after the date when a fact must be checked again] ',
 'Foundation tier': '[GCSE exam tier] ', 'Higher tier': '[GCSE exam tier] ',
 'Basics course': '[course type label] ',
 'Recommended next:': '[label before the name of the lesson the app suggests next] ',
 'Flip the card': '[flashcard button] ',
})
CTXL = {'Fill the gap: In one-point perspective, parallel lines meet at a _____.': '[quiz gap item; expected answer: vanishing point] ',
        'A plan for what will be taught in one lesson is called a lesson what?': '[teacher-training quiz question; answer: lesson plan] '}
def withctx(e):
    if e.startswith('[interface] '):
        b = e[len('[interface] '):]
        return '[interface] ' + CTX.get(b, '') + b
    return CTXL.get(e, '') + e
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'sm{i:03d}'; key[iid] = {'en': e, 'tr': t, 'group': g}; blind.append({'id': iid, 'en': withctx(e), 'ur': t})
P = R + f'audit_work/audit-spa{seed}mini/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'spa-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'shuffle_seed': seed, 'key': key}, open(R + f'spa-seed{seed}-mini-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
