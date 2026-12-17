# usage: lk.py word ... [-n 3]  -> shortest reviewed store entries whose English matches \bword
import json,re,sys
ST=json.load(open("/home/user/work/vidya-open/vidya/mt_review/hau.json",encoding="utf-8"))["items"]
items=sorted(ST.items(),key=lambda kv:len(kv[0]))
N=3
args=sys.argv[1:]
if "-n" in args:
    i=args.index("-n"); N=int(args[i+1]); del args[i:i+2]
for w in args:
    rx=re.compile(r"\b"+w,re.I); n=0
    for k,v in items:
        if rx.search(k):
            print(f"{w} | {k} | {v['tr']}"); n+=1
            if n>=N: break
    if not n: print(f"{w} | --")
