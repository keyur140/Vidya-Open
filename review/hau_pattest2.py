# Generic test of candidate Hausa pattern templates on the SAME first-5 examples the last pass used (runs/engine/patterns/hau.json).
# Usage (from vidya-open, no pass running): python3 ../review/hau_pattest2.py cands.json   (cands = {pattern id: template})
import json, sys, re
sys.path.insert(0, '.')
from vidya.translate import Engine, PackTranslator
from vidya.engine.patterns import Patterns
pt = PackTranslator(Engine('hau_Latn'), True)
log = json.load(open('runs/engine/patterns/hau.json'))['patterns']
C = json.load(open(sys.argv[1]))
P = Patterns('hau')
for pid, tpl in C.items():
    P.tr[pid] = tpl
    for course, cr in log.get(pid, {}).get('by_course', {}).items():
        pt.subject = course
        pairs = []
        for e in cr['examples']:
            m = P.match(e[0])
            if not m or m[0] != pid: print('  NO MATCH', pid, e[0]); continue
            pairs.append((e[0], P.render(*m)))
        out = pt._check_draft(pairs)
        print(pid, '|', course, '|', [bool(o['ok']) for o in out], '|', pairs[0][1], flush=True)
        for (en, tx), o in zip(pairs, out):
            if not o['ok']: print('   FAIL', en, '->', tx, {k: o.get(k) for k in ('t1', 't2', 'pure', 'chrf')})
