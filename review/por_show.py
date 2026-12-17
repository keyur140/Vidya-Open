# Viewer: Portuguese review batch N with the final Spanish text as a reference. Usage: por_show.py N
import json, sys
N = int(sys.argv[1]); V = '/home/user/work/vidya-open/'
q = json.load(open(V + 'runs/translate/review_queue/por.json'))['items'][N * 100:(N + 1) * 100]
L = json.load(open(V + 'runs/translate/ledger/spa.json'))['ledger']
print(f'# batch {N} ({len(q)})')
for i, x in enumerate(q):
    en = x['en']; es = L.get(en, {}).get('text', '')
    print(f"{i} | {en} | {x.get('mt') or x.get('tr') or x.get('text')} || es: {es}")
