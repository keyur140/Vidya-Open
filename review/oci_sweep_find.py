import json, re
d = json.load(open('vidya/mt_review/oci.json'))['items']
P = {'thou': r'\d,\d{3}', 'pct': r'\d%', 'interes': r'[Ii]ntereso|[Ii]ntereza?j?n?\b', 'sharg': r'ŝarĝ', 'reago': r'\breag[oa]', 'quote': r"(?<![a-zA-Z(])'|'(?![a-zA-Z])|\"", 'suno': r'\bsuno|\bsunon|\bsuna\b', 'kerno': r'\bkern[oa]', 'societo': r'societ', 'ŝtato': r'ŝtat'}
for name, p in P.items():
    hits = [(k, v['tr']) for k, v in d.items() if re.search(p, v.get('tr', ''))]
    print(f'## {name} {len(hits)}')
    for k, t in hits: print(' ', k[:70], '|', t)
