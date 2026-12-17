import json,sys
f='vidya/mt_terms/amh.json'; d=json.load(open(f,encoding='utf-8'))
lw=d['loanwords']; s=set(lw)
for w in sys.argv[1:]:
    for x in {w, w[:-1] if len(w)>=4 else w}:
        for p in ['','የ','ከ','በ','ለ']:
            if p+x not in s: lw.append(p+x); s.add(p+x)
open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1)); print(len(lw))
