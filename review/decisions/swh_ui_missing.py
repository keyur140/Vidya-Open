import runpy
import json, re
M = json.load(open('/home/user/work/review/swh_ui_missing_en.json', encoding='utf-8'))
T = runpy.run_path("/home/user/work/review/decisions/swh_ui_missing_T.py")["T"]
assert sorted(T) == list(range(len(M)))
out = {M[i]: t for i, t in T.items()}
bad = 0
for en, tr in out.items():
    if sorted(re.findall(r'\{\d\}', en)) != sorted(re.findall(r'\{\d\}', tr)): print('PLACEHOLDER', en); bad += 1
    if sorted(re.findall(r'\d+(?:\.\d+)?', en)) != sorted(re.findall(r'\d+(?:\.\d+)?', tr)): print('NUM', en, '|', tr); bad += 1
json.dump(out, open('/home/user/work/review/decisions/swh_ui_missing.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print(len(T), 'bad', bad)
