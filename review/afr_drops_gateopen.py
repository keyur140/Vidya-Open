# throwaway: which quiz items would still be dropped if the audit gate were open (simulated in memory only; no files written)
import sys, json
sys.path.insert(0, '/home/user/vidya-open')
from vidya import translate as TR
from scripts.languages.translate_starter import STARTER
TR.gated_release_ok = lambda iso, s=None, text=None: True
eng = TR.Engine('afr_Latn'); pt = TR.PackTranslator(eng, True); lang = TR.LANGS['afr_Latn']
res = []; off = [0, 0]
for n in STARTER:
    pack = json.load(open(f'/home/user/vidya-open/packs/{n}-en.json'))
    out, stats = TR.translate_pack(pack, pt, lang)
    off[0] += stats['lessons_offered']; off[1] += stats['lessons']
    for s, so in zip(pack['skills'], out['skills']):
        if so.get('translation', {}).get('status') != 'machine-ok':
            print('FALLBACK', n, s['id'], so['translation'].get('sentences_ok'), '/', so['translation'].get('sentences'))
        kept = {i['id'] for i in so['items']}
        for it in s['items']:
            if it['id'] in kept: continue
            bad = []
            for x in [it.get('prompt'), str(it.get('answer'))] + list(it.get('choices') or []) + list(it.get('alts') or []):
                if isinstance(x, str) and TR.needs_translation(x) and not pt.ok(x):
                    bad.append(x)
            ft = so['facts'][it['fact']] if 'fact' in it and so.get('translation', {}).get('status') == 'machine-ok' else None
            print('DROP', n, s['id'], it['id'], '|', it['prompt'][:80], '|', it.get('answer'), '| T(ans)=', pt.T(str(it.get('answer'))), '| fact_t=', ft, '| not ok:', bad)
print('offered', off)
