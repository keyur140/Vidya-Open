import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/swh.json'))['items']
R={r'\bhypotenuse':r'hipotenusi', r'\bperimeter':r'mzingo', r'\bdenominator':r'asili', r'\bnumerator':r'kiasi',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'tasa', r'\bmedian\b':r'mediani', r'\bstandard deviation':r'mchepuko sanifu',
 r'\bdot product':r'zao la nukta', r'\bvectors?\b':r'vekta', r'\bmatri(x|ces)\b':r'matriki', r'\bdeterminant':r'diterminanti',
 r'\bderivative':r'nyambu', r'\bintegra(l|te|tion)\b':r'kamilish', r'\bquadratic':r'kipeo cha pili', r'\bgerms?\b':r'jidudu',
 r'\bfriction\b':r'msuguano', r'\bdecomposers?\b':r'iozeshaji', r'\bphotosynthesis':r'usanisinuru', r'\bevaporat':r'vukiz',
 r'\bcondens':r'tones', r'\bpedestrian':r'tembea kwa miguu', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'mshale',
 r'\bcommon difference':r'tofauti ya shirika', r'\bcommon ratio':r'uwiano wa shirika', r'\bfractions?\b':r'sehemu', r'\bequivalent fraction':r'zinazolingana',
 r'\bpercent(age)?s?\b|\bper cent':r'%|asilimia', r'\bprobabilit':r'uwezekano', r'\bright[- ]angled':r'pembetatu mraba|pembe mraba',
 r'\bsquare root':r'kipeuo cha pili', r'\bremainder':r'baki', r'\bplace value':r'thamani ya nafasi', r'\bmean\b(?! that| it| the| you| we)':r'wastani|maana',
 r'\bgradient\b':r'mwinuko', r'\bfood chains?':r'nyororo', r'\bhabitats?':r'makazi', r'\bHCF\b|highest common':r'KKS|kigawo kikubwa cha shirika',
 r'\bLCM\b|lowest common':r'KDS|kigawe kidogo cha shirika', r'\bvariance':r'variansi', r'\bforces?\b':r'\bkani|majeshi|nguvu',  r'\bseries\b':r'mfululizo',
 r'\bsequences?\b':r'mfuatano|mifuatano', r'\bproducers?\b':r'zalishaji', r'\bplants?\b':r'mmea|mimea|mtambo|kiwanda',
 r'\bincome\b':r'mapato', r'\bexpenses?\b':r'matumizi|gharama', r'\bprofit':r'faida', r'\binterest\b(?=.*(bank|sav|borrow|compound|simple|%|loan|earn|pay))':r'riba',
 r'\bcircuits?\b':r'sakiti', r'\bcurrent\b':r'mkondo|sasa', r'\binput':r'ingizo|maingizo', r'\boutput':r'pato|mato', r'\bloops?\b':r'kitanzi|vitanzi', r'\bpasswords?\b':r'nenosiri',
 r'\bcarers?\b':r'lezi', r'\bnurses?\b':r'uguzi', r'\bdisabilit':r'lemavu', r'\bcontinents?\b':r'bara', r'\boceans?\b':r'[Bb]ahari',
 r'\bcentur(y|ies)':r'karne', r'\blaws?\b':r'sheria', r'\bstates? of matter|changes? of state':r'hali',
 r'\bsolids?\b':r'yabisi|ngumu|imara', r'\bliquids?\b':r'miminika', r'\bparticles?\b':r'chembe', r'\bnucleus':r'kiini', r'\belements?\b':r'elementi|kipengele|vipengele', r'\bsome people\b':r'Baadhi ya watu',
 r'\bdecimal places?|d\.p\.':r'nafasi \S+ (ya|za) desimali|nafasi (ya|za) desimali', r'\bleast[- ]squares':r'miraba midogo zaidi', r'\beigenvalue':r'thamani eigen', r'\bslope':r'mwinuko', r'\bradius':r'nusukipenyo',
 r'\barea\b':r'eneo', r'\bcircumference':r'mzingo', r'\brectangles?\b':r'mstatili|mistatili',
 r'\bones\b(?=.*(tens|column|digit))':r'mamoja', r'\btens\b':r'makumi', r'\bcarry|\bcarried|\bcarrying':r'beba|bebw|peleka|husafirish', r'\bborrow':r'kopa|kopw|azim|kopo',
 r'\bbar charts?':r'chati ya pau|chati za pau', r'\bnumber line':r'mstari wa namba', r'\bteachers?\b':r'walimu|mwalimu', r'\blearners?\b':r'wanafunzi|mwanafunzi', r'\blessons?\b':r'somo|masomo|kipindi|vipindi|funzo',
 r'\bchores?\b':r'kazi za nyumbani|kazi \S+ ya nyumbani', r'\btreat(y|ies)':r'mkataba|mikataba', r'\bjournalist':r'habari', r'\bopinions?\b':r'maoni', r'\bcommunit(y|ies)':r'jumuiya|jamii',
 r'\bcrops?\b':r'mazao|zao', r'\blivestock':r'mifugo', r'\bseeds?\b':r'mbegu', r'\bgrown-ups?':r'mtu mzima|watu wazima',
 r'\bstock\b':r'akiba ya bidhaa|akiba', r'\bcustomers?\b':r'mteja|wateja', r'\bemployers?\b':r'waajiri|mwajiri', r'\bweather':r'hali ya hewa', r'\bclimate':r'tabianchi',
 r'\bnumbers?\b':r'namba|idadi|\d', r'\bdigits?\b':r'tarakimu', r'\btemperature':r'halijoto|joto la mwili', r'\benerg(y|ies)':r'nishati', r'\bpower\b':r'nguvu|kipeo|umeme|mamlaka',
 r'\bmass\b':r'tungamo', r'\bgravity':r'mvuto', r'\bfunctions?\b':r'tendakazi|matumizi|kazi', r'\bvariables?\b':r'kigeu|vigeu', r'\bequations?\b':r'linganyo', r'\bexpressions?\b':r'usemi|semi|sura',
 r'\bangles?\b':r'pembe', r'\bdegrees?\b':r'nyuzi|shahada|°', r'\benzymes?\b':r'meng', r'\bsubstances?\b':r'dutu|kitu', r'\binformation':r'taarifa', r'\bfacts?\b':r'hakika|kweli',
 r'\bnutrients?\b':r'rutubishi', r'\bbacteria':r'bakteria', r'\bvirus':r'virusi', r'\bcells?\b':r'seli', r'\bbudget':r'bajeti', r'\bsavings?\b':r'akiba', r'\bloans?\b':r'mkopo|mikopo',
 r'\bneeds\b(?=.*wants)|\bwants\b':r'matakwa|takwa', r'\brules?\b':r'kanuni|sheria', r'\bSecond World War|\bFirst World War':r'vya Dunia', r'\bblue\b':r'buluu', r'\byellow':r'njano', r'\blight\b':r'mwanga|taa|nyepesi|hafifu'}
n=0
for en,v in s.items():
    en0=en.partition('@')[0]; tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en0,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en0[:80],'|',tr[:110])
print(n)
