# helper: build 'Fill the gap: X' texts from the reviewed store text of X
import json
A=json.load(open('/home/user/work/review/cmn_unreadyA_p6.json',encoding='utf-8'))
ST=json.load(open('/home/user/work/vidya-open/vidya/mt_review/cmn.json',encoding='utf-8'))['items']
def fills(chunk, extra=None):
    extra=extra or {}; out={}
    for i,(e,_) in enumerate(A[chunk*100:(chunk+1)*100]):
        if e.startswith('Fill the gap: '):
            x=e[len('Fill the gap: '):]
            t=extra.get(x) or (ST[x]['tr'] if x in ST else None)
            if t is None: raise SystemExit('NO X: '+x)
            out[i]='填空：'+t
    return out
