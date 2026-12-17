# usage: ctx.py "label" ... -> lesson title/summary where the SVG label or string appears (English packs)
import glob,sys,json,re
packs=[json.load(open(f,encoding='utf-8')) for f in glob.glob('/home/user/work/vidya-open/app/packs/*-en.json')]
def lessons(o):
    if isinstance(o,dict):
        if 'title' in o and ('summary' in o or 'facts' in o): yield o
        for v in o.values(): yield from lessons(v)
    elif isinstance(o,list):
        for v in o: yield from lessons(v)
for w in sys.argv[1:]:
    found=False
    for p in packs:
        for l in lessons(p):
            s=json.dumps(l,ensure_ascii=False)
            if '>'+w+'<' in s or '"'+w+'"' in s:
                labels=re.findall(r'>([^<>]{1,40})</text>',s)
                print(f"[{w}] {l.get('title')} | {str(l.get('summary'))[:90]} | labels: {labels[:12]}"); found=True; break
        if found: break
    if not found: print(f"[{w}] --")
