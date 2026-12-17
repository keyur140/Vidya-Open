# Harness (with context notes, lesson_ctx.py): blind lesson release audit for any iso: all gated sentences + release sample (30/route), split into 4 shuffled blind files.
# Usage: arb_audit_build.py seed   (run from vidya-open after audit_sample arb seed --ready)
import json,random,sys
sys.path.insert(0,'/home/user/work/review'); import lesson_ctx; CT=lesson_ctx.build()
seed=int(sys.argv[1]); iso=sys.argv[2] if len(sys.argv)>2 else 'arb'
S=json.load(open(f'runs/translate/audit/{iso}-release-sample-seed{seed}.json'))['sample']
L=json.load(open(f'runs/translate/ledger/{iso}.json'))['ledger']
gated=[(e,v['text']) for e,v in sorted(L.items()) if v['method']=='reviewed-rewrite-gated' and v.get('ok') and v.get('text')]
items=[('gated-all',e,t) for e,t in gated]
for r,xs in S.items():
    if r=='reviewed-rewrite-gated': continue
    items+=[(r,x['en'],x['tr']) for x in xs]
rnd=random.Random(seed*100+2); rnd.shuffle(items)
key={}; parts={h:[] for h in 'abcd'}
for i,(g,e,t) in enumerate(items):
    h='abcd'[i%4]; iid=f'r{h}{i:04d}'; key[iid]={'group':g,'en':e,'tr':t}; parts[h].append({'id':iid,'en':lesson_ctx.note(CT,e)+e,'tr':t})
P='/home/user/work/review/audit_work/'
for h,A in parts.items(): json.dump(A,open(P+f'{iso}-seed{seed}-{h}-blind.json','w'),ensure_ascii=False,indent=0)
json.dump({'seed':seed,'shuffle_seed':seed*100+2,'key':key},open(f'/home/user/work/review/{iso}-seed{seed}-key.json','w'),ensure_ascii=False,indent=0)
print(len(items),{h:len(A) for h,A in parts.items()},{r:len(x) for r,x in S.items()},'gated',len(gated))
