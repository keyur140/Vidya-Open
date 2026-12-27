"""Swedish copy (27 Dec 2026): clone paths; starts the gate when missing; on 0 serious writes pass + graded for the held strings."""
#!/usr/bin/env python3
"""Record a full UI audit: python3 record_ui.py iso seed "kind text"
Copies blind/grades/key into runs/ui_translate/audit/, appends later_audits,
writes review/<iso>_ui_findings_<seed>.json (all non-ok, with en/tr/suggested).
Never changes 'pass'/'graded' on a fail."""
import json, sys, hashlib, shutil, glob, os, collections
iso, seed, kind = sys.argv[1], int(sys.argv[2]), sys.argv[3]
W='/home/user/work'; V='/home/user/vidya-open'
SP='/home/user/work/review/audit_work/audit-%s%dui'%(iso,seed)
key=json.load(open(f'{W}/review/{iso}-seed{seed}-ui-key.json'))
K=key['key']
grades={}
for p in [q for q in 'abcd' if os.path.exists(f'{SP}/{iso}-seed{seed}-ui-{q}-blind.json')]:   # a mini audit has one part
    d=json.load(open(f'{SP}/{iso}-seed{seed}-ui-{p}-grades.json'))
    for g in d['grades']:
        assert g['id'] not in grades, g['id']; grades[g['id']]=g
missing=set(K)-set(grades); assert not missing, len(missing)
per=collections.defaultdict(collections.Counter); ser=0; mi=0; find={}
for i,g in grades.items():
    k=K[i]; per[k['group']][g['grade']]+=1
    if g['grade']!='ok':
        find[i]=dict(en=k['en'],tr=k['tr'],group=k['group'],grade=g['grade'],reason=g.get('reason',''),suggested=g.get('suggested',''))
    ser+=g['grade']=='serious'; mi+=g['grade']=='minor'
AD=f'{V}/runs/ui_translate/audit'; files={}
for f in sorted(glob.glob(f'{SP}/{iso}-seed{seed}-ui-*.json'))+[f'{W}/review/{iso}-seed{seed}-ui-key.json']:
    shutil.copy(f,AD); files[os.path.basename(f)]=hashlib.sha256(open(f,'rb').read()).hexdigest()
gp=f'{AD}/{iso}-gate.json'
if not os.path.exists(gp):                       # first interface audit of a new language (Swedish, 27 Dec 2026): start the record
    json.dump(dict(language=iso,rule='0 serious errors (set before grading)',grader_kind='ai',graded={},graded_by_seed=[],later_audits=[],pass_=False),open(gp,'w'),ensure_ascii=False,indent=1)
    g0=json.load(open(gp)); g0['pass']=g0.pop('pass_'); json.dump(g0,open(gp,'w'),ensure_ascii=False,indent=1)
gate=json.load(open(gp))
gate['later_audits']=[a for a in gate['later_audits'] if a.get('seed')!=seed]
gate['later_audits'].append(dict(seed=seed,shuffle_seed=key.get('shuffle_seed'),date=os.environ.get('ADATE','2026-12-27'),kind=kind,n=len(K),
  per_route={k:dict(v) for k,v in per.items()},serious=ser,minor=mi,pass_=ser==0,grader_kind='ai',files=files))
gate['later_audits'][-1]['pass']=gate['later_audits'][-1].pop('pass_')
if ser==0:                                       # a passing audit releases the exact held texts it graded (ui_gate_ok)
    held={K[i]['en0']:K[i]['tr'] for i in K if K[i]['group']=='held'}
    gate['graded'].update(held); gate['graded_by_seed'].append(dict(seed=seed,n=len(held))); gate['pass']=True
    gate['note']=(gate.get('note','')+' ').lstrip()+f'pass and graded written from blind audit {seed} (0 serious of {len(K):,}; all {len(held)} held strings graded as exact texts).'
json.dump(gate,open(gp,'w'),ensure_ascii=False,indent=1)
json.dump(find,open(f'{W}/review/{iso}_ui_findings_{seed}.json','w'),ensure_ascii=False,indent=1)
print(iso,seed,'n',len(K),'serious',ser,'minor',mi,'PASS' if ser==0 else 'FAIL')
for i,f in sorted(find.items()):
    print(i,f['grade'][0].upper(),f['group'][:12],'|',f['en'][:60],'|',f['tr'][:70],'=>',f['suggested'][:70],'#',f['reason'][:90])
