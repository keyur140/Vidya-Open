# Viewer: Indonesian review batch N (same order as review_tool) with lesson context notes for short items. Usage: ind_show.py N
import json, sys, pickle, os
sys.path.insert(0, '/home/user/work/review'); import lesson_ctx
N = int(sys.argv[1]); V = '/home/user/work/vidya-open/'
cp = '/tmp/claude-0/lesson_ctx.pkl'
if os.path.exists(cp): CT = pickle.load(open(cp, 'rb'))
else: CT = lesson_ctx.build(); pickle.dump(CT, open(cp, 'wb'))
q = json.load(open(V + 'runs/translate/review_queue/ind.json'))['items'][N * 100:(N + 1) * 100]
print(f'# batch {N} ({len(q)})')
for i, x in enumerate(q):
    en = x['en']; n = lesson_ctx.note(CT, en)
    full = CT.get(en, '')
    if not n and full.startswith('[lesson goal'): n = '[goal] '
    elif not n and full.startswith('[lesson title'): n = '[title] '
    elif not n and full.startswith(('[answer', '[accepted')): n = '[answer] '
    if len(n) > 230: n = n[:227] + '…] '
    print(f"{i} | {n}{en} | {x.get('tr')}")
