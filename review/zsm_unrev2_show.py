# Harness helper: show chunk N of the Standard Malay unreviewed list; gap sentences get their answer and its Standard Malay word.
import json, sys
sys.path.insert(0, "/home/user/vidya-open"); sys.path.insert(0, "/home/user/vidya-open/scripts/languages")
import vidya.translate as T
from translate_starter import STARTER
R = json.load(open("/home/user/vidya-open/vidya/mt_review/zsm.json", encoding="utf-8"))["items"]
A = {}
for n in STARTER:
    pk = json.loads((T.ROOT / "packs" / f"{n}-en.json").read_text(encoding="utf-8")); subj = pk["id"].rsplit("-", 1)[0]
    for s in pk["skills"]:
        for it in s["items"]:
            p = it.get("prompt") or ""
            if p.startswith("Fill the gap: "):
                a = str(it.get("answer")); t = (R.get(f"{a}@{subj}") or R.get(a) or {}).get("tr")
                A.setdefault(p[14:], []).append(f"{a}={t}@{subj}" + (f" alts {it.get('alts')}" if it.get("alts") else ""))
todo = json.load(open("/home/user/work/review/zsm_unrev_p2.json", encoding="utf-8")); n = int(sys.argv[1]); S = 100
part = todo[n*S:(n+1)*S]; print(f"# unreviewed chunk {n} of {(len(todo)+S-1)//S} ({len(part)})")
for i, (e, t) in enumerate(part): print(f"{i} | {e} | {t}" + (f"   [ANSWER {'; '.join(sorted(set(A[e])))}]" if e in A else ""))
