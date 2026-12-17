# Portuguese (Brazilian) sweep over the lesson review store: European-Portuguese forms, tu-forms, punctuation and case mismatches.
import json, re, sys
V='/home/user/work/vidya-open/'
st=json.load(open(V+'vidya/mt_review/por.json'))['items']
EP=[r'\boxig[ée]nio', r'\bhidrog[ée]nio\b', r'\bpequeno-almoço', r'\bnum\b', r'\bnuma\b', r'\bnuns\b', r'\bnumas\b', r'\bfactos?\b', r'\bfactor', r'\brect', r'\bprot[õo]es\b', r'\belectr', r'\bequipa', r'\bdesporto', r'\bcomboio', r'\bautocarro', r'\bcasa de banho', r'\becr[ãa]', r'\btelem[óo]vel', r'\brapariga', r'\bmi[úu]do', r'\bfrigor[íi]fico', r'\bcami[ãa]o', r'\bsec[çc][ãa]o\b', r'\bdirec[çc]', r'\bac[çc][ãa]o\b', r'[óo]ptim', r'\bactiv', r'\bobject', r'\bproject', r'\bregist[ae]r\b', r'\bplanear', r'\bconnosco', r'\bcontact', r'\best(á|ão|ar|ava|avam|ou) a [a-zà-ú]+(ar|er|ir)\b', r'\bvês\b', r'\btens\b', r'\bpodes\b', r'\bconsegues\b', r'\bqueres\b', r'\bsabes\b', r'\bestás\b', r'\bés\b', r'\bfazes\b', r'\bvais\b', r'\bteu\b', r'\btua\b', r'\bteus\b', r'\btuas\b', r'\bcontigo\b', r'\b[Oo]lha\b', r'\bdiz-', r'\bfaz-o\b', r'\bpartilh', r'\bguarda-redes', r'\bbaliza', r'\bsumo\b', r'\bpeq\.', r'\bindiv[íi]duo', r'\bfacultat', r'\bgelado\b', r'\bnatas\b', r'\bpastilha', r'\bportátil\b', r'\brato\b', r'\bficheiro', r'\becrã', r'\bmontra', r'\bmontanha-russa', r'\bcomando\b', r'\btravag', r'\btravar\b', r'\btrav[ãa]o', r'\bpeão\b', r'\bpassadeira', r'\bpasseio\b', r'\bpneu\b', r'\bbicha\b', r'\bfila\b', r'\barrefec', r'\bmagoa', r'\brelva\b', r'\bcanalizador', r'\bcastanho', r'\bcor-de-laranja', r'\bpequenito', r'\bmolhad', r'\bmiúda', r'\bsítio\b', r'\bcomprimido', r'\bAEC\b', r'\bd\.C\.', r'\ba\.C\.', r'\bsin\b', r'\btan\b', r'\bT/F\b', r'\bLCM\b', r'\bHCF\b', r'\bGCD\b', r'\.\.\.', r'  ', r' [.,;:!?]', r'\bdirecção', r'\bacções', r'\bselecção', r'\bóptica', r'\bdiferenç', r'\bfacto\b']
rx=[(p,re.compile(p)) for p in EP]
hits={}
for k,v in st.items():
    tr=v.get('tr') or ''
    for p,r in rx:
        if r.search(tr): hits.setdefault(p,[]).append((k,tr))
for p,l in hits.items():
    print('##',p,len(l))
    for k,tr in l[:int(sys.argv[1]) if len(sys.argv)>1 else 8]: print('   ',k[:90],'|',tr[:160])
