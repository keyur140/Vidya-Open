# Which fill-gap items were dropped from the built packs (packs/<course>-<iso>.json) of the last pass, and why.
import json,glob,sys,re
iso=sys.argv[1]; V='/home/user/work/vidya-open/'
tot=kept=0; drops=[]; inword=[]
for f in sorted(glob.glob(V+'app/packs/*-en.json')):
    fs=V+'packs/'+f.split('/')[-1].replace('-en.json',f'-{iso}.json')
    try: ds=json.load(open(fs))
    except Exception: continue
    d=json.load(open(f)); sks={s['id']:s for s in ds['skills']}
    for sk in d['skills']:
        its={it['id']:it for it in sks.get(sk['id'],{}).get('items',[])}
        sfacts=sks.get(sk['id'],{}).get('facts',[])
        for it in sk['items']:
            if 'fact' in it and it.get('type')=='text' and not it.get('glossary'):
                tot+=1
                if it['id'] in its:
                    kept+=1; p=its[it['id']]['prompt']
                    if re.search(r'\w_____|_____\w',p): inword.append((sk['id'],p,its[it['id']]['answer']))
                else: drops.append((f.split('/')[-1][:-8],sk['id'],sk['facts'][it['fact']][:90],sfacts[it['fact']][:100] if it['fact']<len(sfacts) else None,it['answer']))
print(tot,'gap items,',kept,'kept,',len(drops),'dropped,',len(inword),'in-word')
for x in drops: print('DROP',' | '.join(map(str,x)))
for x in inword: print('INWORD',' | '.join(map(str,x)))
