# Vidya Open — D61 step 1: extract word candidates from the Wikidata Lexemes dump (CC0).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""Reads data/_cache/wikidata/latest-lexemes.json.gz (downloaded from dumps.wikimedia.org,
which has no robots.txt limits; the live API and SPARQL are disallowed by robots.txt, so they
are never used). Writes a compact file of every lexeme that has a sense, in ALL languages:
id, lemma language, lemma, category, gender, senses (English gloss, linked item P5137,
translation links P5972). Grammar forms are kept for the 16 app languages + English.
Wikidata words are CANDIDATES only: nothing here is used until it passes the checks."""
import gzip, hashlib, json, sys, time
from pathlib import Path
import orjson

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "data" / "_cache" / "wikidata" / "latest-lexemes.json.gz"
OUT = ROOT / "data" / "_cache" / "wikidata" / "lexemes-compact.jsonl.gz"
REPORT = ROOT / "runs" / "engine" / "wd_lexemes_report.json"
APP = {"en", "gu", "hi", "bn", "ar", "zh", "zh-hans", "fr", "ha", "id", "ps", "pt", "fa", "prs", "ru", "es", "sw", "ur", "am"}


def ids(claims, p):
    return [c["mainsnak"]["datavalue"]["value"]["id"] for c in claims.get(p, []) if c["mainsnak"].get("datavalue")]


def main():
    t0 = time.time(); n = kept = 0
    per_lang, linked_lang = {}, {}
    with gzip.open(SRC, "rb") as f, gzip.open(OUT, "wb", compresslevel=5) as o:
        for line in f:
            line = line.strip().rstrip(b",")
            if len(line) < 3:
                continue
            e = orjson.loads(line); n += 1
            senses = []
            for s in e.get("senses") or []:
                c = s.get("claims") or {}
                g = s.get("glosses") or {}
                senses.append([s["id"], (g.get("en") or {}).get("value"), ids(c, "P5137"), ids(c, "P5972")])
            if not senses:
                continue
            lem = e.get("lemmas") or {}
            lang = next(iter(lem), None)
            if not lang:
                continue
            rec = {"id": e["id"], "l": lang, "lq": e.get("language"), "w": [v["value"] for v in lem.values()],
                   "c": e.get("lexicalCategory"), "g": ids(e.get("claims") or {}, "P5185"), "s": senses}
            if lang in APP or lang.split("-")[0] in APP:
                rec["f"] = [[next(iter(fm["representations"].values()))["value"], fm.get("grammaticalFeatures") or []]
                            for fm in e.get("forms") or [] if fm.get("representations")]
            o.write(orjson.dumps(rec) + b"\n"); kept += 1
            per_lang[lang] = per_lang.get(lang, 0) + 1
            if any(x[2] or x[3] for x in senses):
                linked_lang[lang] = linked_lang.get(lang, 0) + 1
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    rep = {"source": "https://dumps.wikimedia.org/wikidatawiki/entities/latest-lexemes.json.gz", "licence": "CC0 1.0",
           "sha256_dump": hashlib.sha256(SRC.read_bytes()).hexdigest(), "lexemes_read": n, "lexemes_with_senses": kept,
           "languages_with_senses": len(per_lang), "languages_with_linked_senses": len(linked_lang),
           "per_language": dict(sorted(per_lang.items(), key=lambda x: -x[1])), "linked_per_language": dict(sorted(linked_lang.items(), key=lambda x: -x[1])),
           "seconds": round(time.time() - t0, 1), "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)"}
    REPORT.write_text(json.dumps(rep, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in rep.items() if not k.endswith("language")}, indent=1))


if __name__ == "__main__":
    main()
