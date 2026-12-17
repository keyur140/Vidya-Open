# Vidya Open — D61: sentence review batches (show a batch; record the reviewer's decisions).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""show <iso> <batch> [size]  -> prints 'n | English | translation' for one batch of the review queue
apply <iso> <batch> <decisions.json> [size] -> every sentence of the batch gets a decision: 'rewritten' (with the new text
and a reason) if listed in decisions.json, otherwise 'confirmed' for the exact text shown. Saved in vidya/mt_review/<iso>.json
with the reviewer ('AI (Claude), not a native speaker'), the date and the SHA-256 of English and translation."""
import datetime, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
Q = lambda iso: json.loads((ROOT / "runs" / "translate" / "review_queue" / f"{iso}.json").read_text(encoding="utf-8"))["items"]
H = lambda t: hashlib.sha256(t.encode("utf-8")).hexdigest()


def batch(iso, b, size):
    q = Q(iso)
    return q[b * size:(b + 1) * size], len(q)


def show(iso, b, size=150):
    items, n = batch(iso, b, size)
    print(f"# batch {b} of {(n + size - 1) // size} ({len(items)} items)")
    for i, x in enumerate(items):
        print(f"{i} | {x['en']} | {x['tr']}")


def apply(iso, b, dec_file, size=150):
    items, _ = batch(iso, b, size)
    dec = json.loads(Path(dec_file).read_text(encoding="utf-8"))
    f = ROOT / "vidya" / "mt_review" / f"{iso}.json"
    store = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {
        "language": iso, "reviewer": "AI (Claude), not a native speaker", "rule": "each sentence compared with the English; wrong meaning, term, number, formula or grammar that changes meaning -> rewritten; a rewrite must pass every automatic check again (D61)",
        "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)", "items": {}}
    today = datetime.date.today().isoformat()
    nr = 0
    for i, x in enumerate(items):
        d = dec.get(str(i))
        if d:
            tr, why = (d, "") if isinstance(d, str) else (d["tr"], d.get("why", ""))
            store["items"][x["en"]] = {"status": "rewritten", "tr": tr, "was": x["tr"], "reason": why, "batch": b, "date": today,
                                       "sha256_en": H(x["en"]), "sha256_tr": H(tr)}
            nr += 1
        else:
            store["items"][x["en"]] = {"status": "confirmed", "tr": x["tr"], "batch": b, "date": today, "sha256_en": H(x["en"]), "sha256_tr": H(x["tr"])}
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(store, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"batch {b}: {len(items)} reviewed, {nr} rewritten, store now {len(store['items'])}")


if __name__ == "__main__":
    cmd, iso, b = sys.argv[1], sys.argv[2], int(sys.argv[3])
    if cmd == "show":
        show(iso, b, int(sys.argv[4]) if len(sys.argv) > 4 else 150)
    else:
        apply(iso, b, sys.argv[4], int(sys.argv[5]) if len(sys.argv) > 5 else 150)
