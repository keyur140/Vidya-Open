# por/refs.py A|B chunk i,j,k -> full store fact for gap prompts in a leftover chunk
import json,re,sys
L,ch=sys.argv[1],int(sys.argv[2]); idx=[int(x) for x in sys.argv[3].split(',')]
lf=f"/home/user/work/review/ind_{'unreadyA' if L=='A' else 'failedB'}_p6.json"
todo=json.load(open(lf))[ch*100:(ch+1)*100]
ST=json.load(open('/home/user/work/vidya-open/vidya/mt_review/ind.json'))['items']
for i in idx:
    e=todo[i][0]
    rx=re.compile("^" + re.escape(e).replace("_____", "(.{1,40}?)").replace("\\ an\\ ", " an? ").replace("\\ a\\ ", " an? ") + "$", re.I)
    hit=None
    for k,v in ST.items():
        m=rx.match(k)
        if m: hit=(m.group(1),v['tr']); break
    print(i,'|',e,'|',hit)
