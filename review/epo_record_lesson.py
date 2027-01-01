# Swedish copy (27 Dec 2026): starts runs/translate/audit/<iso>-release-gate.json when it does not exist yet.
# Record a blind lesson release audit (4 parts) in runs/translate/audit/<iso>-release-gate.json history.
# Usage (from vidya-open): record_lesson.py iso seed date "kind"   -> prints findings, writes review/<iso>_findings_<seed>.json
# On PASS also writes routes + released_pool (all gated texts graded); on FAIL only appends history (fail kept).
# Added after Esperanto audit 821 (27 Dec 2026): on PASS it then runs epo_record_variants.py, so that the course variants graded in the
# same audit are released too (the released pool holds one text per English word; see that script and ISSUES row 71).
import json,hashlib,shutil,collections,sys
iso,seed,date,kind=sys.argv[1],int(sys.argv[2]),sys.argv[3],sys.argv[4]
S="/home/user/work/review/audit_work"; R="/home/user/work/review"; A="runs/translate/audit"
key=json.load(open(f"{R}/{iso}-seed{seed}-key.json"))["key"]; G={}
for p in "abcd":
    for g in json.load(open(f"{S}/{iso}-seed{seed}-{p}-grades.json"))["grades"]: assert g["id"] not in G; G[g["id"]]=g
assert set(G)==set(key)
files={}
for p in "abcd":
    for k in ("blind","grades"):
        d=f"{A}/{iso}-seed{seed}-{p}-{k}.json"; shutil.copy(f"{S}/{iso}-seed{seed}-{p}-{k}.json",d); files[d]=hashlib.sha256(open(d,'rb').read()).hexdigest()
d=f"{A}/{iso}-seed{seed}-key.json"; shutil.copy(f"{R}/{iso}-seed{seed}-key.json",d); files[d]=hashlib.sha256(open(d,'rb').read()).hexdigest()
groups=collections.defaultdict(list)
for i,v in key.items(): groups[v["group"]].append(i)
def summ(ids):
    c=collections.Counter(G[i]["grade"] for i in ids); s=[i for i in ids if G[i]["grade"]=="serious"]
    return {"n":len(ids),"ok":c["ok"],"minor":c["minor"],"serious":c["serious"],"serious_ids":s,"pass":not s}
gf=f"{A}/{iso}-release-gate.json"
import os
if not os.path.exists(gf):                          # first audit of a new language (Swedish, 27 Dec 2026): start the record
    json.dump({"language":iso,"rule":"a route passes when its audit has 0 serious errors; failed audits are kept; fixes are re-audited with a fresh seed","grader_kind":"ai","author":{"name":"KEYUR SHAILESHKUMAR PATEL","orcid":"https://orcid.org/0009-0008-5261-043X"},"history":[]},open(gf,"w"),ensure_ascii=False,indent=1)
g=json.load(open(gf))
ser=[i for i in key if G[i]["grade"]=="serious"]; mi=sum(G[i]["grade"]=="minor" for i in key)
g.setdefault("history",[]).append({"seed":seed,"date":date,"kind":kind,"n":len(key),"per_route":{k:summ(v)["serious"] for k,v in groups.items()},"serious":len(ser),"serious_ids":ser,"minor":mi,"pass":not ser,"grader_kind":"ai","files":files})
if not ser:
    gated=groups["gated-all"]; rg=summ(gated)
    rg.update(seed=seed,scope="all audit-gated sentences (not a sample)",released_pool={"n":len(gated),"sentences":{key[i]["en"]:key[i]["tr"] for i in gated}})
    old=g.get("routes",{}).get("reviewed-rewrite-gated",{}); rg["later_audits"]=old.get("later_audits",[])
    if old.get("pass"): rg["earlier"]={k:old[k] for k in ("seed","n","serious") if k in old}
    g["routes"]={"reviewed-rewrite-gated":rg, **{k:summ(v) for k,v in groups.items() if k!="gated-all"}}
json.dump(g,open(gf,"w"),ensure_ascii=False,indent=1)
F={i:dict(en=key[i]["en"],tr=key[i]["tr"],group=key[i]["group"],grade=G[i]["grade"],reason=G[i].get("reason",""),suggested=G[i].get("suggested","")) for i in key if G[i]["grade"]!="ok"}
json.dump(F,open(f"{R}/{iso}_findings_{seed}.json","w"),ensure_ascii=False,indent=1)
print(iso,seed,"n",len(key),"serious",len(ser),"minor",mi,"PASS" if not ser else "FAIL")
for i,f in sorted(F.items()): print(i,f["grade"][0].upper(),'|',f["en"][:70],'|',f["tr"][:70],'=>',f["suggested"][:70],'#',f["reason"][:80])
if not ser:
    import subprocess; subprocess.run([sys.executable, '/home/user/work/review/epo_record_variants.py', iso, str(seed)], check=True)
