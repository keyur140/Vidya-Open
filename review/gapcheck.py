# Gap-item check: for every 'Fill the gap' item, the translated answer (or an alt) must occur in the translated fact,
# as a whole word. Usage: gapcheck.py iso   (uses review store, then ledger)
import json,glob,re,sys
iso=sys.argv[1]; V='/home/user/work/vidya-open/'
S=json.load(open(V+f'vidya/mt_review/{iso}.json'))['items']
L=json.load(open(V+f'runs/translate/ledger/{iso}.json'))['ledger']
def T(s,course):
    for k in (f'{s}@{course}',s):
        if k in S: return S[k]['tr']
    x=L.get(s)
    return x.get('text') if isinstance(x,dict) else None
bad=[];tot=0
for f in sorted(glob.glob(V+'app/packs/*-en.json')):
    d=json.load(open(f)); course=d['id'] if 'id' in d else f.split('/')[-1][:-8]
    for sk in d['skills']:
        for it in sk['items']:
            if 'fact' in it and it.get('type')=='text' and not it.get('glossary'):
                tot+=1
                fe=sk['facts'][it['fact']]; ft=T(fe,course)
                if not ft: bad.append(('nofact',course,sk['id'],fe,None,it['answer'])); continue
                ok=None
                for cand in [it['answer']]+list(it.get('alts') or []):
                    ct=T(cand,course)
                    if not ct: continue
                    m=re.search(re.escape(ct.rstrip('.')),ft,flags=re.I)
                    if m:
                        a,b=m.start(),m.end()
                        inword=(a>0 and ft[a-1].isalpha()) or (b<len(ft) and ft[b].isalpha())
                        ok=('inword' if inword else 'ok',ct); break
                if not ok or ok[0]!='ok':
                    bad.append((ok[0] if ok else 'missing',course,sk['id'],fe,ft,it['answer']+' -> '+str(T(it['answer'],course))))
print(tot,'gap items,',len(bad),'problems')
for b in bad: print(' | '.join(str(x) for x in b))
