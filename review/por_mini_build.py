# Portuguese mini audit: every text changed or held since audits 684 (lesson) and 685 (UI), plus decoys. Usage: por_mini_build.py seed
# Lesson part = every ledger text that differs from the pass-11 ledger (the one audit 684 graded) plus the fix684 keys, so frames
# built from changed definitions are included. UI part = strings held now (not graded as this exact text) + strings changed
# after audit 685 (decisions/por_ui_fix685.json). Decoys = 10 lesson items graded ok in 684 and 10 UI strings graded ok in 685,
# all unchanged since. Lesson items carry the same context notes as the lesson audits (lesson_ctx.py).
import json, random, sys, os, re, runpy
sys.path.insert(0, '/home/user/work/review'); import lesson_ctx; CT = lesson_ctx.build()
seed = int(sys.argv[1]); iso = 'por'; V = '/home/user/work/vidya-open/'; R = '/home/user/work/review/'
U = json.load(open(V + 'app/data/ui/por.json'))
G = json.load(open(V + 'runs/ui_translate/review_gated_por.json'))
fix685 = json.load(open(R + 'decisions/por_ui_fix685.json'))
items = []
gate = json.load(open(V + 'runs/ui_translate/audit/por-gate.json'))['graded']
for x in G:
    if gate.get(x['en']) != x['tr']: items.append(('ui-held', '[interface] ' + x['en'], x['tr']))
held_en = {x['en'] for x in G}
for en in fix685:
    if en in U['strings'] and en not in held_en:
        assert U['strings'][en] == fix685[en]['tr'], en
        items.append(('ui-changed', '[interface] ' + en, U['strings'][en]))
L = json.load(open(V + 'runs/translate/ledger/por.json'))['ledger']
P11 = json.load(open(R + 'por_ledger_p11.json'))['ledger']
f684 = json.load(open(R + 'decisions/por_fix684.json'))
ch = {k for k in L if k in P11 and L[k]['text'] != P11[k]['text']} | {k.split('@')[0] for k in f684}
for en in sorted(ch):
    v = L.get(en)
    if not v: print('not in ledger', en); continue
    g = 'lesson-gated-new' if v['method'] == 'reviewed-rewrite-gated' and not v['ready'] else 'lesson-changed'
    items.append((g, en, v['text']))
rnd = random.Random(seed)
k684 = json.load(open(R + 'por-seed684-key.json'))['key']
ok684 = set()
for h in 'abcd':
    for gr in json.load(open(R + f'audit_work/por-seed684-{h}-grades.json'))['grades']:
        if gr['grade'] == 'ok': ok684.add(gr['id'])
dl = [(k684[i]['en'], k684[i]['tr']) for i in sorted(ok684) if k684[i]['en'] in L and L[k684[i]['en']]['text'] == k684[i]['tr'] and k684[i]['en'] not in ch]
rnd.shuffle(dl); items += [('decoy-lesson', e, t) for e, t in dl[:10]]
k685 = json.load(open(R + 'por-seed685-ui-key.json'))['key']
ok685 = set()
for h in 'abcd':
    for gr in json.load(open(R + f'audit_work/audit-por685ui/por-seed685-ui-{h}-grades.json'))['grades']:
        if gr['grade'] == 'ok': ok685.add(gr['id'])
du = []
for i in sorted(ok685):
    e = re.sub(r'^\[interface\] (\[[^\]]*\] )?', '', k685[i]['en'])
    if U['strings'].get(e) == k685[i]['tr'] and e not in fix685: du.append(('[interface] ' + e, k685[i]['tr']))
rnd.shuffle(du); items += [('decoy-ui', e, t) for e, t in du[:10]]
rnd.shuffle(items)
CTX = runpy.run_path(R + 'spa_ui_ctx.py')['CTX']
CTX.update({
 'tests passed': '[teacher view: label under a number, level tests passed] ',
 '{0} started · {1} tests passed': '[teacher view: subjects started and level tests passed by one learner] ',
 '⬇ Save all {0} for offline ({1})': '[button; {0} is the number of England curriculum courses not yet saved, {1} their size such as 12 MB] ',
 'Top (numerator)': '[label of the upper number in a fraction tool] ',
 'Bottom (denominator)': '[label of the lower number in a fraction tool] ',
 'What is inside': '[card title of a list of what the app contains] ',
 'Held for review': '[badge on a contested fact that a person must still review] ',
 'How it stays accurate': '[heading of a section explaining how the app keeps its content correct] ',
 '✓ shown from lesson instead ({0})': '[tag under an AI tutor answer: the AI text was replaced by the lesson text; sibling tag: ✓ verified from lesson ({0})] ',
 'watching, profiling or identifying learners, above all children;': '[charter list item after "It must never be used for:"] ',
 '{0} skipped: not a valid approval.': '[after importing approvals; {0} is a number] ',
 '{0} skipped: the lesson text has changed since it was approved.': '[after importing approvals; {0} is a number] ',
 'Number readiness': '[early-years topic name] ',
 'Dental assisting': '[vocational subject name] ',
 'Training basics': '[subject name] ',
 'Up to 5 min': '[lesson length filter option] ', 'Over 15 min': '[lesson length filter option] ',
 'Level passed!': '[message after passing a level of a practice game] ',
 'On: ask me when there is one (checked about once a month)': '[update setting option; "one" is an update] ',
})
def withctx(e):
    if e.startswith('[interface] '):
        b = e[len('[interface] '):]
        return '[interface] ' + CTX.get(b, '') + b
    return lesson_ctx.note(CT, e) + e
key = {}; blind = []
for i, (g, e, t) in enumerate(items):
    iid = f'pm{i:03d}'; key[iid] = {'en': e, 'tr': t, 'group': g}; blind.append({'id': iid, 'en': withctx(e), 'ur': t})
P = R + f'audit_work/audit-por{seed}mini/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'por-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'shuffle_seed': seed, 'key': key}, open(R + f'por-seed{seed}-mini-key.json', 'w'), ensure_ascii=False, indent=0)
from collections import Counter; print(len(items), Counter(g for g, _, _ in items))
