# Swedish mini audit 807 (27 Dec 2026): the 13 review-store changes of decisions/swe_fix807.json (10 quiz items left out
# because the answer word was not in the fact, and the word-sense check: concrete/plan/feed/harvest), the one older
# audit-gated word that kept a quiz item out (vein -> ven, care course), every frame and quiz item that uses them, shown
# as the learner will see it, and 10 decoys graded ok in 803. Usage (from the clone): swe_mini807_build.py seed
# The quiz items are built in memory by vidya/translate.py itself; only for this build the 3 audit-gated texts below are
# treated as released (nothing is written to the packs; the real release needs this audit to pass).
import json, random, sys, collections
sys.path.insert(0, '/home/user/vidya-open'); sys.path.insert(0, '/home/user/work/review')
from vidya import translate as TR
from scripts.languages.translate_starter import STARTER
seed = int(sys.argv[1]); V = '/home/user/vidya-open/'; R = '/home/user/work/review/'
D = json.load(open(R + 'decisions/swe_fix807.json')); S = json.load(open(V + 'vidya/mt_review/swe.json'))['items']
PENDING = {('spreadsheet', 'kalkylprogram'), ('plan', 'lektionsplanering'), ('vein', 'ven')}
_g = TR.gated_release_ok
TR.gated_release_ok = lambda iso, s=None, text=None: _g(iso, s, text) or (s, text) in PENDING
eng = TR.Engine('swe_Latn'); pt = TR.PackTranslator(eng, True); lang = TR.LANGS['swe_Latn']
WC = {(k.split('@')[0], k.split('@')[1] if '@' in k else None) for k in D if not k.endswith('.')} | {('vein', 'care')}
words = {w for w, _ in WC}
in_course = lambda w, n: (w, None) in WC or (w, n) in WC
facts = {k for k in D if k.endswith('.')}
items = []; expect = {}
def short(it):
    p = it['prompt']; c = it.get('choices')
    return p + (' | choices: ' + ' / '.join(c) if c else '') + f" | answer: {it['answer']}"
for n in STARTER:
    pack = json.load(open(V + f'packs/{n}-en.json'))
    out, _ = TR.translate_pack(pack, pt, lang)
    for s, so in zip(pack['skills'], out['skills']):
        t = s.get('title', s['id'])
        for g, tg in zip(s.get('glossary', []), so.get('glossary', [])):
            if in_course(g['term'], n):
                items.append(('lesson-changed', f"[word card in the {n} course, lesson “{t}”; English meaning: {g['definition']}] {g['term']}", g['term'], tg['term']))
        so_items = {x['id']: x for x in so['items']}
        for it in s['items']:
            blob = [it['prompt'], str(it['answer'])] + list(it.get('choices') or [])
            hit = any(in_course(x, n) for x in blob) or any(f'“{w}”' in it['prompt'] for w in words if in_course(w, n)) \
                  or ('fact' in it and s['facts'][it['fact']] in facts)
            if not hit: continue
            ty = so_items.get(it['id']); assert ty, (n, it['id'], 'still left out')
            expect[f'{n}:{it["id"]}'] = ty
            items.append(('quiz-item', f"[quiz item in the {n} course, lesson “{t}”, as the learner sees it] {short(it)}", None, short(ty)))
        for f in s.get('facts', []):
            if f in facts: items.append(('lesson-changed', f, f, so['facts'][s['facts'].index(f)]))
for k, d in D.items():                                           # answers of quiz items that are not word cards
    w, c = (k.split('@') + [None])[:2]
    if w in facts or any(x[2] == w and (c is None or f'the {c} course' in x[1]) for x in items if x[0] == 'lesson-changed'): continue
    items.append(('lesson-changed', f"[a quiz answer in the {c or 'farming'} course] {w}", w, S[k]['tr']))
items.append(('lesson-changed', '[an answer choice in the care course for the question: The place where two bones meet is called a what?] vein', 'vein', 'ven'))
seen = set(); uniq = []
for x in items:
    if (x[1], x[3]) not in seen: seen.add((x[1], x[3])); uniq.append(x)
items = uniq
L = json.load(open(V + 'runs/translate/ledger/swe.json'))['ledger']
k803 = json.load(open(R + 'swe-seed803-key.json'))['key']; ok = set()
for h in 'abcd':
    for g in json.load(open(R + f'audit_work/swe-seed803-{h}-grades.json'))['grades']:
        if g['grade'] == 'ok': ok.add(g['id'])
ch = set(words) | facts
dl = sorted((k803[i]['en'], k803[i]['tr']) for i in ok if '@' not in k803[i]['en'] and k803[i]['en'] not in ch and L.get(k803[i]['en'], {}).get('text') == k803[i]['tr'])
rnd = random.Random(seed); rnd.shuffle(dl); items += [('decoy-lesson', e, e, t) for e, t in dl[:10]]
rnd.shuffle(items)
key = {}; blind = []
for i, (g, shown, en, t) in enumerate(items):
    iid = f'm{i:04d}'; key[iid] = {'group': g, 'en': en if en else shown, 'shown': shown, 'tr': t}; blind.append({'id': iid, 'en': shown, 'tr': t})
json.dump(blind, open(R + f'audit_work/swe-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'kind': 'mini', 'key': key}, open(R + f'swe-seed{seed}-mini-key.json', 'w'), ensure_ascii=False, indent=0)
json.dump(expect, open(R + f'swe-seed{seed}-expected-items.json', 'w'), ensure_ascii=False, indent=0)
print(len(items), collections.Counter(g for g, *_ in items))
