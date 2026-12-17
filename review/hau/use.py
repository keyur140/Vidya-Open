# usage: use.py word ...  -> where a standalone string is used in the English packs (term/answer/choices/labels)
import glob,json,sys
ws=sys.argv[1:]; seen=set()
for f in sorted(glob.glob('/home/user/work/vidya-open/app/packs/*-en.json')):
    p=json.load(open(f,encoding='utf-8')); c=f.split('/')[-1][:-8]
    def find(o):
        if isinstance(o,dict):
            for k,v in o.items():
                hit=[x for x in v if isinstance(x,str) and x in ws] if isinstance(v,list) else ([v] if isinstance(v,str) and v in ws else [])
                for x in hit:
                    if (x,c) not in seen:
                        seen.add((x,c)); print(f"{x} @{c} | {k} | "+json.dumps({kk:vv for kk,vv in o.items() if isinstance(vv,(str,list)) and kk in("prompt","answer","alts","choices","term","definition")},ensure_ascii=False)[:260])
                find(v)
        elif isinstance(o,list):
            for v in o: find(v)
    find(p)
print("missing",[w for w in ws if w not in {s[0] for s in seen}])
