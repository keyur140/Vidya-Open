import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/ind.json'))['items']
R={r'\bhypotenuse':r'sisi miring', r'\bperimeter':r'keliling', r'\bdenominator':r'penyebut', r'\bnumerator':r'pembilang',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'prima', r'\bmedian\b':r'median', r'\bstandard deviation':r'simpangan baku',
 r'\bdot product':r'hasil kali titik', r'\bvectors?\b':r'vektor', r'\bmatri(x|ces)\b':r'matriks', r'\bdeterminant':r'determinan',
 r'\bderivative':r'turunan', r'\bintegral\b':r'integral', r'\bquadratic':r'kuadrat', r'\bgerms?\b':r'kuman',
 r'\bfriction\b':r'gesek', r'\bdecomposers?\b':r'pengurai', r'\bphotosynthesis':r'fotosintesis', r'\bevaporat':r'uap',
 r'\bcondens':r'kondensasi|embun', r'\bpedestrian':r'pejalan kaki', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'jarum',
 r'\bcommon difference':r'beda', r'\bcommon ratio':r'rasio', r'\bfractions?\b':r'pecahan', r'\bequivalent fraction':r'senilai',
 r'\bpercent(age)?s?\b|\bper cent':r'%|persen', r'\bprobabilit':r'peluang', r'\bright[- ]angled':r'siku-siku',
 r'\bsquare root':r'akar kuadrat', r'\bremainder':r'sisa', r'\bplace value':r'nilai tempat', r'\bmean\b(?! that| it| the| you| we)':r'rata-rata|berarti|arti',
 r'\bgradient\b':r'gradien', r'\bfood chains?':r'rantai makanan', r'\bhabitats?':r'habitat', r'\bHCF\b|highest common':r'FPB|faktor persekutuan terbesar',
 r'\bLCM\b|lowest common':r'KPK|kelipatan persekutuan terkecil', r'\bvariance':r'varians', r'\bforces?\b':r'gaya|angkatan|kekerasan', r'\bseries\b':r'deret|seri\b',
 r'\bsequences?\b':r'barisan', r'\bterms?\b(?=.*(sequence|series|nth|x²))':r'suku', r'\bproducers?\b':r'produsen', r'\bplants?\b':r'tumbuhan|tanaman|pembangkit|pabrik',
 r'\bincome\b':r'pendapatan', r'\bexpenses?\b':r'pengeluaran', r'\bprofit':r'laba', r'\binterest\b(?=.*(bank|sav|borrow|compound|simple|%|loan|earn|pay))':r'bunga',
 r'\bcircuits?\b':r'rangkaian', r'\bcurrent\b':r'arus', r'\binput':r'masukan', r'\boutput':r'keluaran', r'\bloops?\b':r'perulangan', r'\bpasswords?\b':r'kata sandi',
 r'\bcarers?\b':r'pengasuh', r'\bnurses?\b':r'perawat', r'\bdisabilit':r'disabilitas', r'\bcontinents?\b':r'benua', r'\boceans?\b':r'samudra|Samudra',
 r'\bcentur(y|ies)':r'abad', r'\blaws?\b':r'hukum|undang-undang', r'\brights?\b(?=.*(human|declaration|article))':r'hak', r'\bstates? of matter|changes? of state':r'wujud',
 r'\bsolids?\b':r'padat', r'\bliquids?\b':r'cair', r'\bparticles?\b':r'partikel', r'\bnucleus':r'inti', r'\belements?\b':r'unsur', r'\bsome people\b':r'[Ss]ebagian orang',
 r'\bdecimal places?|d\.p\.':r'tempat desimal', r'\bleast[- ]squares':r'kuadrat terkecil', r'\beigenvalue':r'nilai eigen', r'\bslope':r'kemiringan', r'\bradius':r'jari-jari',
 r'\barea\b':r'luas|daerah|wilayah', r'\bcircumference':r'keliling', r'\brectangles?\b':r'persegi panjang', r'\bsquares?\b(?=.*(side|shape|corner|rectangle))':r'persegi',
 r'\bones\b(?=.*(tens|column|digit))':r'satuan', r'\btens\b':r'puluhan', r'\bcarry|\bcarried|\bcarrying':r'simpan|membawa|bawa', r'\bborrow':r'pinjam',
 r'\bbar charts?':r'diagram batang', r'\bnumber line':r'garis bilangan', r'\bteachers?\b':r'guru', r'\blearners?\b':r'pelajar', r'\blessons?\b':r'pelajaran',
 r'\bchores?\b':r'tugas rumah tangga', r'\btreat(y|ies)':r'traktat', r'\bjournalist':r'jurnalis', r'\bopinions?\b':r'opini', r'\bcommunit(y|ies)':r'komunitas',
 r'\bcrops?\b':r'tanaman', r'\blivestock':r'ternak', r'\bfarm\b':r'lahan pertanian|pertanian', r'\bseeds?\b':r'biji|benih', r'\bgrown-ups?':r'orang dewasa',
 r'\bstock\b':r'stok|persediaan', r'\bbusiness(es)?\b':r'usaha|bisnis', r'\bcustomers?\b':r'pelanggan', r'\bemployers?\b':r'pemberi kerja', r'\bweather':r'cuaca', r'\bclimate':r'iklim'}
n=0
for en,v in s.items():
    en0=en.partition('@')[0]; tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en0,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en0[:80],'|',tr[:110])
print(n)
