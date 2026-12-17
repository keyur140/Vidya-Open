# Record a sense mini audit. Usage (from vidya-open): ADATE=... sense_record.py iso seed
# Appends one later_audits entry to the release gate. On a pass, each graded fix text gets its own released pool
# (one English word can have several course texts, and a pool maps one English string to one text).
import json, shutil, hashlib, collections, sys, os
iso, seed = sys.argv[1], int(sys.argv[2]); R = '/home/user/work/review/'
S = R + f'audit_work/audit-{iso}{seed}sense/'; A = 'runs/translate/audit/'
fs = {f'{iso}-seed{seed}-blind.json': S, f'{iso}-seed{seed}-grades.json': S, f'{iso}-seed{seed}-sense-key.json': R}
for f, d in fs.items(): shutil.copy(d + f, A + f)
H = lambda p: hashlib.sha256(open(p, 'rb').read()).hexdigest()
k = json.load(open(A + f'{iso}-seed{seed}-sense-key.json'))['key']; G = json.load(open(A + f'{iso}-seed{seed}-grades.json'))['grades']
assert sorted(g['id'] for g in G) == sorted(k)
per = collections.defaultdict(collections.Counter); ser = sum(g['grade'] == 'serious' for g in G)
for g in G: per[k[g['id']]['group']][g['grade']] += 1
ok = ser == 0
e = {"seed": seed, "date": os.environ.get("ADATE", "2026-12-17"), "kind": "sense mini audit: course-dependent word cards (concrete, plan, feed, consumer, subject, harvest) with decoys",
     "n": len(G), "per_route": {a: dict(c) for a, c in per.items()}, "serious": ser, "pass": ok, "grader_kind": "ai", "files": {f: H(A + f) for f in fs}}
gp = f'{A}{iso}-release-gate.json'; gate = json.load(open(gp))
la = gate['routes']['reviewed-rewrite-gated']['later_audits']; la[:] = [x for x in la if x.get('seed') != seed]
la.append(e)
if ok:
    for g in G:
        v = k[g['id']]
        if v['group'] == 'fix':
            en = v['card'][4:].rpartition('@')[0] if '@' in v['card'] else v['card'][4:]
            la.append({"seed": seed, "pass": True, "kind": "released pool of one course text graded in this audit", "card": v['card'][4:], "released_pool": {"note": "exact text graded with no serious finding", "sentences": {en: v['tr']}}})
json.dump(gate, open(gp, 'w'), ensure_ascii=False, indent=1)
print({a: dict(c) for a, c in per.items()}, 'serious', ser, 'pass', ok)
