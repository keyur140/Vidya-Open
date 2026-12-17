# Build a blind release audit for ben: all gated sentences + release sample (30/route), split into 2 shuffled blind files.
# Usage: ben_audit_build.py seed   (run from vidya-open after audit_sample.py ben seed --ready)
import json,random,sys
seed=int(sys.argv[1]); iso='ben'
S=json.load(open(f'runs/translate/audit/{iso}-release-sample-seed{seed}.json'))['sample']
L=json.load(open(f'runs/translate/ledger/{iso}.json'))['ledger']
items=[]
gated=[(e,v['text']) for e,v in sorted(L.items()) if v['method']=='reviewed-rewrite-gated' and v.get('ok') and v.get('text')]
items+= [('gated-all',e,t) for e,t in gated]
for r,xs in S.items():
    if r=='reviewed-rewrite-gated': continue
    items+= [(r,x['en'],x['tr']) for x in xs]
rnd=random.Random(seed*100+2); rnd.shuffle(items)
key={};A=[];B=[]
for i,(g,e,t) in enumerate(items):
    h='a' if i%2==0 else 'b'; iid=f'b{h}{i:04d}'; key[iid]={'group':g,'en':e,'tr':t}
    (A if h=='a' else B).append({'id':iid,'en':e,'bn':t})
P='/tmp/claude-0/-home-user/ab720fdf-629c-5695-82e2-63b3c05e944f/scratchpad/'
json.dump(A,open(P+f'{iso}-seed{seed}-a-blind.json','w'),ensure_ascii=False,indent=0)
json.dump(B,open(P+f'{iso}-seed{seed}-b-blind.json','w'),ensure_ascii=False,indent=0)
json.dump({'seed':seed,'shuffle_seed':seed*100+2,'key':key},open(f'/home/user/work/review/{iso}-seed{seed}-key.json','w'),ensure_ascii=False,indent=0)
print(len(items),len(A),len(B),{r:len(x) for r,x in S.items()},'gated',len(gated))
