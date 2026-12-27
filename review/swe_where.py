# where.py file.json [start end]  -> context for each English string of a [[en,text]] list
import json,glob,re,sys
L=json.load(open(sys.argv[1])); a=int(sys.argv[2]) if len(sys.argv)>2 else 0; b=int(sys.argv[3]) if len(sys.argv)>3 else len(L)
packs=[(f.split('/')[-1][:-8],json.load(open(f))) for f in sorted(glob.glob('/home/user/vidya-open/app/packs/*-en.json'))]
def ctx(e):
    out=[]
    for c,d in packs:
        for sk in d['skills']:
            sid=sk['id']
            for g in sk.get('glossary',[]):
                if g['term']==e: out.append(f'{c}/{sid} GTERM def="{g["definition"]}"')
                if g['definition']==e: out.append(f'{c}/{sid} GDEF of "{g["term"]}"')
            v=sk.get('visual') or ''
            labs=re.findall(r'>([^<>]{1,60})</text>',v)
            if e in labs: out.append(f'{c}/{sid} SVG labels={labs}')
            for it in sk['items']:
                if it.get('answer')==e: out.append(f'{c}/{sid} ANS q="{it["prompt"][:70]}"')
                if e in (it.get('choices') or []): out.append(f'{c}/{sid} CHOICE q="{it["prompt"][:60]}"')
                if e in (it.get('alts') or []): out.append(f'{c}/{sid} ALT of "{it["answer"]}"')
                for k,w in (it.get('why') or {}).items():
                    if w==e: out.append(f'{c}/{sid} WHY for choice "{k}" q="{it["prompt"][:50]}"')
                if it.get('prompt')==e: out.append(f'{c}/{sid} PROMPT ans="{it.get("answer")}"')
            ex=sk.get('example') or {}
            if e in (ex.get('steps') or []) or e==ex.get('a') or e==ex.get('q'): out.append(f'{c}/{sid} EXAMPLE q="{ex.get("q")}" steps={ex.get("steps")} a="{ex.get("a")}"')
            if e in (sk.get('body') or []) or e in (sk.get('facts') or []): out.append(f'{c}/{sid} BODY/FACT')
            if e==sk.get('title'): out.append(f'{c}/{sid} TITLE')
            if e==sk.get('activity'): out.append(f'{c}/{sid} ACTIVITY')
    return out[:4]
import runpy; FA=runpy.run_path('/home/user/work/review/swe_fillans.py')['M']
for i,(e,t) in enumerate(L[a:b]):
    print(i,'|',e,'|',t,'||',(FA.get(e,'')+' ;; ' if e in FA else '')+' ;; '.join(ctx(e))[:300])
