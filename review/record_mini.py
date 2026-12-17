# Harness: record a combined lesson+UI mini audit. Usage: record_mini.py iso seed
import json,shutil,hashlib,collections,sys
iso,seed=sys.argv[1],int(sys.argv[2])
S=f'/home/user/work/review/audit_work/audit-{iso}{seed}mini/'
H=lambda p: hashlib.sha256(open(p,'rb').read()).hexdigest()
fs=[f'{iso}-seed{seed}-blind.json',f'{iso}-seed{seed}-grades.json']
for A in ['runs/translate/audit/','runs/ui_translate/audit/']:
    for f in fs: shutil.copy(S+f,A+f)
    shutil.copy(f'/home/user/work/review/{iso}-seed{seed}-mini-key.json',A+f'{iso}-seed{seed}-mini-key.json')
A='runs/translate/audit/'
k=json.load(open(A+f'{iso}-seed{seed}-mini-key.json'))['key']; G=json.load(open(S+fs[1]))['grades']
per=collections.defaultdict(collections.Counter); ser=0
for g in G:
    per[k[g['id']]['group']][g['grade']]+=1; ser+=g['grade']=='serious'
    if g['grade']!='ok': print(g['id'],k[g['id']]['group'],'|',k[g['id']]['en'],'|',k[g['id']]['tr'],'|',g['suggested'])
ok=ser==0
files={f:H(A+f) for f in fs+[f'{iso}-seed{seed}-mini-key.json']}
entry={"seed":seed,"date":__import__("os").environ.get("ADATE","2026-12-03"),"kind":"mini audit of the last fixes (lesson + interface) with decoys","n":len(G),"per_route":{a:dict(c) for a,c in per.items()},"serious":ser,"pass":ok,"grader_kind":"ai","files":files}
gp=f'runs/translate/audit/{iso}-release-gate.json'; gate=json.load(open(gp))
la=gate['routes']['reviewed-rewrite-gated']['later_audits']; la[:]=[x for x in la if x.get('seed')!=seed]
e=dict(entry)
if ok: e["released_pool"]={"note":"exact texts graded with no serious finding","sentences":{k[g['id']]['en']:k[g['id']]['tr'] for g in G if k[g['id']]['group']=='lesson-gated-new'}}
la.append(e); json.dump(gate,open(gp,'w'),ensure_ascii=False,indent=1)
gp=f'runs/ui_translate/audit/{iso}-gate.json'; gate=json.load(open(gp))
la=gate['later_audits']; la[:]=[x for x in la if x.get('seed')!=seed]; la.append(dict(entry))
if ok: gate['graded'].update({k[g['id']]['en'][len('[interface] '):]:k[g['id']]['tr'] for g in G if k[g['id']]['group']=='ui-held'})
json.dump(gate,open(gp,'w'),ensure_ascii=False,indent=1)
print({a:dict(c) for a,c in per.items()},'pass',ok)
