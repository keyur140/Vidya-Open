# Vidya Open — D61 step 5: gate Wikidata word candidates into a checked word list per language.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""For each course concept:
1. Sense choice (margin rule). English senses that name the same Wikidata item are merged.
   Each merged sense is scored by LaBSE similarity between its English gloss and our own
   glossary definition (or "<subject>: <term>" when there is none). Taken if
   (a) every close sense gives the same word in the target language, or
   (b) best >= FLOOR and best - second >= MARGIN. Otherwise skipped and logged.
2. Gate: the chosen sense's words go through the same checks as any draft
   (pt._check_draft: numbers, symbols, script purity, transliteration/loanword, round trip /
   WordNet / calibrated LaBSE) AND must agree with NLLB (equal to NLLB's own translation or one of
   its n-best): two independent sources. A word that passes the checks but has no NLLB agreement
   is logged as single-source, not used (first run showed WordNet accepting "Stop" -> અંત).
Output: vidya/lexicon/<iso>.json (accepted words with route + proof) and
runs/engine/sense_skips.json / runs/engine/lexicon_<iso>.json."""
import gzip, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAND = ROOT / "data" / "engine" / "candidates.json.gz"
CON = ROOT / "data" / "engine" / "concepts.json"
LEX = ROOT / "vidya" / "lexicon"
RUN = ROOT / "runs" / "engine"
FLOOR, MARGIN = 0.30, 0.05            # D61 sense rule (used only when 2+ senses have words); every skip is logged with its scores
WD = {"guj": ["gu"], "hin": ["hi"], "ben": ["bn"], "arb": ["ar"], "cmn": ["zh", "zh-hans", "cmn"], "fra": ["fr"], "hau": ["ha"],
      "ind": ["id"], "pbt": ["ps"], "por": ["pt"], "prs": ["prs", "fa-af", "fa"], "rus": ["ru"], "spa": ["es"], "swh": ["sw"],
      "urd": ["ur"], "amh": ["am"]}
NLLB = {"guj": "guj_Gujr", "hin": "hin_Deva", "ben": "ben_Beng", "arb": "arb_Arab", "cmn": "zho_Hans", "fra": "fra_Latn",
        "hau": "hau_Latn", "ind": "ind_Latn", "pbt": "pbt_Arab", "por": "por_Latn", "prs": "prs_Arab", "rus": "rus_Cyrl",
        "spa": "spa_Latn", "swh": "swh_Latn", "urd": "urd_Arab", "amh": "amh_Ethi"}


def choose_sense(c: dict, info: dict, codes: list[str]):
    from vidya.translate import labse_scores
    merged = {}
    for s in info["en_senses"]:
        k = tuple(sorted(s["items"])) or (s["sense"],)
        merged.setdefault(k, {"senses": [], "gloss": s["gloss"] or ""})["senses"].append(s["sense"])
    words = {}
    for code in codes:
        for cand in info["candidates"].get(code, []):
            for k, m in merged.items():
                if cand["en_sense"] in m["senses"]:
                    words.setdefault(k, []).append(cand)
    keys = [k for k in merged if words.get(k)]
    if not keys:
        return None, {"reason": "no candidate in this language"}
    ref = c.get("definition") or f"{c['subject']}: {c['en']}"
    sc = labse_scores([(ref, merged[k]["gloss"] or c["en"]) for k in keys])
    ranked = sorted(zip(keys, (float(x) for x in sc)), key=lambda x: -x[1])
    best, b = ranked[0]
    second = ranked[1][1] if len(ranked) > 1 else -1.0
    close = [k for k, v in ranked if b - v < MARGIN]
    wsets = [frozenset(w for cnd in words[k] for w in cnd["words"]) for k in close]
    detail = {"scores": [[merged[k]["gloss"], round(v, 3)] for k, v in ranked], "floor": FLOOR, "margin": MARGIN}
    if len(ranked) == 1:
        return words[best], {**detail, "rule": "only one sense has words in this language (no ambiguity)"}
    if len(close) > 1 and len(set(wsets)) == 1:
        return words[best], {**detail, "rule": "close senses give the same word"}
    if b >= FLOOR and b - second >= MARGIN:
        return words[best], {**detail, "rule": "best sense clears floor and margin"}
    return None, {**detail, "reason": "ambiguous or below floor"}


def main(iso: str):
    from vidya.translate import Engine, PackTranslator
    concepts = {c["id"]: c for c in json.loads(CON.read_text(encoding="utf-8"))["concepts"]}
    cand = json.loads(gzip.open(CAND, "rt", encoding="utf-8").read())["concepts"]
    pt = PackTranslator(Engine(NLLB[iso]))
    skips, todo = [], []
    for cid, info in cand.items():
        c = concepts[cid]
        chosen, why = choose_sense(c, info, WD[iso])
        if chosen is None:
            if why.get("reason") != "no candidate in this language":
                skips.append({"concept": cid, "en": c["en"], **why})
            continue
        for w in dict.fromkeys(w for cnd in chosen for w in cnd["words"]):
            todo.append((cid, c, w, chosen, why))
    pt.subject = ""
    pairs = [(c["en"], w) for _, c, w, _, _ in todo]
    checks = pt._check_draft(pairs) if pairs else []
    pt.e.forward([p[0] for p in pairs]); pt.e.forward_nbest([p[0] for p in pairs])
    lex, rows = {}, []
    for (cid, c, w, chosen, why), chk in zip(todo, checks):
        nllb = {pt.e.cache["fwd"].get(c["en"])} | set(pt.e.cache.get("fwdn", {}).get(c["en"], []))
        agree = w in nllb
        lx = next(x for x in chosen if w in x["words"])
        row = {"concept": cid, "en": c["en"], "word": w, "ok": bool(chk["ok"]) and agree, "passed_checks": bool(chk["ok"]), "agrees_with_nllb": agree,
               "check": chk.get("check") or ("round trip" if chk["ok"] else "failed"), "lexeme": lx["lexeme"], "sense": lx["sense"],
               "gender": lx["gender"], "sense_rule": why.get("rule")}
        rows.append(row)
        if row["ok"]:
            lex.setdefault(cid, []).append({k: row[k] for k in ("word", "agrees_with_nllb", "check", "lexeme", "sense", "gender")})
    LEX.mkdir(parents=True, exist_ok=True)
    (LEX / f"{iso}.json").write_text(json.dumps({"language": iso, "source": "Wikidata Lexemes (CC0), gated by the D60/D61 checks",
        "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "words": lex}, ensure_ascii=False, indent=1), encoding="utf-8")
    RUN.mkdir(parents=True, exist_ok=True)
    sk = RUN / "sense_skips.json"
    allsk = json.loads(sk.read_text(encoding="utf-8")) if sk.exists() else {}
    allsk[iso] = skips
    sk.write_text(json.dumps(allsk, ensure_ascii=False, indent=1), encoding="utf-8")
    rep = {"language": iso, "candidate_words": len(rows), "accepted": sum(r["ok"] for r in rows),
           "passed_checks_but_single_source": sum(r["passed_checks"] and not r["agrees_with_nllb"] for r in rows),
           "rejected": sum(not r["ok"] for r in rows), "concepts_with_word": len(lex), "senses_skipped": len(skips),
           "floor": FLOOR, "margin": MARGIN, "rows": rows}
    (RUN / f"lexicon_{iso}.json").write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    pt.e.save()
    print({k: v for k, v in rep.items() if k != "rows"})


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "guj")
