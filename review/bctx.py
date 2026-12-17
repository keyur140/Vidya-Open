# usage: python3 bctx.py /tmp/claude-0/next.txt  -> marks objectives / gap answers / glossary terms for the batch strings
import json,glob,sys,re
lines=[l.rstrip('\n') for l in open(sys.argv[1]) if re.match(r'^\d+ \| ',l)]
ens={}
for l in lines:
    i,en,_=l.split(' | ',2); ens[en]=int(i)
role={}
def add(s,r):
    if s in ens: role.setdefault(s,set()).add(r)
for f in glob.glob('/home/user/work/vidya-open/app/packs/*-en.json'):
    d=json.load(open(f)); add(d.get('title',''),'COURSE')
    for sk in d.get('skills',[]):
        for o in sk.get('objectives',[]): add(o,'OBJ')
        for k in ('activity','parent_tip','summary','story','easy','deep','title'): 
            if isinstance(sk.get(k),str): add(sk[k],k.upper())
        for g in sk.get('glossary',[]): add(g['term'],'GTERM'); add(g['definition'],'GDEF')
        for x in sk.get('body',[]): add(x,'BODY')
        for x in sk.get('facts',[]): add(x,'FACT')
        ex=sk.get('example') or {}
        add(ex.get('q'),'EXQ'); add(ex.get('a'),'EXA')
        for x in ex.get('steps') or []: add(x,'STEP')
        for m in sk.get('mistakes') or []: add(m['mistake'],'MISTAKE'); add(m['fix'],'FIX')
        for it in sk['items']:
            p=it.get('prompt','')
            if p.startswith('Fill the gap: ') and isinstance(it.get('answer'),str):
                add(it['answer'],'GAPANS<'+p[14:60]+'>')
            elif isinstance(it.get('answer'),str): add(it['answer'],'ANS')
            for c in it.get('choices') or []: 
                if isinstance(c,str): add(c,'CHOICE')
            add(it.get('hint'),'HINT')
            if not p.startswith('Fill the gap: '): add(p,'PROMPT')
for en,i in sorted(ens.items(),key=lambda x:x[1]):
    r=role.get(en)
    if r and (r & {'OBJ','COURSE'} or any(x.startswith('GAPANS') for x in r)):
        print(i, en[:50], '::', ' '.join(sorted(r))[:150])
