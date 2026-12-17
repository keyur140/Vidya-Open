# lookup store translations: hau_t.py word1 word2 ... (exact key, case-insensitive; also a/an/the prefix)
import json,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/hau.json'))['items']
low={}
for k,v in s.items(): low.setdefault(k.lower(),[]).append((k,v.get('tr')))
for w in sys.argv[1:]:
    r=[]
    for p in ['','a ','an ','the ']:
        r+=low.get(p+w.lower(),[])
    print(w,'=>',r)
