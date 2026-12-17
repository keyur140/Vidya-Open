# Vidya Open — D61 step 3: Wikidata word CANDIDATES for each concept, in every language.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""Links each concept to English lexeme senses (exact lemma, or singular form), then collects,
in ALL languages, lexemes whose sense names the same Wikidata item (P5137) or is a
translation (P5972, either direction). Each candidate keeps its route, the English sense
gloss (used later to pick the sense that fits the subject) and grammar data (gender, forms).
Candidates are NOT accepted words: vidya/engine/lexicon.py gates them."""
import gzip, json
from collections import defaultdict
from pathlib import Path
import orjson

ROOT = Path(__file__).resolve().parents[2]
CMP = ROOT / "data" / "_cache" / "wikidata" / "lexemes-compact.jsonl.gz"
CON = ROOT / "data" / "engine" / "concepts.json"
OUT = ROOT / "data" / "engine" / "candidates.json.gz"
REP = ROOT / "runs" / "engine" / "candidates_report.json"
APP16 = {"guj": "gu", "hin": "hi", "ben": "bn", "arb": "ar", "cmn": "zh", "fra": "fr", "hau": "ha", "ind": "id",
         "pbt": "ps", "por": "pt", "prs": "fa", "rus": "ru", "spa": "es", "swh": "sw", "urd": "ur", "amh": "am"}


def forms_of(en: str) -> list[str]:
    w = en.lower()
    out = [w]
    if w.endswith("ies"):
        out.append(w[:-3] + "y")
    if w.endswith("es"):
        out.append(w[:-2])
    if w.endswith("s") and not w.endswith("ss"):
        out.append(w[:-1])
    return out


def main():
    concepts = json.loads(CON.read_text(encoding="utf-8"))["concepts"]
    recs = [orjson.loads(x) for x in gzip.open(CMP, "rb")]
    en_by = defaultdict(list)
    for r in recs:
        if r["l"] == "en":
            for w in r["w"]:
                en_by[w.lower()].append(r)
    # concept -> English senses
    csense = {}
    for c in concepts:
        ss = []
        for w in forms_of(c["en"]):
            for r in en_by.get(w, []):
                for sid, gl, items, tr in r["s"]:
                    ss.append({"sense": sid, "gloss": gl, "items": items, "tr": tr, "cat": r["c"]})
            if ss:
                break
        csense[c["id"]] = ss
    sense2c = defaultdict(set); item2c = defaultdict(set)
    for cid, ss in csense.items():
        for s in ss:
            sense2c[s["sense"]].add((cid, s["sense"]))
            for q in s["items"]:
                item2c[q].add((cid, s["sense"]))
            for t in s["tr"]:
                sense2c[t].add((cid, s["sense"]))           # English sense -> its listed translation sense
    cand = defaultdict(lambda: defaultdict(list))            # cid -> lang -> [candidate]
    for r in recs:
        if r["l"] == "en":
            continue
        for sid, gl, items, tr in r["s"]:
            hits = set()
            for q in items:
                hits |= {(cid, es, "item") for cid, es in item2c.get(q, ())}
            hits |= {(cid, es, "translation") for cid, es in sense2c.get(sid, ())}
            for t in tr:
                hits |= {(cid, es, "translation") for cid, es in sense2c.get(t, ()) if es == t}
            for cid, es, route in hits:
                cand[cid][r["l"]].append({"lexeme": r["id"], "sense": sid, "words": r["w"], "route": route, "en_sense": es,
                                          "cat": r["c"], "gender": r["g"], "forms": r.get("f")})
    out = {"concepts": {cid: {"en_senses": csense[cid], "candidates": {l: v for l, v in cand[cid].items()}} for cid in csense},
           "licence": "CC0 1.0 (Wikidata)", "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)"}
    with gzip.open(OUT, "wt", encoding="utf-8") as o:
        json.dump(out, o, ensure_ascii=False)
    langs = defaultdict(int)
    for cid in cand:
        for l in cand[cid]:
            langs[l] += 1
    rep = {"concepts": len(concepts), "concepts_with_english_sense": sum(1 for v in csense.values() if v),
           "concepts_with_any_candidate": sum(1 for c in cand if cand[c]),
           "languages_with_any_candidate": len(langs), "languages_with_100plus_concepts": sum(1 for v in langs.values() if v >= 100),
           "app16_coverage": {iso: langs.get(code, 0) + (langs.get("zh-hans", 0) if code == "zh" else 0) for iso, code in APP16.items()},
           "top_languages": dict(sorted(langs.items(), key=lambda x: -x[1])[:40])}
    REP.parent.mkdir(parents=True, exist_ok=True)
    REP.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(rep, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
