# Test candidate pattern templates with the engine's own draft check (no pass running!). Usage: hau_pattest.py
import json, sys, re
sys.path.insert(0, '.')
from vidya.translate import Engine, PackTranslator
pt = PackTranslator(Engine('hau_Latn'), True)
pt.subject = 'maths'
L = json.load(open('runs/translate/ledger/hau.json'))['ledger']
W = sys.argv[2] if len(sys.argv) > 2 else 'on'
ens = [k for k in L if re.fullmatch(r'Start at \d+ and count ' + W + r' \d+\.', k)]
first5 = ens[:5] if W != 'on' else ["Start at 2 and count on 0.", "Start at 8 and count on 1.", "Start at 5 and count on 1.", "Start at 8 and count on 2.", "Start at 4 and count on 1."]
C = json.load(open(sys.argv[1]))
for name, tpl in C.items():
    pairs = []
    for en in first5 + [e for e in ens if e not in first5]:
        a, b = re.findall(r'\d+', en)
        pairs.append((en, tpl.replace('{N1}', a).replace('{N2}', b)))
    out = pt._check_draft(pairs)
    f5 = [bool(o['ok']) for o in out[:5]]
    print(name, tpl, '| first5', f5, '| all', sum(bool(o['ok']) for o in out), '/', len(out), flush=True)
