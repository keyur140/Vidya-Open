# Indonesian sweep over the lesson review store: register, Malay forms, non-standard spelling, wrong maths/science terms, punctuation.
import json, re, sys
V='/home/user/work/vidya-open/'
st=json.load(open(V+'vidya/mt_review/swh.json'))['items']
PT=[r'\b[Nn]ambari\b', r'Watu (fulani|wengine) hu', r'\b[Kk]ioevu', r'\b[Nn]uru\b', r'\bbluu\b', r'\b[Mm]anjano', r'\b[Vv]imelea', r'Ulimwengu\b', r'\bjuma\b', r'\b[Nn]yuklia\b', r'\bphotosynthesis|\benzyme|\bsubstrate|\bbits?\b|\bbytes?\b', r'\.\.\.', r'  ', r' [.,;!?]', r"(?<![gG])'", r'"', r'‘|’', r'\b(the|and|is|of|to|with|for)\b', r'\b[Ss]hufwa|\b[Ww]itiri|\bnamba kuu', r'\b[Dd]igrii', r'\b[Ss]imenti', r'\b[Mm]fululizo wa chakula', r'\b[Uu]zito\b', r'\b[Ww]ingi\b', r'maswali ya wazi|swali la wazi', r'\b[Kk]ikundi|\b[Vv]ikundi', r'\b[Hh]abari\b', r'\bmraba wa\b', r'\b[Mm]zunguko\b', r'\bdunia\b', r'\b[Mm]akao\b', r'\b[Vv]itu vya kuchezea', r'\b[Mm]aambukizo', r'\b[Jj]oto\b', r'\b[Nn]guvu\b', r'\b[Ss]heria\b', r'\b[Kk]asi\b', r'\b[Mm]afuta\b', r'\bvifaa\b', r'\b[Mm]wanadamu|\b[Ww]anadamu', r'\b[Ww]akati wa\b', r'\b[Kk]itengo\b', r'\bidadi\b', r'\b[Tt]akwimu\b', r'\b[Uu]tafiti\b', r'\b[Kk]ompyuta\b.*\b[Tt]arakilishi|[Tt]arakilishi', r'\b[Mm]tandao\b', r'\bbarua pepe|\bemail', r'\b[Ss]imu janja|smartphone', r'\b[Ff]aili\b|\bberkas', r'\b[Kk]iungo\b|\b[Vv]iungo\b', r'\b[Ss]ehemu\b.*\b[Kk]ipande', r',\s+na\s', r'\d\s?%', r'\b[Mm]imea\b.*\b(wao|yao)\b', r'\bhisabati\b|\b[Hh]esabu\b', r'\b[Kk]weli\b|\b[Uu]ongo\b|\b[Uu]wongo\b', r'\b[Mm]tu mzima\b|\b[Mm]kubwa\b']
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
