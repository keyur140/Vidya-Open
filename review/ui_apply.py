#!/usr/bin/env python3
"""python3 ui_apply.py iso decisions.json reason  -> sets each en to status rewritten with new tr"""
import json,sys,hashlib
iso,dp,reason=sys.argv[1:4]
P=f'/home/user/work/vidya-open/vidya/mt_review/{iso}-ui.json'
s=json.load(open(P)); it=s['items']; d=json.load(open(dp))
h=lambda t:hashlib.sha256(t.encode()).hexdigest()
n=0;new=0
for en,tr in d.items():
    if isinstance(tr,dict): tr=tr['tr']
    old=it.get(en)
    if old is None: new+=1; old={'status':'confirmed','tr':None,'chunk':-1}
    if old.get('tr')==tr and old.get('status')=='rewritten': continue
    it[en]=dict(status='rewritten',tr=tr,was=old.get('tr'),reason=reason,chunk=old.get('chunk',-1),date=__import__('os').environ.get('ADATE','2026-12-11'),sha256_en=h(en),sha256_tr=h(tr)); n+=1
json.dump(s,open(P,'w'),ensure_ascii=False,indent=1)
print(iso,'changed',n,'new-not-in-store',new,'of',len(d))
