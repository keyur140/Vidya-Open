import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/spa.json'))['items']
R={r'\bhypotenuse':r'hipotenusa', r'\bperimeter':r'perímetro', r'\bdenominator':r'denominador', r'\bnumerator':r'numerador',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'primo', r'\bmedian\b':r'mediana', r'\bstandard deviation':r'desviación estándar',
 r'\bdot product':r'producto escalar', r'\bvectors?\b':r'vector', r'\bmatri(x|ces)\b':r'matri(z|ces)', r'\bdeterminant':r'determinante',
 r'\bderivative':r'derivada', r'\bintegral\b':r'integral', r'\bquadratic':r'cuadrátic|segundo grado', r'\bgerms?\b':r'gérmenes|germen|microbio',
 r'\bfriction\b':r'fricción', r'\bdecomposers?\b':r'descomponedor', r'\bphotosynthesis':r'fotosíntesis', r'\bevaporat':r'evapor',
 r'\bcondens':r'condens', r'\bpedestrian':r'peat[oó]n', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'manecilla',
 r'\bcommon difference':r'diferencia común', r'\bcommon ratio':r'razón', r'\bfractions?\b':r'fracci', r'\bequivalent fraction':r'equivalente',
 r'\bpercent(age)?s?\b|\bper cent':r'%|por ciento|porcentaje', r'\bprobabilit':r'probabilidad', r'\bright[- ]angled':r'rectángulo',
 r'\bsquare root':r'raíz cuadrada|raíces cuadradas', r'\bremainder':r'resto', r'\bplace value':r'valor posicional|posición', r'\bmean\b(?! that| it| the| you| we)':r'media|signific|quiere decir',
 r'\bgradient\b':r'pendiente', r'\bfood chains?':r'cadenas? alimentarias?', r'\bhabitats?':r'hábitat',
 r'\bcompound interest':r'interés compuesto|intereses compuestos', r'\bincome\b':r'ingreso', r'\bexpenses?\b':r'gasto', r'\bbudget':r'presupuesto',
 r'\bneeds and wants|\bwants\b':r'deseo', r'\blearners?\b':r'estudiante|alumno', r'\bsimultaneous':r'simultáneas|sistema', r'\bmetres?\b':r'metro',
 r'\bspaced practice':r'práctica espaciada', r'\bretrieval':r'recuperación|recuperar', r'\bformative':r'formativa', r'\btruth table':r'tabla de verdad',
 r'\bstatements?\b(?=.*(true|false|truth|logic|p\b))':r'enunciado|proposición|afirmación', r'\bHCF\b|highest common factor':r'MCD|máximo común divisor',
 r'\bLCM\b|lowest common multiple':r'mcm|mínimo común múltiplo', r'\bvariance':r'varianza', r'\beigenvalue':r'valor(es)? propio',
 r'\bdigits?\b':r'cifra|dígito', r'\bforces?\b(?=.*(push|pull|newton|friction|gravity|motion|mass))':r'fuerza', r'\bgravity\b':r'gravedad',
 r'\bmass\b':r'masa', r'\benergy\b':r'energía', r'\bcircuits?\b':r'circuito', r'\bbulbs?\b':r'bombilla', r'\bweather\b':r'tiempo|meteorol',
 r'\bclimate\b':r'clima', r'\bkey\b(?=.*(map|symbol))':r'leyenda', r'\bcompass\b':r'brújula|rosa de los vientos', r'\bdenominators?\b':r'denominador',
 r'\bmultipl(y|ication)\b':r'multiplic|por|×', r'\bsubtract':r'rest', r'\bdivi(de|sion)\b':r'divi|reparte', r'\bmeltin?g?\b(?=.*(solid|liquid|ice|heat))':r'fusi|derret|fund',
}
n=0
for en,v in s.items():
    tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en[:80],'|',tr[:110])
print(n)
