# Full blind UI audit for amh: held + every shown string (not 'name'), shuffled with seed*101, split into 4 files.
import json,random,sys
seed=int(sys.argv[1]); iso='amh'
U=json.load(open('vidya-open/app/data/ui/amh.json'))
G=json.load(open('vidya-open/runs/ui_translate/review_gated_amh.json'))
CTX={'Saving':'[interface: page title while lessons are being saved for offline use] '}  # context for a one-word string that is ambiguous out of context (added after 402/403 graders split both ways)
items=[('held',x['en'],x['tr']) for x in G]
items+=[(U['source_of'][e],e,t) for e,t in sorted(U['strings'].items()) if U['source_of'][e]!='name']
rnd=random.Random(seed*101); rnd.shuffle(items)
key={};blind=[]
for i,(g,e,t) in enumerate(items):
    iid=f'am{i:04d}'; key[iid]={'en':e,'group':g,'tr':t}; blind.append({'id':iid,'en':CTX.get(e,'[interface] ')+e,'tr':t})
P=f'/tmp/claude-0/-home-user/ab720fdf-629c-5695-82e2-63b3c05e944f/scratchpad/audit-amh{seed}ui/'
import os; os.makedirs(P,exist_ok=True)
json.dump(blind,open(P+f'amh-seed{seed}-ui-blind.json','w'),ensure_ascii=False,indent=1)
for j,h in enumerate('abcd'): json.dump(blind[j::4],open(P+f'amh-seed{seed}-ui-{h}-blind.json','w'),ensure_ascii=False,indent=1)
json.dump({'seed':seed,'shuffle_seed':seed*101,'key':key},open(f'review/amh-seed{seed}-ui-key.json','w'),ensure_ascii=False,indent=0)
from collections import Counter; print(len(items),Counter(g for g,_,_ in items))
