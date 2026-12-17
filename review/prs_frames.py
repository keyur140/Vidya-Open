# fills TIM/WDM frame items of list B chunk n from the glossary; returns D and missing words
import json,re,runpy
def fill(n):
    G=runpy.run_path("/home/user/work/review/decisions/prs_gloss.py")["G"]
    B=json.load(open("/home/user/work/review/prs_failedB_p6.json",encoding="utf-8"))[n*100:(n+1)*100]
    D={};miss=[]
    for i,(en,_) in enumerate(B):
        m=re.match(r'That is the meaning of “(.+?)”\.$',en); m2=re.match(r'What does “(.+?)” mean\?$',en); m3=re.match(r'Which word means: “(.+)”$',en)
        for mm,fr in ((m,"این معنی “%s” است."),(m2,"“%s” چه معنی دارد؟")):
            if mm:
                if mm.group(1) in G: D[i]=fr%G[mm.group(1)]
                else: miss.append(mm.group(1))
    if miss: print("GLOSS MISSING:",miss)
    return D
