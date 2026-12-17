# usage: pbt_g.py word [word...]  -> up to 2 store items containing each English word
import json,sys,re
S=json.load(open('/home/user/work/vidya-open/vidya/mt_review/pbt.json',encoding='utf-8'))['items']
for w in sys.argv[1:]:
    rx=re.compile(r'\b'+re.escape(w)+r'\b',re.I); n=0
    for k in sorted(S,key=len):
        if rx.search(k):
            print(f"[{w}] {k} => {S[k]['tr']}"); n+=1
            if n>=2: break
    if n==0: print(f"[{w}] --")
