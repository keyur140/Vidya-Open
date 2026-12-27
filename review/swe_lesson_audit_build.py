# Swedish copy (27 Dec 2026): the clone /home/user/vidya-open and its 18 starter packs in packs/ (the translator's input).
# Course-aware harness (16 Dec 2026): like lesson_audit_build_ctx.py, but a word with course-only decisions ('<English>@<course>', D61)
# is shown once per variant, each with the context of the course where that variant is used. The ledger holds one text per
# English string (the last course processed), so the old builder could pair one course's text with another course's context.
# Usage (from vidya-open, after audit_sample <iso> <seed> --ready): lesson_audit_build_ctx2.py seed iso
import json,random,sys,glob
sys.path.insert(0,'/home/user/work/review'); import lesson_ctx
V='/home/user/vidya-open/'
STARTER=['arts','business','care','civics','computing','engineering','farming','geography','health','history','humanities','life','maths','money','science','services','society','teaching']
ALL=sorted(V+f'packs/{n}-en.json' for n in STARTER)
def build_for(files):
    orig=lesson_ctx.glob.glob; lesson_ctx.glob.glob=lambda p: files
    try: return lesson_ctx.build()
    finally: lesson_ctx.glob.glob=orig
CT=build_for(ALL)
seed=int(sys.argv[1]); iso=sys.argv[2]
S=json.load(open(f'runs/translate/audit/{iso}-release-sample-seed{seed}.json'))['sample']
L=json.load(open(f'runs/translate/ledger/{iso}.json'))['ledger']
R=json.load(open(f'vidya/mt_review/{iso}.json'))['items']
var={}                                              # English -> {course: text}
for k,v in R.items():
    if '@' in k and v.get('tr'):
        e,c=k.rsplit('@',1); var.setdefault(e,{})[c]=v['tr']
cache={}
def ctx_course(c):
    if c not in cache: cache[c]=build_for([V+f'packs/{c}-en.json'])
    return cache[c]
def ctx_plain(e):
    k=('plain',e)
    if k not in cache: cache[k]=build_for([f for f in ALL if f.split('/')[-1][:-8] not in var[e]])
    return cache[k]
def vnote(e,c): return (ctx_course(c) if c else ctx_plain(e)).get(e,'')
def which(e,t):                                     # which variant the ledger text is
    for c,x in var.get(e,{}).items():
        if x==t: return c
    return None
gated=[(e,v['text']) for e,v in sorted(L.items()) if v['method']=='reviewed-rewrite-gated' and v.get('ok') and v.get('text')]
items=[]; notes={}; extra=[]
for e,t in gated:
    items.append(('gated-all',e,e,t))
    if e in var: notes[(e,t)]=vnote(e,which(e,t))
for e,vs in sorted(var.items()):
    led=(L.get(e) or {}).get('text')
    cands=[(c,x) for c,x in sorted(vs.items())]+([(None,R[e]['tr'])] if e in R and R[e].get('tr') else [])
    for c,x in cands:
        if x==led: continue
        n=vnote(e,c)
        if not n: continue                          # this variant is not used anywhere
        k=f'{e}@{c}' if c else e
        items.append(('gated-variant',k,e,x)); notes[(e,x)]=n; extra.append((k,x))
for r,xs in S.items():
    if r=='reviewed-rewrite-gated': continue
    for x in xs:
        items.append((r,x['en'],x['en'],x['tr']))
        if x['en'] in var: notes[(x['en'],x['tr'])]=vnote(x['en'],which(x['en'],x['tr']))
rnd=random.Random(seed*100+2); rnd.shuffle(items)
key={}; parts={h:[] for h in 'abcd'}
for i,(g,k,e,t) in enumerate(items):
    h='abcd'[i%4]; iid=f'r{h}{i:04d}'; key[iid]={'group':g,'en':k,'tr':t}
    n=notes[(e,t)] if (e,t) in notes else lesson_ctx.note(CT,e)
    parts[h].append({'id':iid,'en':n+e,'tr':t})
P='/home/user/work/review/audit_work/'
for h,A in parts.items(): json.dump(A,open(P+f'{iso}-seed{seed}-{h}-blind.json','w'),ensure_ascii=False,indent=0)
json.dump({'seed':seed,'shuffle_seed':seed*100+2,'builder':'lesson_audit_build_ctx2.py (course-aware)','variants':extra,'key':key},open(f'/home/user/work/review/{iso}-seed{seed}-key.json','w'),ensure_ascii=False,indent=0)
print(len(items),{h:len(A) for h,A in parts.items()},{r:len(x) for r,x in S.items()},'gated',len(gated),'variants',extra)
