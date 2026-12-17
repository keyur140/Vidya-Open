import json,sys
p='/home/user/work/vidya-open/vidya/mt_terms/hau.json'
t=json.load(open(p))
ss=t['same_spelling']
for w in sys.argv[1:]:
    if w not in ss: ss.append(w)
json.dump(t,open(p,'w'),ensure_ascii=False,indent=1)
print(len(ss))
