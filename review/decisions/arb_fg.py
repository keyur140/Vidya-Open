# helper: build 'Fill the gap: X' from the reviewed store text of X
import json
ST = json.load(open('/home/user/work/vidya-open/vidya/mt_review/arb.json', encoding='utf-8'))['items']
TODO = None
def fg(L, N, D):
    global TODO
    todo = json.load(open(f"/home/user/work/review/arb_{'unreadyA' if L=='A' else 'failedB'}_p6.json", encoding='utf-8'))[N*100:(N+1)*100]
    for i, (e, t) in enumerate(todo):
        if i in D: continue
        if e.startswith('Fill the gap: '):
            x = e[len('Fill the gap: '):]
            if x in ST: D[i] = 'املأ الفراغ: ' + ST[x]['tr']
        elif 'Fill the gap: ' + e in ST and ST['Fill the gap: ' + e]['tr'].startswith('املأ الفراغ: '):
            D[i] = ST['Fill the gap: ' + e]['tr'][len('املأ الفراغ: '):]
    return D
