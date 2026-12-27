# Standard Malay (27 Dec 2026): records the course variants of a passed lesson release audit in the release gate.
# Why: zsm_record_lesson.py put only the ledger text of each English word (the text of the last course) into the released pool,
# and the pool holds one text per English word, so a course variant graded in the same audit (e.g. 'plan' = 'pelan' in
# engineering, while teaching has 'rancangan pengajaran') was not released. This adds one later_audits entry per text of a word,
# taken only from the audit's own grades (items of group 'gated-variant' with no serious finding). Nothing is regraded.
# Usage (from the clone): zsm_record_variants.py iso seed
import json, sys, collections
iso, seed = sys.argv[1], int(sys.argv[2])
R = '/home/user/work/review'; S = R + '/audit_work'
key = json.load(open(f'{R}/{iso}-seed{seed}-key.json'))['key']; G = {}
for h in 'abcd':
    for g in json.load(open(f'{S}/{iso}-seed{seed}-{h}-grades.json'))['grades']: G[g['id']] = g
gp = f'runs/translate/audit/{iso}-release-gate.json'; gate = json.load(open(gp))
hist = [x for x in gate['history'] if x['seed'] == seed]; assert hist and hist[-1]['pass'], 'audit not passed'
rt = gate['routes']['reviewed-rewrite-gated']; assert rt.get('seed') == seed
var = sorted((v['en'].split('@')[0], v['en'], v['tr'], i, G[i]['grade']) for i, v in key.items() if v['group'] == 'gated-variant')
assert all(x[4] != 'serious' for x in var)
parts = []                                           # one text per English word in each entry
for e, k, t, i, gr in var:
    for p in parts:
        if e not in p: p[e] = (k, t, i, gr); break
    else: parts.append({e: (k, t, i, gr)})
la = rt.setdefault('later_audits', []); la[:] = [x for x in la if not (x.get('seed') == seed and x.get('kind', '').startswith('course variants'))]
for n, p in enumerate(parts, 1):
    c = collections.Counter(v[3] for v in p.values())
    la.append({"seed": seed, "date": hist[-1]['date'], "kind": f"course variants graded in release audit {seed} (part {n} of {len(parts)}; one text per English word)",
               "n": len(p), "per_route": {"gated-variant": dict(c)}, "serious": 0, "minor": c['minor'], "pass": True, "grader_kind": "ai",
               "files": hist[-1]['files'], "items": {v[2]: v[0] for v in p.values()},
               "released_pool": {"note": "exact course-variant texts graded in this audit with no serious finding", "sentences": {e: v[1] for e, v in p.items()}}})
json.dump(gate, open(gp, 'w'), ensure_ascii=False, indent=1)
for n, p in enumerate(parts, 1): print('part', n, {v[0]: v[1] for v in p.values()})
