import json,re
Q=json.load(open('/home/user/work/vidya-open/runs/translate/review_queue/hau.json'))['items'][0:100]
D={
0:"Nemo gefen da ke fuskantar kusurwar, zuwa lambobi 7303 bayan ɗigo.",
1:"A cikin gwaje-gwaje 7303 masu zaman kansu, menene P(nasarori 7304 daidai)?",
31:"f(x) = 7301x + 7302 kuma g(x) = x².",
32:"f(x) = 7301x − 7302 kuma g(x) = x².",
33:"Allon da ake gauraya fenti a kai.",
34:"Launi ne da ake gauraya don samun sauran launuka: ja, rawaya, shuɗi.",
35:"Alamar sautin kiɗa.",
36:"Shuɗi da ja suna ba da shunayya.",
37:"Launuka",
38:"Yadda saurin kiɗan yake.",
39:"A fenti, ja, rawaya da shuɗi su ne launukan asali na gargajiya.",
40:"A zanen fenti, launukan asali su ne ja, rawaya da shuɗi.",
41:"Ya zama kore, kamar ganyen bishiyar Vidi.",
42:"Haske yana gauraya daban da fenti: launukan asali na haske su ne ja, kore da shuɗi, kuma gauraya dukkan ukun yana ba da farin haske.",
43:"Duba muhimman bayanan da ke cikin darasin.",
44:"Duba ƙamus na hotuna.",
45:"Ana samun sa ta gauraya launukan asali biyu.",
46:"Gauraya launukan asali don samun launuka na biyu.",
47:"Gauraya launuka na biyu.",
48:"Gauraya launuka biyu don samun sabo.",
49:"Gauraya launuka biyu da ruwa, sannan zana bakan gizo.",
50:"Gauraya fenti rawaya da fenti shuɗi.",
51:"Gauraya fenti ja da rawaya yana ba da launin lemo.",
52:"Gauraya launukan asali biyu yana ba da launi na biyu.",
53:"Gauraya fenti rawaya da shuɗi yana ba da kore.",
54:"Faɗi sunayen launukan asali.",
55:"Ja da rawaya suna ba da launin lemo.",
56:"Ja, rawaya da shuɗi launukan asali ne.",
57:"Wasu mutane suna amfani da ƙa'idojin gauraya haske ga fenti.",
58:"Vidi ta zubar da fenti rawaya a cikin fenti shuɗi.",
59:"Wane launi rawaya da shuɗi suke bayarwa?",
60:"Me ja da rawaya suke bayarwa?",
61:"Rawaya da shuɗi suna ba da kore.",
62:"Za ku sami kore.",
63:"da'irar launuka",
64:"shuɗi",
65:"shuɗi + ja = shunayya",
66:"ruwan ƙasa",
68:"launin lemo",
69:"shunayya",
70:"ja + rawaya = launin lemo",
71:"launi na biyu",
72:"rawaya + shuɗi = kore",
73:"Staff na kiɗa yana da layuka biyar.",
74:"Alamar lokaci kamar 4/4 tana nuna cewa akwai bugu huɗu a kowane bar, kuma nota ta kwata tana ɗaukar bugu ɗaya.",
75:"Hanyar nuna zurfi a cikin zane.",
76:"Cikakkiyar nota bugu 4 ce.",
77:"Zana staff sannan rubuta notoci uku masu tsawo daban-daban.",
78:"Layuka biyar da ake rubuta kiɗa a kansu.",
79:"Layuka biyar; cikakkiyar nota bugu huɗu ce a lokacin 4/4.",
80:"Rabin 4 shi ne 2.",
81:"A lokacin 4/4, nota ta kwata tana ɗaukar bugu ɗaya.",
82:"A lokacin 4/4, cikakkiyar nota tana ɗaukar bugu huɗu, rabin nota bugu biyu, nota ta kwata kuma bugu ɗaya.",
83:"A lokacin 4/4, cikakkiyar nota tana ɗaukar bugu huɗu.",
84:"Ana rubuta kiɗa a kan staff mai layuka biyar.",
85:"Ana rubuta kiɗa a kan layuka biyar.",
86:"Notoci suna nuna matsayin sauti (na sama ko na ƙasa) da tsawonsa.",
87:"Karanta notoci a kan staff.",
88:"Wasu mutane suna ƙirga guraben a matsayin layuka.",
89:"Staff yana da layuka biyar da gurabe huɗu.",
90:"Tafiyar kiɗa ta daidai da ake iya ƙirgawa.",
94:"nota",
95:"ɗaya",
99:"Masu zane a Italiya ta zamanin Renaissance ne suka ƙirƙiro waɗannan hanyoyin.",
}
def tt(en):
    m=re.match(r"The truth table for '(.*)' has (\d+) rows \(all true/false choices of (.*)\)\.",en)
    e,n,v=m.groups()
    e=e.replace('if and only if','idan kuma sai idan')
    e=re.sub(r'\bif\b','idan',e); e=re.sub(r'\bthen\b','to',e)
    e=e.replace('at least two of p, q, r are true','aƙalla biyu daga cikin p, q, r gaskiya ne').replace('exactly one of p, q, r is true','ɗaya kaɗai daga cikin p, q, r gaskiya ne')
    v=v.replace(' and ',' da ')
    return f"Teburin gaskiya na “{e}” yana da layuka {n} (duk zaɓuɓɓukan gaskiya/ƙarya na {v})."
for i,x in enumerate(Q):
    en=x['en']
    if en.startswith('The truth table for'): D[i]=tt(en)
    elif en.startswith('X takes'): D[i]=en.replace('X takes','X yana ɗaukar').replace('with probability','da yiwuwar')
