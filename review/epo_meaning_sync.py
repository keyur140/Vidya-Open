# Propose 'That is the meaning of “W”.' texts from the card words in the store (course keys first). Prints flags; writes decisions/epo_meaning.json
import json, re
led = json.load(open('runs/translate/ledger/epo.json'))['ledger']
st = json.load(open('vidya/mt_review/epo.json'))['items']
out = {}; flags = []
for en, v in led.items():
    m = re.fullmatch(r'That is the meaning of “(.+)”\.', en)
    if not m: continue
    w = m.group(1)
    subs = sorted({u.split('-en:')[0] for u in v.get('used_in', [])})
    cands = {}
    for s in subs:
        t = (st.get(f'{w}@{s}') or st.get(w) or {}).get('tr')
        cands[s] = t
    vals = set(cands.values())
    if None in vals or len(vals) != 1: flags.append((en, cands)); continue
    card = vals.pop()
    new = f'Tio estas la signifo de la vorto “{card}”.'
    cur = (st.get(en) or {}).get('tr') or v.get('text')
    if new != cur: out[en] = {'tr': new, 'why': 'Feedback line uses the reviewed card word', 'revised': 'unreviewed review'}
print(len(out), 'to change;', len(flags), 'flags')
for f in flags: print('FLAG', f)
json.dump(out, open('/home/user/work/review/decisions/epo_meaning.json', 'w'), ensure_ascii=False, indent=1)
