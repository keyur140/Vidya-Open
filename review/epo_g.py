import json,re,sys
S=json.load(open('/home/user/vidya-open/vidya/mt_review/epo.json'))['items']
for p in sys.argv[1:]:
    print('#',p); k=0
    for en,v in S.items():
        if re.search(p,en,re.I) and len(en)<110:
            print('  ',en[:100],'|',v['tr'][:100]); k+=1
            if k>=3: break
