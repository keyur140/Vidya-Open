import json,re,sys
s=json.load(open('/home/user/work/vidya-open/vidya/mt_review/fra.json'))['items']
R={r'\bhypotenuse':r'hypoténuse', r'\bperimeter':r'périmètre', r'\bdenominator':r'dénominateur', r'\bnumerator':r'numérateur',
 r'\bprime numbers?\b|\bis prime\b|\bprimes\b':r'premier', r'\bmedian\b':r'médiane', r'\bstandard deviation':r'écart-type',
 r'\bdot product':r'produit scalaire', r'\bvectors?\b':r'vecteur', r'\bmatri(x|ces)\b':r'matrice', r'\bdeterminant':r'déterminant',
 r'\bderivative':r'dérivée', r'\bintegral\b':r'intégrale', r'\bquadratic':r'second degré', r'\bgerms?\b':r'microbe',
 r'\bfriction\b':r'frottement', r'\bdecomposers?\b':r'décomposeur', r'\bphotosynthesis':r'photosynthèse', r'\bevaporat':r'évapor',
 r'\bcondens':r'condens', r'\bpedestrian':r'piéton', r'\b(hour|minute) hand|\blong hand|\bshort hand':r'aiguille',
 r'\bcommon difference':r'raison', r'\bcommon ratio':r'raison', r'\bfractions?\b':r'fraction', r'\bequivalent fraction':r'équivalent',
 r'\bpercent(age)?s?\b|\bper cent':r'pourcent|%|pour cent', r'\bprobabilit':r'probabilit', r'\bright[- ]angled':r'rectangle',
 r'\bsquare root':r'racine carrée', r'\bremainder':r'reste', r'\bplace value':r'valeur de position|position', r'\bmean\b(?! that| it| the| you| we)':r'moyenne|signifi|veut dire',
 r'\bgradient\b':r'pente|coefficient directeur', r'\bfood chain':r'chaîne alimentaire', r'\bhabitat':r'habitat|milieu',
 r'\bcompound interest':r'intérêts composés', r'\bincome\b':r'revenu|recette', r'\bexpenses?\b':r'dépense', r'\bbudget':r'budget',
 r'\bneeds and wants|\bwants\b':r'envie', r'\blearners?\b':r'apprenant|élève', r'\bsimultaneous':r'système', r'\bmetre':r'mètre',
 r'\bspaced practice':r'pratique espacée', r'\bretrieval':r'récupération', r'\bformative':r'formative', r'\bfair (dice|die|coin)':r'équilibré',
 r'\btruth table':r'table de vérité', r'\bstatement':r'proposition|affirmation|énoncé|déclar|phrase'}
n=0
for en,v in s.items():
    tr=v.get('tr') or ''
    for e,want in R.items():
        if re.search(e,en,re.I) and not re.search(want,tr,re.I):
            n+=1; print(e[:22],'|',en[:80],'|',tr[:110])
print(n)
