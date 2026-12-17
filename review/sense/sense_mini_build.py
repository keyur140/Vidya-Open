# Sense mini audit (17 Dec 2026): every word card and quiz item in the built packs whose English word is one of the
# course-dependent homonyms (concrete, plan, feed, consumer, subject, harvest), each shown with its course and the
# card's English meaning, plus 10 decoy word cards from the same courses. One blind grader. Usage: sense_mini_build.py iso seed
import json, glob, random, sys, os, collections
iso, seed = sys.argv[1], int(sys.argv[2]); V = '/home/user/work/vidya-open/'; R = '/home/user/work/review/'
W = {'concrete', 'plan', 'feed', 'consumer', 'subject', 'harvest'}
items = []; pool = []
FIXK = {}
for ff in sorted(glob.glob(R + f'sense/{iso}_*fix*.json')): FIXK.update(json.load(open(ff)))
for f in sorted(glob.glob(V + 'packs/*-en.json')):
    c = f.split('/')[-1][:-8]
    try: b = json.load(open(f.replace('-en.json', f'-{iso}.json')))
    except FileNotFoundError: continue
    a = json.load(open(f)); bs = {s['id']: s for s in b['skills']}
    for s in a['skills']:
        t = bs.get(s['id'])
        if not t: continue
        gl = {g['term']: g['definition'] for g in s.get('glossary', [])}
        for i, g in enumerate(s.get('glossary', [])):
            if i >= len(t.get('glossary', [])): continue
            tg = t['glossary'][i]
            e = f"[word card in the {c} course; English meaning of the card: “{g['definition']}”] {g['term']}"
            x = (e, tg['term'], f"{g['term']}@{c}")
            if tg['term'] == g['term'] and (g['term'] in W or any(fk.split('@')[0] == g['term'] for fk in FIXK)): continue   # English fallback: the card's text is not released yet; its stored text is graded as a 'fix' item
            (items if g['term'] in W else pool).append(x)
        ti = {y['id']: y for y in t.get('items', [])}
        for y in s.get('items', []):
            ty = ti.get(y['id'])
            if not ty: continue
            if ty['prompt'] == y['prompt']: continue   # English fallback (text not released yet): its stored text is graded as a 'fix' item
            words = W & ({y.get('answer')} | {w for w in W if f'“{w}”' in y.get('prompt', '')})
            if not words: continue
            w = sorted(words)[0]; m = gl.get(w)
            note = f"[quiz item in the {c} course" + (f"; the word “{w}” here means: “{m}”" if m else "") + "]"
            items.append((f"{note} {y['prompt']}  ANSWER: {y['answer']}", f"{ty['prompt']}  ANSWER: {ty['answer']}", f"{w}@{c}"))
# every decision of the sense fix and of later audit fixes, as stored (gated texts are not in the packs until an audit releases them)
DEF = {}; WHERE = {}
for f in sorted(glob.glob(V + 'packs/*-en.json')):
    c = f.split('/')[-1][:-8]
    def walk(o):
        if isinstance(o, str): WHERE.setdefault(o, set()).add(c)
        elif isinstance(o, dict): [walk(v) for v in o.values()]
        elif isinstance(o, list): [walk(v) for v in o]
    for s in json.load(open(f))['skills']:
        walk(s)
        for g in s.get('glossary', []): DEF.setdefault((g['term'], c), []).append(g['definition'])
        for y in s.get('items', []):
            if isinstance(y.get('answer'), str) and not y['prompt'].startswith('Which word means'): DEF.setdefault((y['answer'], c), []).append('the answer of: ' + y['prompt'])
store = json.load(open(V + f'vidya/mt_review/{iso}.json'))['items']
fixkeys = {}
for ff in sorted(glob.glob(R + f'sense/{iso}_*fix*.json')): fixkeys.update(json.load(open(ff)))
for k in fixkeys:
    if k.startswith('Fill the gap:'): continue           # gap exercises are built by code from the fact (D63); the built item is graded instead
    en, _, c = k.rpartition('@') if '@' in k else (k, '', '')
    words = [x for x in W if f'“{x}”' in en]
    w = words[0] if words else en
    cs_ = [c] if c else sorted({cc for (ww, cc) in DEF if ww == w} or WHERE.get(en, set()))
    for cc in cs_:
        ds = list(dict.fromkeys(DEF.get((w, cc), [])))
        card = [d for d in ds if not d.startswith('the answer of')]
        dfor = [d[len('the answer of: What does “'):].split('”')[0] for d in ds if d.startswith('the answer of: What does “')]
        if card and not words: note = f"[word card in the {cc} course; “{w}” here means: “{' / '.join(card)}”]"
        elif dfor: note = f"[definition on the word card “{dfor[0]}” in the {cc} course]"
        elif words: note = f"[quiz frame in the {cc} course; “{w}” here means: “{' / '.join(card or ds)}”]"
        else: note = f"[lesson text in the {cc} course]"
        items.append((f"{note} {en}", store[k]['tr'], f'fix:{k}'))
seen = set(); items = [x for x in items if not (x[:2] in seen or seen.add(x[:2]))]
rnd = random.Random(seed); cs = {k.split('@')[-1] for _, _, k in items if '@' in k}
pool = [x for x in pool if x[2].split('@')[1] in cs and x[1] != x[2].split('@')[0]]   # never an English fallback card as a decoy; rnd.shuffle(pool)
allx = [('fix' if x[2].startswith('fix:') else 'sense',) + x for x in items] + [('decoy',) + x for x in pool[:10]]; rnd.shuffle(allx)
key = {}; blind = []
for i, (g, e, t, k) in enumerate(allx):
    iid = f's{i:03d}'; key[iid] = {'group': g, 'en': e, 'tr': t, 'card': k}; blind.append({'id': iid, 'en': e, 'tr': t})
P = R + f'audit_work/audit-{iso}{seed}sense/'; os.makedirs(P, exist_ok=True)
json.dump(blind, open(P + f'{iso}-seed{seed}-blind.json', 'w'), ensure_ascii=False, indent=1)
json.dump({'seed': seed, 'builder': 'sense/sense_mini_build.py', 'key': key}, open(R + f'{iso}-seed{seed}-sense-key.json', 'w'), ensure_ascii=False, indent=0)
print(iso, seed, len(allx), collections.Counter(g for g, *_ in allx))
