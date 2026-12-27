# Swedish copy of record_mini.py for audit 807 (27 Dec 2026): as swe_record_mini.py, except that the English word 'plan' has two
# course texts in this audit (planritning in engineering, already released by its checks; lektionsplanering in teaching, audit-gated),
# so the pool takes the 3 audit-gated texts of this round explicitly. Earlier note: files in audit_work/; the released pool holds every changed lesson text and frame
# graded in the mini audit (exact texts, no serious finding). Usage (from the clone): swe_record_mini.py seed "kind"
import json, shutil, hashlib, collections, sys, os
iso, seed, kind = 'swe', int(sys.argv[1]), sys.argv[2]
S = '/home/user/work/review/audit_work/'; R = '/home/user/work/review/'
H = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
fs = [f'{iso}-seed{seed}-blind.json', f'{iso}-seed{seed}-grades.json']
for A in ['runs/translate/audit/', 'runs/ui_translate/audit/']:
    for f in fs: shutil.copy(S + f, A + f)
    shutil.copy(R + f'{iso}-seed{seed}-mini-key.json', A + f'{iso}-seed{seed}-mini-key.json')
A = 'runs/translate/audit/'
k = json.load(open(A + f'{iso}-seed{seed}-mini-key.json'))['key']; G = json.load(open(S + fs[1]))['grades']
assert sorted(g['id'] for g in G) == sorted(k)
per = collections.defaultdict(collections.Counter); ser = 0; mi = 0
for g in G:
    per[k[g['id']]['group']][g['grade']] += 1; ser += g['grade'] == 'serious'; mi += g['grade'] == 'minor'
    if g['grade'] != 'ok': print(g['id'], g['grade'][0].upper(), k[g['id']]['group'], '|', k[g['id']]['en'][:70], '|', k[g['id']]['tr'][:70], '=>', g.get('suggested', '')[:70], '#', g.get('reason', '')[:80])
ok = ser == 0
files = {f: H(A + f) for f in fs + [f'{iso}-seed{seed}-mini-key.json']}
entry = {"seed": seed, "date": "2026-12-27", "kind": kind, "n": len(G), "per_route": {a: dict(c) for a, c in per.items()}, "serious": ser, "minor": mi, "pass": ok, "grader_kind": "ai", "files": files}
gp = f'runs/translate/audit/{iso}-release-gate.json'; gate = json.load(open(gp))
la = gate['routes']['reviewed-rewrite-gated'].setdefault('later_audits', []); la[:] = [x for x in la if x.get('seed') != seed]
e = dict(entry)
if ok:
    pool = {k[g['id']]['en']: k[g['id']]['tr'] for g in G if k[g['id']]['group'] in ('lesson-changed', 'frame-changed')}
    pool.update({'spreadsheet': 'kalkylprogram', 'plan': 'lektionsplanering', 'vein': 'ven'})   # the 3 audit-gated texts, each graded in this audit
    e["released_pool"] = {"note": "exact texts graded with no serious finding", "sentences": pool}
la.append(e); json.dump(gate, open(gp, 'w'), ensure_ascii=False, indent=1)
gp = f'runs/ui_translate/audit/{iso}-gate.json'; gate = json.load(open(gp))
la = gate['later_audits']; la[:] = [x for x in la if x.get('seed') != seed]; la.append(dict(entry))
json.dump(gate, open(gp, 'w'), ensure_ascii=False, indent=1)
print({a: dict(c) for a, c in per.items()}, 'serious', ser, 'minor', mi, 'PASS' if ok else 'FAIL')
