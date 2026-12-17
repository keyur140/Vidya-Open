
import json, re, sys
sys.path.insert(0, "/home/user/work/review/decisions"); from arb_gloss import G
T = {"WDM": "ما معنى “{0}”؟", "TIM": "هذا هو معنى “{0}”.", "WWM": "أي كلمة تعني: “{0}”"}
def fr(N, D):
    todo = json.load(open("/home/user/work/review/arb_failedB_p6.json", encoding="utf-8"))[N*100:(N+1)*100]
    for i, (e, t) in enumerate(todo):
        if i in D: continue
        m = re.match(r"^That is the meaning of “(.+)”\.$", e) or re.match(r"^What does “(.+)” mean\?$", e)
        if m and m.group(1) in G:
            D[i] = (T["TIM"] if e.startswith("That") else T["WDM"]).replace("{0}", G[m.group(1)])
    return D
