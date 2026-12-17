# Queue the minor findings of a passing sense audit for the native speaker. Usage: queue_minors.py iso seed
import json, sys
iso, seed = sys.argv[1], int(sys.argv[2]); R = '/home/user/work/review/'
k = json.load(open(f'{R}{iso}-seed{seed}-sense-key.json'))['key']; G = json.load(open(f'{R}audit_work/audit-{iso}{seed}sense/{iso}-seed{seed}-grades.json'))['grades']
q = [{"en": k[g['id']]['en'], "tr": k[g['id']]['tr'], "reason": g['reason'], "suggested": g['suggested']} for g in G if g['grade'] == 'minor']
json.dump({"seed": seed, "note": "minors from the passing sense audit, queued for the native speaker (not changed after the pass)", "items": q}, open(f'{R}{iso}_minor_queue_{seed}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for x in q: print(x['en'][-60:], '|', x['tr'][-50:], '|', x['reason'][:90])
