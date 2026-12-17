# French mini audit: every changed/held text since audits 641 (lesson) and 642 (UI), plus decoys. Usage: fra_mini_build.py seed
import json, random, sys, os, re
seed=int(sys.argv[1]); iso='fra'; V='/home/user/work/vidya-open/'; R='/home/user/work/review/'
U=json.load(open(V+'app/data/ui/fra.json')); src=U['source_of']
G=json.load(open(V+'runs/ui_translate/review_gated_fra.json'))
fix642=json.load(open(R+'decisions/fra_ui_fix642.json')); fix642.update(json.load(open(R+'decisions/fra_ui_fix643.json')))
items=[]
# UI held (not yet graded as this exact text)
gate=json.load(open(V+'runs/ui_translate/audit/fra-gate.json'))['graded']
for x in G:
    if gate.get(x['en'])!=x['tr']: items.append(('ui-held','[interface] '+x['en'],x['tr']))
held_en={x['en'] for x in G}
# UI changed after audit 642 and shown now
for en in fix642:
    if en in U['strings'] and en not in held_en:
        items.append(('ui-changed','[interface] '+en,U['strings'][en]))
# lesson
L=json.load(open(V+'runs/translate/ledger/fra.json'))['ledger']
f641=json.load(open(R+'decisions/fra_fix641.json'))
ch=set(k.split('@')[0] for k in f641)|{'Habitats'}|set(json.load(open(R+'decisions/fra_fix643.json')))
for en in sorted(ch):
    v=L.get(en)
    if not v: print('not in ledger', en); continue
    g='lesson-gated-new' if v['method']=='reviewed-rewrite-gated' and not v['ready'] else 'lesson-changed'
    items.append((g,en,v['text']))
# feed@farming: the farming text is the store text
st=json.load(open(V+'vidya/mt_review/fra.json')); st=st.get('items',st)
items.append(('lesson-changed','[farming lesson] feed',st['feed@farming']['tr']))
# TIM frame (template changed after 641) and patterns changed after 641
tim=[(k,v['text']) for k,v in L.items() if k.startswith('That is the meaning of') and v.get('ready')]
rnd=random.Random(seed); rnd.shuffle(tim)
for en,t in tim[:6]: items.append(('lesson-changed',en,t))
for pre in ('How many ones are in','How many tens are in','A trial succeeds with probability'):
    ex=[(k,v['text']) for k,v in L.items() if k.startswith(pre)][:2]
    for en,t in ex: items.append(('lesson-changed',en,t))
# decoys: graded ok in 641 / 642 and unchanged
k641=json.load(open(R+'fra-seed641-key.json'))['key']
ok641=set()
for h in 'abcd':
    for gr in json.load(open(R+f'audit_work/fra-seed641-{h}-grades.json'))['grades']:
        if gr['grade']=='ok': ok641.add(gr['id'])
dl=[(k641[i]['en'],k641[i]['tr']) for i in sorted(ok641) if k641[i]['en'] in L and L[k641[i]['en']]['text']==k641[i]['tr']]
rnd.shuffle(dl); items+= [('decoy-lesson',e,t) for e,t in dl[:10]]
k642=json.load(open(R+'fra-seed642-ui-key.json'))['key']
ok642=set()
for h in 'abcd':
    for gr in json.load(open(R+f'audit_work/audit-fra642ui/fra-seed642-ui-{h}-grades.json'))['grades']:
        if gr['grade']=='ok': ok642.add(gr['id'])
du=[]
for i in sorted(ok642):
    e=re.sub(r'^\[interface\] (\[[^\]]*\] )?','',k642[i]['en'])
    if U['strings'].get(e)==k642[i]['tr'] and e not in fix642: du.append(('[interface] '+e,k642[i]['tr']))
rnd.shuffle(du); items+=[('decoy-ui',e,t) for e,t in du[:10]]
rnd.shuffle(items)
import runpy
CTX=runpy.run_path(R+'fra_ui_ctx.py')['CTX']
CODE='[computing lesson, a word inside a Python code diagram: for i in range(4): move_forward() turn_right(); code is shown exactly as written] '
CTXL={'in':CODE,'for':CODE,'print':CODE,'move_forward()':CODE,'turn_right()':CODE,
 'Report':'[diagram label, how news is made: Gather facts → Check → Report] '}
def withctx(e):
    if e.startswith('[interface] '):
        b=e[len('[interface] '):]
        return '[interface] '+CTX.get(b,'')+b
    return CTXL.get(e,'')+e
key={}; blind=[]
for i,(g,e,t) in enumerate(items):
    iid=f'fm{i:03d}'; key[iid]={'en':e,'tr':t,'group':g}; blind.append({'id':iid,'en':withctx(e),'ur':t})
P=R+f'audit_work/audit-fra{seed}mini/'; os.makedirs(P,exist_ok=True)
json.dump(blind,open(P+f'fra-seed{seed}-blind.json','w'),ensure_ascii=False,indent=1)
json.dump({'seed':seed,'shuffle_seed':seed,'key':key},open(R+f'fra-seed{seed}-mini-key.json','w'),ensure_ascii=False,indent=0)
from collections import Counter; print(len(items),Counter(g for g,_,_ in items))
