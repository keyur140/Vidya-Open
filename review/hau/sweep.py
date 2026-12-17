# Hausa sweep over the lesson review store: address forms (ka/ki), spelling without hooks, mixed forms, punctuation, leftover English words.
import json, re, sys
V='/home/user/work/vidya-open/'
st=json.load(open(V+'vidya/mt_review/hau.json'))['items']
ss=set(json.load(open(V+'vidya/mt_terms/hau.json')).get('same_spelling',[]))
PT=[r'\bKa \w+', r'\b(ka|ki) (iya|yi|ƙirga|rubuta|zaɓi|duba|sa|ce)\b', r'\b[Kk](ake|ana|ina|ike|ika)\b', r'\b[Zz]a (ka|ki)\b', r'\bMenene\b|\bmenene\b', r'\bshine\b|\bitace\b', r'\bkashi\b', r'’|‘', r'"', r"(^|\s)'[^ ]", r'\.\.\.', r'\d - \d', r'  ',
 r'\b[Dd]aya\b', r'\b[Kk]arfi\b', r'\b[Kk]ananan\b', r'\b[Bb]angare', r'\b[Kk]irga', r'\b[Kk]ima\b', r'\b[Dd]an\b', r'\b[Dd]aki\b', r'\b[Dd]alib', r'\b[Kk]wayar\b', r'\b[Kk]asashe\b', r'\b[Kk]ungiy', r'\b[Kk]ari\b', r'\b[Bb]ata\b', r'\b[Kk]auye', r'\b[Dd]auki\b', r'\b[Dd]umi\b', r'\b[Kk]arami\b', r'\b[Kk]arshe\b', r'\bdari\b', r'\b[Hh]adu', r'\b[Hh]adari\b', r'\bfada\b', r'\b[Kk]ofa\b', r'\b[Kk]asa\b',
 r'tsire-tsire|shuke', r'\b[Tt]riangle|\b[Ss]quare\b|\brectangle', r'\b[Yy]anki\b', r'\bsalama\b', r'\bjiha', r'\bƙidaya\b', r'\bsamfur', r'\bduniyar wata\b', r'[a-zƙɗɓ]\s+[?!.,;:]', r'[?!.]{2,}']
rx=[(p,re.compile(p)) for p in PT]
hits={}
eng={}
for k,v in st.items():
    tr=v.get('tr') or ''
    for p,r in rx:
        if r.search(tr): hits.setdefault(p,[]).append((k,tr))
    ew=set(w.lower() for w in re.findall(r'[A-Za-z]{4,}',k))
    for w in re.findall(r'[A-Za-zƙɗɓƘƊƁ]{4,}',tr):
        if w.lower() in ew and w not in ss and w.lower() not in ss: eng.setdefault(w.lower(),[]).append((k,tr))
n=int(sys.argv[1]) if len(sys.argv)>1 else 6
only=sys.argv[2] if len(sys.argv)>2 else None
if only=='ENG':
    for w,l in sorted(eng.items(), key=lambda x:-len(x[1])): print(w,len(l),'|',l[0][1][:110])
    sys.exit()
for p,l in hits.items():
    if only and only not in p: continue
    print('##',p,len(l))
    for k,tr in l[:n]: print('   ',k[:90],'|',tr[:170])
print('english-looking words not in same_spelling:',len(eng))
