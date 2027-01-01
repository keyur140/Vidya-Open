import json, sys, re
fl = json.load(open('/home/user/vidya-open/runs/translate/failed/epo.json'))['items']
n = int(sys.argv[1]); F = re.compile(r'^(Fill the gap:|That is the meaning of “|Which word means:|What does “)')
for i, x in enumerate(fl[n*100:(n+1)*100]):
    if F.match(x['en']): continue
    u = sorted({c.split(':')[0].replace('-en', '') + ':' + c.split(':')[1] for c in x.get('used_in', [])})[:3]
    print(i, '|', x['en'], '|', x.get('machine'), '|', ' '.join(u))
