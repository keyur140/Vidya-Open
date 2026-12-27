# Swedish check of 27 Dec 2026 (kept for the record): for every quiz item the Swedish build drops, say which text is not ready (no files written)
import sys, json
sys.path.insert(0, '/home/user/vidya-open')
from vidya import translate as TR
from scripts.languages.translate_starter import STARTER
eng = TR.Engine('swe_Latn'); pt = TR.PackTranslator(eng, True); lang = TR.LANGS['swe_Latn']
res = []
for n in STARTER:
    pack = json.load(open(f'/home/user/vidya-open/packs/{n}-en.json'))
    out, stats = TR.translate_pack(pack, pt, lang)
    for s, so in zip(pack['skills'], out['skills']):
        kept = {i['id'] for i in so['items']}
        for it in s['items']:
            if it['id'] in kept: continue
            bad = []
            for x in [it.get('prompt'), str(it.get('answer'))] + list(it.get('choices') or []) + list(it.get('alts') or []):
                if isinstance(x, str) and TR.needs_translation(x) and not pt.ok(x):
                    bad.append((x, [(ss, (pt.verdict.get(ss) or {}).get('retry'), (pt.verdict.get(ss) or {}).get('text')) for ss in TR.split_sentences(x) if TR.needs_translation(ss) and not pt.ready1(ss)]))
            res.append({'pack': n, 'skill': s['id'], 'id': it['id'], 'type': it['type'], 'gap': 'fact' in it, 'not_ready': bad,
                        'answer_t': pt.T(str(it.get('answer'))), 'fact_t': (so['facts'][it['fact']] if 'fact' in it else None)})
json.dump(res, open('/home/user/work/gapnotes/dbg/drops.json', 'w'), ensure_ascii=False, indent=1)
print(len(res))
