# Build TIM/WDM decisions for list B from the reviewed vocab map; prints count per chunk.
import json,re,sys
lf,mapf,out=sys.argv[1],sys.argv[2],sys.argv[3]
L=json.load(open(lf,encoding='utf-8'));M=json.load(open(mapf,encoding='utf-8'));dec={}
for i,(e,_) in enumerate(L):
    m=re.fullmatch(r'That is the meaning of “(.+)”\.',e) or re.fullmatch(r'What does “(.+)” mean\?',e)
    if not m or m.group(1) not in M: continue
    w=M[m.group(1)]
    dec[str(i)]={"tr":(f"এটাই “{w}”-এর অর্থ।" if e.startswith('That') else f"“{w}” মানে কী?"),"why":"frame + vocab map (ben_vocab_map.json)"}
json.dump(dec,open(out,'w',encoding='utf-8'),ensure_ascii=False,indent=0);print(len(dec))
