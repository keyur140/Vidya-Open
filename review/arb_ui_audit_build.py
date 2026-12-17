# Full blind UI audit for arb: held + every shown string (not 'name') + the latest lesson fixes (gated) + changed unit patterns.
# shuffled with seed*101, split into 4 files.  Usage: arb_ui_audit_build.py seed
import json,random,sys,os
seed=int(sys.argv[1]); iso='arb'
V='/home/user/work/vidya-open/'
U=json.load(open(V+'app/data/ui/arb.json'))
G=json.load(open(V+'runs/ui_translate/review_gated_arb.json'))
items=[('held',x['en'],x['tr']) for x in G]
items+=[(U['source_of'][e],e,t) for e,t in sorted(U['strings'].items()) if U['source_of'][e]!='name']
items=[(g,'[interface] '+e,t) for g,e,t in items]
led=json.load(open(V+'runs/translate/ledger/arb.json'))['ledger']
for en,v in sorted(led.items()):
    if v.get('ok') and not v.get('ready') and v['method']=='reviewed-rewrite-gated': items.append(('lesson-gated-new',en,v['text']))
unit=[(en,v['text']) for en,v in sorted(led.items()) if v.get('method')=='code-built' and any(u in v['text'] for u in (' km؟',' kg؟',' m؟'))]
items+=[('lesson-code-units',en,t) for en,t in unit[:6]]
CTX={'Screen':'[lesson diagram label, water-treatment steps: Screen → Filter → Disinfect] '}  # context for a one-word label (added before grading 512, after 502/511 graders read it two ways)
items=[(g,CTX.get(e,'')+e,t) for g,e,t in items]
rnd=random.Random(seed*101); rnd.shuffle(items)
key={};blind=[]
for i,(g,e,t) in enumerate(items):
    iid=f'ar{i:04d}'; key[iid]={'en':e,'group':g,'tr':t}; blind.append({'id':iid,'en':e,'ar':t})
P=f'/tmp/claude-0/-home-user/ab720fdf-629c-5695-82e2-63b3c05e944f/scratchpad/audit-arb{seed}ui/'
os.makedirs(P,exist_ok=True)
for j,h in enumerate('abcd'): json.dump(blind[j::4],open(P+f'arb-seed{seed}-ui-{h}-blind.json','w'),ensure_ascii=False,indent=1)
json.dump({'seed':seed,'shuffle_seed':seed*101,'key':key},open(f'/home/user/work/review/arb-seed{seed}-ui-key.json','w'),ensure_ascii=False,indent=0)
from collections import Counter; print(len(items),Counter(g for g,_,_ in items))
