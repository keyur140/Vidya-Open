# Indonesian sweep over the lesson review store: register, Malay forms, non-standard spelling, wrong maths/science terms, punctuation.
import json, re, sys
V='/home/user/work/vidya-open/'
st=json.load(open(V+'vidya/mt_review/ind.json'))['items']
PT=[r'\bAnda\b', r'\b[Kk]au\b', r'\b[Kk]alian\b', r'\bBeberapa orang\b', r'\bnombor', r'\b[Pp]erlawanan\b', r'\bkerana\b', r'\bawak\b', r'\bsahaja\b', r'\bberbeza', r'\bkereta\b', r'\bbandar\b', r'\bbasikal', r'\bpejabat', r'\b[Pp]robabilitas', r'\b[Dd]enominator', r'\b[Nn]umerator', r'\b[Ff]raksi', r'\b[Kk]ekuatan\b', r'\b[Ii]stilah\b', r'\bHCF\b', r'\bLCM\b', r'\bGCD\b', r'T/F', r'\.\.\.', r'  ', r' [.,;!?]', r"'", r'"', r'\bnon-', r'\bCelcius', r'\bpraktek', r'\bkonkrit', r'\bsistim', r'\bresiko', r'\banalisa\b', r'\bapotik', r'\bnasehat', r'\bijin\b', r'\b(me|di)rubah', r'\bmempengaruhi', r'\bmengkonsumsi', r'\bsekedar', r'\bkerjasama\b', r'\bterimakasih', r'\bantar \w', r'ke-\d', r'\d,\d{3}\b', r'\bsudut (lurus|kanan)\b', r'\b[Tt]angan (panjang|pendek|jam|menit)', r'\bbar\b', r'\bgrafik\b', r'\bbagan\b', r'\b[Kk]uadrat\b.*persegi|\bakar persegi', r'\b[Ss]eri\b', r'\b[Ss]erial\b', r'\bserangkaian (daya|geometri|Taylor)', r'\burutan (aritm|geom)', r'\b[Pp]roduk titik', r'\b[Pp]erimeter', r'\b[Rr]adius\b', r'\blinier', r'\b[Mm]ode\b', r'\bsebutan\b', r'\bpenghitung\b', r'\b[Nn]egara bagian\b', r'\b[Mm]ereka\b', r'\b[Ii]ni adalah\b', r'\b[Ii]tu adalah\b', r'\b[Uu]ntuk (me|ber)\w+', r'\bdi mana\b', r'\b[Ss]ebuah\b', r'\b[Ss]eorang\b', r'\w, \w+ (dan|atau) ', r'\bgim\b|\bgame\b', r'\bonline\b|\boffline\b', r'\be-?mail\b', r'\bhandphone|\bHP\b|\bponsel', r'\b[Dd]ownload|\b[Uu]pload', r'\bpassword', r'\bfile\b', r'\bfolder\b', r'\blink\b', r'\bwebsite', r'\binput\b|\boutput\b', r'\bloop\b', r'\btanaman\b']
rx=[(p,re.compile(p)) for p in PT]
hits={}
for k,v in st.items():
    tr=v.get('tr') or ''
    for p,r in rx:
        if r.search(tr): hits.setdefault(p,[]).append((k,tr))
n=int(sys.argv[1]) if len(sys.argv)>1 else 6
only=sys.argv[2] if len(sys.argv)>2 else None
for p,l in hits.items():
    if only and only not in p: continue
    print('##',p,len(l))
    for k,tr in l[:n]: print('   ',k[:90],'|',tr[:170])
