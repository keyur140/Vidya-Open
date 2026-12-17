# add native words (Urdu etc.) to vidya/mt_terms/<iso>.json native_words; usage (from vidya-open): addnw.py iso word...
import json,sys
iso=sys.argv[1]; f=f'vidya/mt_terms/{iso}.json'; d=json.load(open(f,encoding='utf-8'))
s=set(d['native_words'])
for w in sys.argv[2:]:
    if w not in s: d['native_words'].append(w); s.add(w)
open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=1)); print(len(d['native_words']))
