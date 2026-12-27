# throwaway: whole-pack quiz check + word-sense listing for Standard Malay, gate opened in memory only (no files written except the report)
import sys, json, re, collections
sys.path.insert(0, '/home/user/vidya-open')
from vidya import translate as TR
from scripts.languages.translate_starter import STARTER
TR.gated_release_ok = lambda iso, s=None, text=None: True
eng = TR.Engine('zsm_Latn'); pt = TR.PackTranslator(eng, True); lang = TR.LANGS['zsm_Latn']
L = re.compile(r"[A-Za-zÀ-ÿ'’-]")
rep = collections.defaultdict(list); uses = collections.defaultdict(set)
def stem(w): w = w.lower(); return w[:max(4, len(w) - 2)] if len(w) > 4 else w
for n in STARTER:
    pack = json.load(open(f'/home/user/vidya-open/packs/{n}-en.json'))
    out, stats = TR.translate_pack(pack, pt, lang)
    for s, so in zip(pack['skills'], out['skills']):
        if so.get('translation', {}).get('status') != 'machine-ok': rep['FALLBACK'].append(f"{n}/{s['id']}"); continue
        for g, gt in zip(s.get('glossary') or [], so.get('glossary') or []):
            uses[g['term']].add(n)
            flag = ''
            for w in re.findall(r"\w+", gt['term']):
                if len(w) >= 4 and stem(w) in gt['definition'].lower(): flag = 'GIVEAWAY'
            rep['CARD'].append(f"{flag:8}| {n}/{s['id']} | {g['term']} = {g['definition']} || {gt['term']} = {gt['definition']}")
        kept = {i['id']: i for i in so['items']}
        for it in s['items']:
            if it['id'] not in kept: rep['DROP'].append(f"{n}/{it['id']} | {it['prompt'][:90]} | {it.get('answer')}"); continue
            k = kept[it['id']]
            if isinstance(it.get('answer'), str) and not re.fullmatch(r"[-−\d.,/ ]+", it['answer']): uses[it['answer']].add(n)
            for c in it.get('choices') or []: uses[c].add(n)
            if 'fact' in it and it['type'] == 'text' and not it.get('glossary'):
                p = k['prompt']; i = p.find('_____'); a = p[i-1:i] if i > 0 else ''; b = p[i+5:i+6]
                split = bool(L.match(a or ' ')) or bool(L.match(b or ' '))
                rep['GAP'].append(f"{'SPLIT' if split else '':6}| {n}/{it['id']} | {k['prompt']} | ans={k['answer']}")
            elif it['type'] == 'choice':
                ans = str(k['answer']); flag = 'ANS-IN-Q' if len(ans) >= 4 and ans.lower() in k['prompt'].lower() else ''
                rep['MCQ'].append(f"{flag:8}| {n}/{it['id']} | {k['prompt']} | {k.get('choices')} | ans={ans}")
            elif it['type'] == 'text':
                rep['TEXT'].append(f"| {n}/{it['id']} | {k['prompt']} | ans={k['answer']} alts={k.get('alts')}")
for e, cs in sorted(uses.items()):
    if len(cs) > 1:
        rep['MULTI'].append(f"{e} | courses {sorted(cs)} | T={pt.T(e)} | " + " ".join(f"{c}:{pt.R.get(e + '@' + c, {}).get('tr') if hasattr(pt,'R') else ''}" for c in sorted(cs)))
o = open('/home/user/work/gapnotes/zsm_quizcheck.txt', 'w')
for k in ('FALLBACK', 'DROP', 'GAP', 'MCQ', 'TEXT', 'CARD', 'MULTI'):
    o.write(f"=== {k} {len(rep[k])}\n" + "\n".join(rep[k]) + "\n")
print({k: len(v) for k, v in rep.items()})
print('split', sum(1 for x in rep['GAP'] if x.startswith('SPLIT')), 'giveaway', sum(1 for x in rep['CARD'] if x.startswith('GIVEAWAY')), 'ans-in-q', sum(1 for x in rep['MCQ'] if x.startswith('ANS-IN-Q')))
