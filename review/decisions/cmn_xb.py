# helper for list B: frames built from reviewed texts. XB: blank sentences written in list B; T: term translations
import runpy, json, re
X=runpy.run_path('/home/user/work/review/decisions/cmn_fillX.py')['X']
B=json.load(open('/home/user/work/review/cmn_failedB_p6.json',encoding='utf-8'))
def auto(chunk, XB, T):
    ST=json.load(open('/home/user/work/vidya-open/vidya/mt_review/cmn.json',encoding='utf-8'))['items']
    D={}
    for i,(e,_) in enumerate(B[chunk*100:(chunk+1)*100]):
        if e in XB: D[i]=XB[e]; continue
        if e in T: D[i]=T[e]; continue
        m=re.match(r'Fill the gap: (.*)$',e)
        if m:
            x=m.group(1); t=XB.get(x) or X.get(x) or (ST[x]['tr'] if x in ST else None)
            if t: D[i]='填空：'+t
            continue
        m=re.match(r'Which word means: “(.*)”$',e)
        if m:
            x=m.group(1); t=ST[x]['tr'] if x in ST else XB.get(x)
            if t: D[i]='哪个词的意思是：“'+t.replace('“','‘').replace('”','’')+'”'
            continue
        m=re.match(r'What does “(.*)” mean\?$',e)
        if m and m.group(1) in T: D[i]='“'+T[m.group(1)]+'”是什么意思？'; continue
        m=re.match(r'That is the meaning of “(.*)”\.$',e)
        if m and m.group(1) in T: D[i]='这就是“'+T[m.group(1)]+'”的意思。'; continue
    return D
