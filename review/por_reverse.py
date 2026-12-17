import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/por.json'))['items']
R={r'\bhypotenuse':r'hipotenusa', r'\bperimeter':r'perímetro', r'\bdenominator':r'denominador|de baixo', r'\bnumerator':r'numerador|de cima',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'primo', r'\bmedian\b':r'mediana', r'\bstandard deviation':r'desvio padrão',
 r'\bdot product':r'produto escalar', r'\bvectors?\b':r'vetor', r'\bmatri(x|ces)\b':r'matri(z|zes)', r'\bdeterminant':r'determinante',
 r'\bderivative':r'derivada', r'\bintegral\b':r'integral', r'\bquadratic':r'segundo grau|quadrátic', r'\bgerms?\b':r'germe|micróbio',
 r'\bfriction\b':r'atrito', r'\bdecomposers?\b':r'decompositor', r'\bphotosynthesis':r'fotossíntese', r'\bevaporat':r'evapor',
 r'\bcondens':r'condens', r'\bpedestrian':r'pedestre', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'ponteiro',
 r'\bcommon difference':r'razão', r'\bcommon ratio':r'razão', r'\bfractions?\b':r'fraç', r'\bequivalent fraction':r'equivalente',
 r'\bpercent(age)?s?\b|\bper cent':r'%|por cento|porcentage|percentual', r'\bprobabilit':r'probabilidade', r'\bright[- ]angled':r'retângulo',
 r'\bsquare root':r'raiz quadrada|raízes quadradas', r'\bremainder':r'resto', r'\bplace value':r'valor posicional|posição', r'\bmean\b(?! that| it| the| you| we)':r'média|signific|quer dizer',
 r'\bgradient\b':r'inclinação', r'\bfood chains?':r'cadeias? alimentar(es)?', r'\bhabitats?':r'hábitat',
 r'\bcompound interest':r'juros compostos', r'\bincome\b':r'renda|receita', r'\bexpenses?\b':r'despesa|gasto', r'\bbudget':r'orçamento',
 r'\bneeds and wants|\bwants\b':r'desejo', r'\blearners?\b':r'aluno|estudante|aprendiz', r'\bsimultaneous':r'simultâneas|sistema', r'\bmetres?\b':r'metro',
 r'\bspaced practice':r'prática espaçada', r'\bretrieval':r'recuperação|recuperar', r'\bformative':r'formativa', r'\btruth table':r'tabela-verdade',
 r'\bstatements?\b(?=.*(true|false|truth|logic|p\b))':r'proposiç|afirmaç', r'\bHCF\b|highest common factor':r'MDC|máximo divisor comum',
 r'\bLCM\b|lowest common multiple':r'MMC|mínimo múltiplo comum', r'\bvariance':r'variância', r'\beigenvalue':r'autovalor',
 r'\bdigits?\b':r'algarismo|dígito', r'\bforces?\b(?=.*(push|pull|newton|friction|gravity|motion|mass))':r'força', r'\bgravity\b':r'gravidade',
 r'\bmass\b':r'massa', r'\benergy\b':r'energia', r'\bcircuits?\b':r'circuito', r'\bbulbs?\b':r'lâmpada', r'\bweather\b':r'tempo|meteorol',
 r'\bclimate\b':r'clima', r'\bkey\b(?=.*(map|symbol))':r'legenda', r'\bcompass\b':r'bússola|rosa dos ventos', r'\bdenominators?\b':r'denominador|de baixo',
 r'\bmultipl(y|ication)\b':r'multiplic|vezes|×', r'\bsubtract':r'subtra|tire|menos|−', r'\bdivi(de|sion)\b':r'divi|repart|÷', r'\bmeltin?g?\b(?=.*(solid|liquid|ice|heat))':r'fus|derret',
 r'\btimes tables?\b':r'tabuada', r'\bnumber line':r'reta numérica', r'\bcarr(y|ied)\b(?=.*(\d|ten|digit|column|ones))':r'lev|vai', r'\bborrow\b(?=.*(\d|ten|digit|ones))':r'emprest|troc',
 r'\bcolumns?\b(?=.*(tens|ones|digit|place))':r'coluna', r'\bfair (coin|die|dice)':r'honest', r'\bheads\b':r'cara', r'\bfactoris':r'fator',
 r'\bsin\b':r'\bsen\b', r'\btan\b':r'\btg\b', r'\bopposite\b(?=.*(angle|side|hypotenuse|sin|tan))':r'oposto', r'\badjacent\b(?=.*(angle|side|hypotenuse|cos|tan))':r'adjacente',
 r'\brange\b(?=.*(largest|smallest|spread|data|variance))':r'amplitude', r'\bmode\b(?=.*(most|often|data|mean|median))':r'moda',
 r'\bsequence\b(?=.*(arithmetic|geometric))':r'progressão|sequência', r'\bfeed\b(?=.*(animal|farm|chicken|cow|livestock))':r'ração|aliment',
 r'\blivestock\b':r'gado|criaç|rebanho', r'\bcrops?\b':r'cultura|plantaç|colheita|lavoura', r'\bfirst aid\b':r'primeiros socorros', r'\bowl\b':r'coruja',
 r'\bspanner\b':r'chave de boca', r'\btorque\b':r'torque', r'\bfulcrum|\bpivot\b':r'fulcro|apoio|eixo|pivô', r'\bpiston':r'pistão', r'\bcrankshaft':r'virabrequim',
 r'\bclockwise\b':r'horário', r'\banticlockwise|counter-?clockwise':r'anti-horário',
}
n=0
for en,v in s.items():
    en0=en.partition('@')[0]; tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en0,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en0[:80],'|',tr[:110])
print(n)
