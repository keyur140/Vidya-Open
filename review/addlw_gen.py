# add loanword stems (lower + Capitalised) to vidya/mt_terms/<iso>.json; usage: addlw_gen.py iso word...
import json,sys
iso=sys.argv[1]; f=f'vidya/mt_terms/{iso}.json'; d=json.load(open(f,encoding='utf-8'))
lw=d['loanwords']; s=set(lw)
for w in sys.argv[2:]:
    for x in {w, w[:-1] if len(w)>=5 else w}:
        for y in {x, x[:1].upper()+x[1:]}:
            if y not in s: lw.append(y); s.add(y)
open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1)); print(len(lw))
