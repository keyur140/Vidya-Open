# Compile every recorded blind audit from its grade files (lesson: runs/translate/audit, interface: runs/ui_translate/audit).
# One row per (language, seed, part): items graded, ok / minor / serious, pass (0 serious). Fails are kept as they are.
import json, glob, re, collections, os
os.chdir('/home/user/work/vidya-open')
rows = collections.OrderedDict()
for part, d in (('lesson', 'runs/translate/audit/'), ('interface', 'runs/ui_translate/audit/')):
    for f in sorted(glob.glob(d + '*grades*.json')):
        n = os.path.basename(f)
        m = re.match(r'([a-z]{3})-seed(\d+)(-ui)?(-[a-d])?-grades\.json$', n)
        m2 = re.match(r'guj-(ui\d?)-grades\.json$', n)
        if m2: iso, seed, p = 'guj', 'early-' + m2.group(1), 'interface'
        elif not m: print('skip', n); continue
        else: iso, seed = m.group(1), int(m.group(2)); p = 'interface' if m.group(3) else part
        try: G = json.load(open(f))
        except Exception as e: print('bad', n, e); continue
        gs = G['grades'] if isinstance(G, dict) else G
        r = rows.setdefault((iso, seed, p), collections.Counter())
        for g in gs: r[g.get('grade', '?')] += 1
out = []
for (iso, seed, p) in list(rows):                 # a mini audit is recorded in both folders: count it once
    if p == 'interface' and (iso, seed, 'lesson') in rows and rows[(iso, seed, 'lesson')] == rows[(iso, seed, p)]:
        rows[(iso, seed, 'mini (lesson + interface)')] = rows.pop((iso, seed, 'lesson')); del rows[(iso, seed, p)]
for (iso, seed, p), c in sorted(rows.items(), key=lambda x: (x[0][0], str(x[0][1]).zfill(9))):
    out.append({'language': iso, 'seed': seed, 'part': p, 'n': sum(c.values()), 'ok': c['ok'], 'minor': c['minor'], 'serious': c['serious'], 'pass': c['serious'] == 0})
json.dump(out, open('runs/benchmarks/translation_audits.json', 'w'), indent=1)
print(len(out), 'audits;', sum(not x['pass'] for x in out), 'failed')

