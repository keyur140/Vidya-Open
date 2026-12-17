# Vidya Open: merge an "id<TAB>translation" draft file into vidya/ui_drafts/<iso>.json (English keys kept for audit)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
iso, tsv = sys.argv[1], Path(sys.argv[2])
master = json.loads((ROOT / "runs/ui_translate/master.json").read_text(encoding="utf-8"))
f = ROOT / "vidya/ui_drafts" / f"{iso}.json"
d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"language": iso, "status": "AI draft (Claude), passed automatic checks before use; not checked by a native speaker", "strings": {}}
n = 0
for line in tsv.read_text(encoding="utf-8").splitlines():
    if "\t" not in line:
        continue
    i, tr = line.split("\t", 1)
    d["strings"][master[int(i)]] = tr.strip(); n += 1
f.write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding="utf-8")
print(iso, "merged", n)
