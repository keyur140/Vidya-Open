# Harness helper: review every interface string of one language (D61, 3 Dec 2026).
# show:  uirev.py iso show <chunk> [size]        -> 'n | English | translation' (strings sorted by English)
# apply: uirev.py iso apply <chunk> dec.json [size]  dec = {"n": {"tr":..., "why":...}}; others in the chunk -> confirmed
import json, sys, hashlib, datetime
from pathlib import Path
R = Path("/home/user/work/vidya-open")
iso, cmd, ch = sys.argv[1], sys.argv[2], int(sys.argv[3])
ui = json.loads((R / f"app/data/ui/{iso}.json").read_text(encoding="utf-8"))
items = sorted(ui["strings"].items())
H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest()
if cmd == "show":
    size = int(sys.argv[4]) if len(sys.argv) > 4 else 100
    part = items[ch * size:(ch + 1) * size]
    print(f"# chunk {ch} of {(len(items) + size - 1) // size} ({len(part)})")
    for i, (k, v) in enumerate(part):
        print(f"{i} | {k} | {v}")
else:
    dec = json.loads(Path(sys.argv[4]).read_text(encoding="utf-8")); size = int(sys.argv[5]) if len(sys.argv) > 5 else 100
    part = items[ch * size:(ch + 1) * size]
    f = R / f"vidya/mt_review/{iso}-ui.json"
    st = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"language": iso, "kind": "interface strings",
        "reviewer": "AI (Claude), not a native speaker", "rule": "each interface string compared with the English; wrong meaning, wrong word, broken placeholder or grammar -> rewritten; a rewrite must pass the deterministic checks and the meaning check, or a blind audit (D61)",
        "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "items": {}}
    today = datetime.date.today().isoformat(); nr = 0
    for i, (k, v) in enumerate(part):
        d = dec.get(str(i))
        if d:
            st["items"][k] = {"status": "rewritten", "tr": d["tr"], "was": v, "reason": d.get("why", ""), "chunk": ch, "date": today, "sha256_en": H(k), "sha256_tr": H(d["tr"])}; nr += 1
        elif k not in st["items"] or st["items"][k]["status"] != "rewritten":
            st["items"][k] = {"status": "confirmed", "tr": v, "chunk": ch, "date": today, "sha256_en": H(k), "sha256_tr": H(v)}
    f.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"chunk {ch}: {len(part)} reviewed, {nr} rewritten, store {len(st['items'])}")
