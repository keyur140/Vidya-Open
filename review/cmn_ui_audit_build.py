# Full blind UI audit for cmn: held + every shown string (not name), interface only.
# shuffled with seed*101, split into 4 files.  Usage: hin_ui_audit_build.py seed (interface only; lesson items go to the lesson audit)
import json,random,sys,os
seed=int(sys.argv[1]); iso='cmn'
V='/home/user/work/vidya-open/'
U=json.load(open(V+'app/data/ui/cmn.json'))
G=json.load(open(V+'runs/ui_translate/review_gated_cmn.json'))
items=[('held',x['en'],x['tr']) for x in G]
items+=[(U['source_of'][e],e,t) for e,t in sorted(U['strings'].items()) if U['source_of'][e]!='name']
CTX={'Screen':'[lesson diagram label, water-treatment steps: Screen → Filter → Disinfect] ',
 'Spread':'[statistics topic name: how spread out data are] ',
 'Placement':'[name of a placement quiz that finds the learner\'s starting level] ',
 '😀 Close':'[self-rating button after recalling an answer: Close / Partly / Again] ',
 'Tab':'[keyboard key name] ',
 'Year {0}':'[school year in England, e.g. Year 7] ',
 'on {0}.':'[end of certificate line: ...with a score of 85% on <date>.] ',
 'passed the':'[certificate fragments shown in order: <name> / passed the / <level> / level test in / <subject> / with a score of / <score>] ',
 'level test in':'[certificate fragment, see: passed the <level> level test in <subject>] ',
 'with a score of':'[certificate fragment, followed by the score in %] ',
 'the a an and or of to in on for is are was were be it its this that with as by at from can will which what how why when not do does has have they their there than you your we our':'[search stop-word list: very common words to ignore in search; translate as a list of common words of the language, not word for word] ',
 'Light':'[one string used both as the light colour theme button and as the physics topic name] ',
 'Escape':'[keyboard key name] ',
 'divided by':'[spoken form of the ÷ sign for text-to-speech] '}
items=[(g,'[interface] '+CTX.get(e,'')+e,t) for g,e,t in items]
rnd=random.Random(seed*101); rnd.shuffle(items)
key={};blind=[]
for i,(g,e,t) in enumerate(items):
    iid=f'ur{i:04d}'; key[iid]={'en':e,'group':g,'tr':t}; blind.append({'id':iid,'en':e,'ur':t})
P=f'/home/user/work/review/audit_work/audit-cmn{seed}ui/'
os.makedirs(P,exist_ok=True)
for j,h in enumerate('abcd'): json.dump(blind[j::4],open(P+f'cmn-seed{seed}-ui-{h}-blind.json','w'),ensure_ascii=False,indent=1)
json.dump({'seed':seed,'shuffle_seed':seed*101,'key':key},open(f'/home/user/work/review/cmn-seed{seed}-ui-key.json','w'),ensure_ascii=False,indent=0)
from collections import Counter; print(len(items),Counter(g for g,_,_ in items))
