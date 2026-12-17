# Build leftover lists after a pass: A = ok but not ready, B = failed (machine text from runs/translate/failed/ind.json).
import json, sys
p = sys.argv[1]; V = '/home/user/work/vidya-open/'
L = json.load(open(V + 'runs/translate/ledger/ind.json'))['ledger']
F = {x['en']: x.get('machine') for x in json.load(open(V + 'runs/translate/failed/ind.json'))['items']}
A = sorted([[en, v['text']] for en, v in L.items() if v.get('ok') and not v.get('ready') and v.get('text')])
B = sorted([[en, F.get(en) or v.get('text') or ''] for en, v in L.items() if not v.get('ok')])
json.dump(A, open(f'/home/user/work/review/ind_unreadyA_p{p}.json', 'w'), ensure_ascii=False, indent=0)
json.dump(B, open(f'/home/user/work/review/ind_failedB_p{p}.json', 'w'), ensure_ascii=False, indent=0)
print('A', len(A), 'B', len(B), 'ledger', len(L), 'ok', sum(1 for v in L.values() if v.get('ok')), 'ready', sum(1 for v in L.values() if v.get('ready')))
