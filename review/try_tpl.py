import sys, json
sys.path.insert(0, '/home/user/work/vidya-open')
from vidya.translate import Engine, PackTranslator
pt = PackTranslator(Engine('amh_Ethi'), True)
pt.subject = 'maths'
pairs = json.load(open(sys.argv[1], encoding='utf-8'))
for (en, tr), r in zip(pairs, pt._check_draft([tuple(p) for p in pairs])):
    print(r['ok'], {k: r.get(k) for k in ('t1','t2','pure','bi','chrf','back') if k in r}, '|', tr)
