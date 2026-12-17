# ind_uishow.py N [size] -> chunk N of app/data/ui/ind.json sorted by English, with source tag (m=model g=word list a=AI draft E=kept English) and the final Spanish as a reference
import json,sys
N=int(sys.argv[1]); size=int(sys.argv[2]) if len(sys.argv)>2 else 100
u=json.load(open('/home/user/work/vidya-open/app/data/ui/ind.json'))
fr=json.load(open('/home/user/work/vidya-open/app/data/ui/spa.json'))['strings']
items=sorted(u['strings'].items()); so=u['source_of']
import runpy
CTX=runpy.run_path('/home/user/work/review/spa_ui_ctx.py')['CTX']
T={'model':'m','glossary':'g','ai-draft':'a','english':'E'}
for i,(k,v) in enumerate(items[N*size:(N+1)*size]):
    s=so.get(k,'?'); t=T.get(s,s[:2])
    if v==k and s!='glossary': t='E'
    print(f'{i}|{t}| {CTX.get(k,"")}{k} | {v}  [ES: {fr.get(k,"-")}]')
