import json, re, collections
st = json.load(open('vidya/mt_review/oci.json'))['items']
F = re.compile(r'^(Fill the gap:|That is the meaning of|Which word means:|What does )')
cards = {k: v['tr'] for k, v in st.items() if '@' not in k and len(k.split()) <= 2 and not F.match(k) and re.fullmatch(r"[A-Za-z][A-Za-z\- ]+", k) and len(v['tr'].split()) <= 3}
sents = [(k, v['tr']) for k, v in st.items() if len(k.split()) >= 4 and not F.match(k)]
def stem(t):
    w = max(t.split(), key=len).lower()
    w = re.sub(r'(ojn|oj|on|ajn|aj|an|o|a|e|i|u|as|is|os)$', '', w)
    return w if len(w) >= 3 else None
out = []
for w, t in cards.items():
    s = stem(t)
    if not s: continue
    hits = [(e, tr) for e, tr in sents if re.search(r'\b' + re.escape(w) + r'\b', e, re.I)]
    if len(hits) < 2: continue
    miss = [(e, tr) for e, tr in hits if s not in tr.lower()]
    if len(miss) / len(hits) >= 0.5:
        out.append((w, t, len(hits), len(miss), miss[:2]))
out.sort(key=lambda x: -x[3])
for w, t, n, m, ex in out: print(f'{w}={t} {m}/{n} | ' + ' || '.join(f'{e[:60]} -> {tr[:70]}' for e, tr in ex))
print(len(out))
