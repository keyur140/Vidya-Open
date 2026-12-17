# leakcheck.py iso -> glossary definitions whose translation contains the translated term (gives the answer away in
# "Which word means: <def>" quizzes). Uses the pass ledger (runs/translate/ledger/<iso>.json) and app/packs/*-en.json.
import json,glob,sys,re,unicodedata
iso=sys.argv[1]; V='/home/user/work/vidya-open/'
L=json.load(open(V+f'runs/translate/ledger/{iso}.json'))['ledger']
R=json.load(open(V+f'vidya/mt_review/{iso}.json'))['items']
def T(s,c):
    r=R.get(f'{s}@{c}') or R.get(s)
    if r and r.get('tr'): return r['tr']
    v=L.get(s); return v.get('text') if v else None
def norm(x): return ''.join(ch for ch in unicodedata.normalize('NFD',x.lower()) if unicodedata.category(ch)!='Mn')
def words(x): return [w for w in re.findall(r'\w+',norm(x)) if len(w)>=3]
STOP=set('del los las una uno para por con que sus como mas muy sin sobre entre este esta esto the and'.split())
hits=0
for f in sorted(glob.glob(V+'app/packs/*-en.json')):
    c=f.split('/')[-1][:-8]; d=json.load(open(f))
    for sk in d['skills']:
        for g in sk.get('glossary',[]):
            t,df=g['term'],g['definition']
            if re.search(r'\b'+re.escape(t.lower())+r'\b',df.lower()): continue   # leak already in the English source
            tt,td=T(t,c),T(df,c)
            if not tt or not td: continue
            dw=set(words(td)); 
            for w in words(tt):
                if w in STOP: continue
                stem=w[:5] if len(w)>=6 else w
                if any(x==w or (len(w)>=6 and x.startswith(stem)) for x in dw):
                    hits+=1; print(f'{c}/{sk["id"]} | {t} = {tt} | {df} = {td} | word: {w}'); break
print(hits,'possible leaks')
