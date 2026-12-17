# Shape checks over the Portuguese store: objectives as infinitives, word-card case, end punctuation.
import json, glob, re
V='/home/user/work/vidya-open/'
st=json.load(open(V+'vidya/mt_review/hau.json'))['items']
def T(en, course=None):
    if course and f'{en}@{course}' in st: return st[f'{en}@{course}']['tr']
    return st.get(en,{}).get('tr')
objs=set(); terms=set()
for f in glob.glob(V+'app/packs/*-en.json'):
    d=json.load(open(f))
    for s in d['skills']:
        for o in s.get('objectives') or []: objs.add(o)
        for g in s.get('glossary') or []: terms.add(g['term'])
print('== objectives not starting with an infinitive')
for o in sorted(objs):
    t=T(o)
    if t is None: continue
    w=t.split()[0].strip(',.')
    if not re.search(r'(ar|er|ir|or|ôr|ar-se|er-se|ir-se|á-l[oa]s?|ê-l[oa]s?|i-l[oa]s?)$', w): print('  ',o,'|',t)
print('== end punctuation mismatch')
n=0
for k,v in st.items():
    en=k.partition('@')[0]; tr=v.get('tr') or ''
    if not en or not tr: continue
    ee=en.rstrip()[-1]; te=tr.rstrip()[-1]
    if (ee in '.!?:') != (te in '.!?:') or (ee=='.' and te not in '.!?…'):
        if ee=='?' and te=='?': continue
        n+=1
        if n<=60: print('  ',repr(en[:80]),'|',repr(tr[:80]))
print('  total',n)
print('== lowercase English word card with capitalised Portuguese')
for k,v in st.items():
    en=k.partition('@')[0]; tr=v.get('tr') or ''
    if en and en[0].islower() and tr and tr[0].isupper() and len(en.split())<=4:
        print('  ',repr(en),'|',repr(tr))
print('== capitalised English short label with lowercase Portuguese')
for k,v in st.items():
    en=k.partition('@')[0]; tr=v.get('tr') or ''
    if en and en[0].isupper() and tr and tr[0].islower() and len(en.split())<=4:
        print('  ',repr(en),'|',repr(tr))
