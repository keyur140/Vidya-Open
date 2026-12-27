# throwaway: per course, every text that is not ready (no files written), and every dropped item
import sys, json
sys.path.insert(0, '/home/user/vidya-open')
from vidya import translate as TR
from scripts.languages.translate_starter import STARTER
eng = TR.Engine('afr_Latn'); pt = TR.PackTranslator(eng, True); lang = TR.LANGS['afr_Latn']
for n in STARTER:
    pack = json.load(open(f'/home/user/vidya-open/packs/{n}-en.json'))
    out, stats = TR.translate_pack(pack, pt, lang)
    seen = set()
    def walk(o):
        if isinstance(o, str):
            for s in TR.split_sentences(o):
                if TR.needs_translation(s) and s not in seen and s in pt.verdict and not pt.ready1(s):
                    seen.add(s); v = pt.verdict.get(s) or {}; print('  NOT READY', n, '|', s, '|', v.get('retry'), v.get('text'), v.get('slot'))
        elif isinstance(o, dict): [walk(x) for k, x in o.items() if k not in ('id', 'fact', 'type')]
        elif isinstance(o, list): [walk(x) for x in o]
    walk(pack['skills'])
    for s, so in zip(pack['skills'], out['skills']):
        kept = {i['id'] for i in so['items']}
        for it in s['items']:
            if it['id'] not in kept: print('  DROPPED', n, it['id'], it['prompt'][:70], '|', it['answer'])
    for so, s in zip(out['skills'], pack['skills']):
        tr = so.get('translation', {})
        if tr.get('status') != 'machine-ok':
            print('  FALLBACK', n, so['id'], tr.get('sentences_ok'), '/', tr.get('sentences'), 'items kept', len([1 for _ in so['items']]), 'of', len(s['items']))
