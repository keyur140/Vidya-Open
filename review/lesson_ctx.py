# Context notes for a blind lesson audit (any language): where a short English string, a definition or an activity sentence
# is used in the English packs, so a grader does not have to guess (diagram label, word card, answer choice, title ...).
# The note is shown in front of the English in the blind file only; keys and records keep the plain English.
import json, glob, re
V = '/home/user/work/vidya-open/'
SVG_TEXT = re.compile(r"(<(?:text|tspan|title)\b[^>]*>)([^<>]+)(?=<)")
SVG_LABEL = re.compile(r'(aria-label=")([^"]+)(")')
SPLIT = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9“"\'(])')
def build():
    C = {}
    def add(s, note):
        if isinstance(s, str) and s.strip() and s not in C: C[s] = note
    for f in sorted(glob.glob(V + 'app/packs/*-en.json')):
        d = json.load(open(f, encoding='utf-8'))
        for sk in d['skills']:
            t = sk.get('title', sk['id'])
            vis = sk.get('visual', '') or ''
            labels = [re.sub(r'<[^>]+>', '', m) for m in re.findall(r'<text[^>]*>(.*?)</text>', vis, flags=re.S)]
            for l in labels: add(l, f'[diagram label in the lesson “{t}”; its labels: {" | ".join(labels)}] ')
            for m in SVG_TEXT.finditer(vis):                      # pieces the translator sees (inside <tspan>, e.g. code words)
                add(m.group(2).strip(), f'[a piece of text in a picture in the lesson “{t}”; the picture\'s text: {" | ".join(labels)}] ')
            for m in SVG_LABEL.finditer(vis): add(m.group(2), f'[picture description for screen readers in the lesson “{t}”] ')
            for g in sk.get('glossary', []):
                add(g['term'], f'[word card in the lesson “{t}”; meaning: {g["definition"]}] ')
                add(g['definition'], f'[definition of the word card “{g["term"]}”; a quiz asks which word has this meaning, so the definition must not contain that word] ')
            add(t, '[lesson title] ')
            for o in sk.get('objectives', []) or []: add(o, f'[lesson goal of “{t}”] ')
            for it in sk.get('items', []) or []:
                p = it.get('prompt', '')
                for ch in it.get('choices', []) or []: add(ch, f'[answer choice in “{t}” for the question: {p}] ')
                for a in it.get('alts', []) or []: add(a, f'[accepted answer in “{t}” for: {p}] ')
                if isinstance(it.get('answer'), str): add(it['answer'], f'[answer in “{t}” for: {p}] ')
            ex = sk.get('example') or {}
            for st in ex.get('steps', []) or []: add(st, f'[worked-example step in “{t}”; question: {ex.get("q")}] ')
            if ex.get('a'): add(ex['a'], f'[worked-example answer in “{t}”; question: {ex.get("q")}] ')
            for k in ('activity',):
                txt = sk.get(k)
                if isinstance(txt, str):
                    parts = SPLIT.split(txt)
                    if len(parts) > 1:
                        for s in parts: add(s, f'[one sentence of an activity in “{t}”; whole activity: {txt}] ')
    return C
def note(C, en):
    n = C.get(en)
    if not n: return ''
    short = len(en.split()) <= 4 and not en.rstrip().endswith(('.', '?', '!'))
    keep = short or n.startswith(('[definition', '[one sentence', '[worked-example'))
    return n if keep else ''
