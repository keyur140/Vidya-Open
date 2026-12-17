# Harness helper: revise review-store items by English key (after an audit), with the same deterministic checks as check_dec.
# Usage: revise.py iso file.json [--apply]   file = {english: {"tr": ..., "why": ...}}
import json, sys, datetime, hashlib
sys.path.insert(0, "/home/user/work/vidya-open")
import os; os.chdir("/home/user/work/vidya-open")
from vidya.translate import SIGNS, symbols, structure, numbers, transliterations, missing_terms, load_terms, LANGS, PackTranslator
iso, f = sys.argv[1], sys.argv[2]; apply = "--apply" in sys.argv; add = "--add" in sys.argv
led = json.load(open(f"runs/translate/ledger/{iso}.json", encoding="utf-8"))["ledger"] if add else {}
sys.path.insert(0, "/home/user/work/review/ortho"); import ortho as _o
dec = json.load(open(f, encoding="utf-8")); FAILED = {x["en"]: x["machine"] for x in json.load(open(f"runs/translate/failed/{iso}.json", encoding="utf-8"))["items"]} if add else {}; t = load_terms(iso); nllb = {v[0]: k for k, v in LANGS.items()}[iso]
sf = f"vidya/mt_review/{iso}.json"; store = json.load(open(sf, encoding="utf-8"))
class E: pass
pt = PackTranslator.__new__(PackTranslator); pt.e = E(); pt.e.nllb = nllb; pt.e.iso = iso; pt.subject = ""
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
bad = 0; miss = 0
for en, d in dec.items():
    tr = d["tr"]; key = en; en = key.partition("@")[0]; old = store["items"].get(key) or store["items"].get(en)   # 'word@course' = course-only decision
    if old is None and add and en in led and led[en].get("text"): old = {"tr": led[en]["text"], "batch": "added"}
    if old is None and add and en in FAILED: old = {"tr": FAILED[en], "batch": "added-failed"}
    if old is None: miss += 1; print("NOT IN STORE |", en); continue
    errs = []
    if numbers(en) != numbers(tr): errs.append("t1")
    if not (all(en.count(c) == tr.count(c) for c in SIGNS) and symbols(en) == symbols(tr) and structure(en) == structure(tr)): errs.append("t2")
    if not pt.pure(en, tr): errs.append("pure")
    tl = transliterations(en, tr, t.get("loanwords", []), tuple(t.get("native_words", []))) if not nllb.endswith("_Latn") else []
    if tl: errs.append("translit " + ",".join(tl))
    mt = missing_terms(en, tr, t.get("terms", {}), "")
    if mt: errs.append("terms " + ",".join(mt))
    oe = [e for e in _o.check(iso, tr) if not e.startswith(("mixed-script-word", "word-final-virama"))]
    if oe: errs.append("ortho " + ",".join(oe))
    if errs: bad += 1; print(errs, "|", en, "|", tr); continue
    if apply:
        store["items"][key] = {"status": "rewritten", "tr": tr, "was": old.get("was", old["tr"]), "reason": d.get("why", ""), "batch": old.get("batch"),
                              "date": datetime.date.today().isoformat(), "sha256_en": H(en), "sha256_tr": H(tr), "revised": d.get("revised", "after audit")}
print(f"{len(dec)} revisions, {bad} fail checks, {miss} not in store")
if apply and not bad and not miss:
    json.dump(store, open(sf, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("applied")
elif apply: print("NOT applied (fix failures first)")
