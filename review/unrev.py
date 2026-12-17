# Review chunk of unreviewed ledger sentences (not in store, never queued).
# Usage: unrev.py iso listfile chunk size dec.json [--apply]   dec = {"<index>": {"tr","why"}}; items not in dec are confirmed as they are.
import json, sys, subprocess, datetime, hashlib, os
iso, lf, ch, size, df = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]; apply = "--apply" in sys.argv
todo = json.load(open(lf, encoding="utf-8"))[ch*size:(ch+1)*size]
dec = json.load(open(df, encoding="utf-8"))
rev = {todo[int(i)][0]: v for i, v in dec.items()}
tmp = df.replace(".json", "_rev.json"); json.dump(rev, open(tmp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
r = subprocess.run([sys.executable, "/home/user/work/review/revise.py", iso, tmp, "--add"] + (["--apply"] if apply else []), capture_output=True, text=True)
print(r.stdout[-3000:], r.stderr[-2000:])
if apply and "applied" in r.stdout.splitlines()[-1]:
    os.chdir("/home/user/work/vidya-open"); sf = f"vidya/mt_review/{iso}.json"; st = json.load(open(sf, encoding="utf-8"))
    H = lambda s: hashlib.sha256(s.encode("utf-8")).hexdigest(); n = 0
    for i, (en, tr) in enumerate(todo):
        if str(i) in dec or en in st["items"]: continue
        st["items"][en] = {"status": "confirmed", "tr": tr, "batch": f"unreviewed-{ch}", "date": datetime.date.today().isoformat(), "sha256_en": H(en), "sha256_tr": H(tr)}; n += 1
    json.dump(st, open(sf, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("confirmed", n, "store now", len(st["items"]))
