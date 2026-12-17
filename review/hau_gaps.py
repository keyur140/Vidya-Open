# Derive translations for ledger gap sentences ("... _____ ...") from reviewed full sentences + reviewed answers.
# Usage: hau_gaps.py  -> prints proposals; writes /tmp/claude-0/hau_gap_prop.json {gap_en: tr}
import json, re, runpy
V = '/home/user/work/vidya-open/'
store = json.load(open(V + 'vidya/mt_review/hau.json'))['items']
L = json.load(open(V + 'runs/translate/ledger/hau.json'))['ledger']
X = runpy.run_path('/home/user/work/review/decisions/hau_extra.py')['X']
prop, manual = {}, []
for g in L:
    if '_____' not in g or g.startswith('Fill the gap') or g in store or g in X: continue
    pre, _, suf = g.partition('_____')
    found = False
    for f in store:
        if len(f) > len(pre) + len(suf) and f.startswith(pre) and f.endswith(suf):
            ans = f[len(pre):len(f) - len(suf)]
            if ans not in store: continue
            tf, ta = store[f]['tr'], store[ans]['tr']
            m = [x for x in re.finditer(re.escape(ta), tf, re.I)]
            if len(m) == 1:
                prop[g] = tf[:m[0].start()] + '_____' + tf[m[0].end():]; found = True
                print('OK |', g, '|', prop[g])
            else:
                manual.append((g, f, tf, ans, ta)); found = True
            break
    if not found: pass
for x in manual: print('MANUAL |', ' | '.join(x))
json.dump(prop, open('/tmp/claude-0/hau_gap_prop.json', 'w'), ensure_ascii=False, indent=1)
print(len(prop), 'proposals,', len(manual), 'manual')
