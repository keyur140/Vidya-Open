# add Arabic native words (false translit hits) to vidya/mt_terms/arb.json; usage: arb_native.py word...
import json,sys
f='/home/user/work/vidya-open/vidya/mt_terms/arb.json';d=json.load(open(f))
for w in sys.argv[1:]:
    for x in {w,'ال'+w,'و'+w,'ب'+w}:
        if x not in d['native_words']: d['native_words'].append(x)
json.dump(d,open(f,'w'),ensure_ascii=False,indent=1);print(len(d['native_words']))
