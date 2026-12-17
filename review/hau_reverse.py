import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/hau.json'))['items']
R={r'\bhypotenuse':r'hypotenuse|gefe mafi tsawo', r'\bperimeter':r'kewaye', r'\bdenominator':r'lamba\S* ƙasa|lambobin ƙasa|denominator', r'\bnumerator':r'lamba\S* sama|lambobin sama|numerator',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'prime', r'\bmedian\b':r'tsakiyar ƙima', r'\bstandard deviation':r'standard deviation',
 r'\bfriction\b':r'gogayya', r'\bdecomposers?\b':r'ruɓarwa', r'\bphotosynthesis':r'photosynthesis', r'\bevaporat':r'ƙafe', r'\bcondens':r'taruwar tururi|tsimawa',
 r'\bpedestrian':r'tafiya a ƙafa', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'hannu', r'\bcommon difference':r'bambancin bai ɗaya', r'\bcommon ratio':r'rabo',
 r'\bfractions?\b':r'kaso|kasoshi|kason', r'\bpercent(age)?s?\b|\bper cent':r'%|cikin ɗari', r'\bprobabilit':r'yiwuwa', r'\bright[- ]angled':r'kusurwa madaidaiciya',
 r'\bsquare root':r'tushen murabba', r'\bremainder':r'saura', r'\bplace value':r'ƙimar gurbi', r'\bmean\b(?! that| it| the| you| we)':r'matsakaici',
 r'\bgradient\b':r'gangare', r'\bfood chains?':r'sark|sarƙ', r'\bhabitats?':r'mazaun', r'\bvariance':r'variance', r'\bforces?\b':r'ƙarfi|ƙarfin|soja|tsaro',
 r'\bseries\b':r'jeri', r'\bsequences?\b':r'jeri', r'\bproducers?\b':r'samar', r'\bplants?\b':r'tsir|shuk|tashar|masana',
 r'\bincome\b':r'kuɗin shiga', r'\bexpenses?\b':r'kashe', r'\bprofit':r'riba', r'\binterest\b(?=.*(bank|sav|borrow|compound|simple|%|loan|earn|pay))':r'kuɗin ruwa',
 r'\bcircuits?\b':r"da'irar lantarki|da'ira", r'\bcurrent\b(?=.*(electr|amp|circuit))':r'gudun lantarki', r'\binput':r'shigar', r'\boutput':r'fitar', r'\bloops?\b':r'mada[uv]k|madauki', r'\bpasswords?\b':r'kalmar sirri|kalmomin sirri|password',
 r'\bcarers?\b':r'mai kula|masu kula', r'\bnurses?\b':r'jinya', r'\bdisabilit':r'nakasa', r'\bcontinents?\b':r'nahiy', r'\boceans?\b':r'tek|Tek',
 r'\bcentur(y|ies)':r'ƙarn', r'\blaws?\b':r'dok', r'\bstates? of matter|changes? of state':r'yanayi', r'\bsolids?\b':r'tauri', r'\bliquids?\b':r'mai ruwa|masu ruwa|ruwa',
 r'\bparticles?\b':r'barbashi', r'\bnucleus':r'nucleus', r'\belements?\b':r'sinadar', r'\bsome people\b':r'Wasu mutane',
 r'\bdecimal places?|d\.p\.':r'bayan ɗigo', r'\bslope':r'gangare|karkata', r'\bradius':r'radius', r'\barea\b(?=.*(cm|rectangle|circle|length|width|curve|under|square))':r'fili|filin|filaye', r'\bcircumference':r'kewaye',
 r'\brectangles?\b':r"murabba'i mai tsawo", r'\bones\b(?=.*(tens|column|digit))':r'ɗaya-ɗaya', r'\btens\b':r'goma-goma|goma', r'\bcarry|\bcarried|\bcarrying':r'ɗauk|kai|ɗau',
 r'\bborrow':r'\bar[aio]|aro|rance', r'\bbar charts?':r'jadawalin sanduna', r'\bnumber line':r'layin lambobi', r'\bteachers?\b':r'malam|malami', r'\blearners?\b':r'mai koyo|masu koyo|ɗalib',
 r'\blessons?\b':r'daras', r'\bchores?\b':r'aikin gida|ayyukan gida', r'\btreat(y|ies)':r'yarjejeniy', r'\bjournalist':r'jarida', r'\bopinions?\b':r"ra'ayi|ra'ayoyi", r'\bcommunit(y|ies)':r"al'umm",
 r'\bcrops?\b':r'amfanin gona', r'\blivestock':r'dabbobin kiwo', r'\bseeds?\b':r'iri', r'\bgrown-ups?':r'babba|manya',
 r'\benergy\b':r'makamashi|kuzari', r'\bratios?\b':r'gwargwado|rabo', r'\bfactors?\b(?=.*(\d|prime|common|HCF))':r'raba|rabanta', r'\bequations?\b':r'daidaito|equation',
 r'\btriangles?\b':r'alwatika', r'\bsquares?\b(?!.*(root|least))':r"murabba", r'\bangles?\b':r'kusurw', r'\bdigits?\b':r'lamb|gurbi', r'\bgravity':r'ƙarfin nauyi|jan',
 r'\bplanets?\b':r'duniy|Duniy', r'\bstars?\b':r'taurar|tauraro', r'\bbudgets?\b':r'kasafin', r'\bsav(e|ing|ings)\b':r'ajiy|adan|tanad|ceto|cec',
 r'\bcustomers?\b':r'abokin ciniki|abokan ciniki', r'\bproducts?\b(?!.*(number|multipl|dot|negative|zero))':r'haj|abin da aka samar', r'\bweather':r'yanayi', r'\bclimate':r'tsarin yanayi|sauyin yanayi',
 r'\bvoltage':r'ƙarfin lantarki', r'\bresistance':r'turjiya', r'\bwant[s]?\b(?=.*need)':r'abin so|abubuwan so|so', r'\btruth tables?':r'jadawal\S+ gaskiya',
 r'\bmemory\b':r'tunawa|ƙwaƙwalwa|memory|tuna', r'\bfacts?\b':r'gaskiyar lamar|gaskiyar lamur|zahiri|bayanai|sakamakon ninkawa|hakika', r'\bsources?\b':r'madogara|tushe|tushen',
}
n=0
for en,v in s.items():
    en0=en.partition('@')[0]; tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en0,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en0[:80],'|',tr[:110])
print(n)
