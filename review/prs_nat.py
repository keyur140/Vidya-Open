# move wrongly auto-added words from loanwords to native_words: prs_nat.py word...
import json,sys
p='/home/user/work/vidya-open/vidya/mt_terms/prs.json'
d=json.load(open(p,encoding='utf-8'))
for w in sys.argv[1:]:
    d['loanwords']=[x for x in d['loanwords'] if x!=w and not (len(x)>=len(w)-1 and w.startswith(x) and x!=w and len(w)-len(x)==1 and x in d['loanwords'] and False)]
    if w not in d['native_words']: d['native_words'].append(w)
json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(d['loanwords']),d['native_words'])
