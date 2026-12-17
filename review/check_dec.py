# Harness helper: deterministic pre-check of review rewrites (same functions the pipeline uses). Usage: check_dec.py iso batch size file
import json, sys
sys.path.insert(0, "/home/user/work/vidya-open")
import os; os.chdir("/home/user/work/vidya-open")
from vidya.translate import SIGNS, symbols, structure, numbers, transliterations, missing_terms, load_terms, LANGS, PackTranslator
iso, b, size, f = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
q = json.load(open(f"runs/translate/review_queue/{iso}.json"))["items"][b * size:(b + 1) * size]
dec = json.load(open(f)); t = load_terms(iso); nllb = {v[0]: k for k, v in LANGS.items()}[iso]
class E: pass
pt = PackTranslator.__new__(PackTranslator); pt.e = E(); pt.e.nllb = nllb; pt.e.iso = iso
bad = 0
sys.path.insert(0, '/home/user/work/review/ortho'); import ortho as _o
SKIP = ('mixed-script-word', 'word-final-virama')
for k, d in dec.items():
    en = q[int(k)]["en"]; tr = d if isinstance(d, str) else d["tr"]
    subs = {u.split("-en:")[0] for u in q[int(k)].get("used_in", [])}; pt.subject = subs.pop() if len(subs) == 1 else ""
    errs = []
    if numbers(en) != numbers(tr): errs.append("t1")
    if not (all(en.count(c) == tr.count(c) for c in SIGNS) and symbols(en) == symbols(tr) and structure(en) == structure(tr)): errs.append("t2")
    if not pt.pure(en, tr): errs.append("pure")
    tl = transliterations(en, tr, t.get("loanwords", []), tuple(t.get("native_words", []))) if not nllb.endswith("_Latn") else []
    if tl: errs.append("translit " + ",".join(tl))
    mt = missing_terms(en, tr, t.get("terms", {}), "")
    if mt: errs.append("terms " + ",".join(mt))
    oe = [e for e in _o.check(iso, tr) if not e.startswith(SKIP)]
    if oe: errs.append("ortho " + ",".join(oe))
    if errs: bad += 1; print(k, errs, "|", en, "|", tr)
print(f"{len(dec)} rewrites, {bad} fail deterministic checks")
