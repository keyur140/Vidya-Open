# usage: epo_do.py batch  (reads decisions/epo_b<batch>.py with dict D, writes json, checks, applies)
import json, subprocess, sys, runpy
b = int(sys.argv[1]); R = '/home/user/work/review/'
D = runpy.run_path(R + f'decisions/epo_b{b}.py')['D']
f = R + f'decisions/epo_b{b}.json'
json.dump({str(k): {'tr': v, 'why': 'AI review: model text had wrong term, grammar, word order or spelling (Esperanto)'} for k, v in D.items()}, open(f, 'w'), ensure_ascii=False, indent=1)
V = '/home/user/vidya-open'
c = subprocess.run(['python3', R + 'epo_check.py', 'epo', str(b), '100', f], cwd=V, capture_output=True, text=True); print(c.stdout[-2500:], c.stderr[-800:])
if 'fail' in c.stdout and ' 0 fail' not in c.stdout: sys.exit('CHECK FAIL')
print(subprocess.run(['python3', '-m', 'vidya.engine.review_tool', 'apply', 'epo', str(b), f, '100'], cwd=V, capture_output=True, text=True).stdout)
