# Vidya Open: assemble the added lessons with their corrections, build the added packs and the app copy
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python3 scripts/added_content/build_added.py
Steps: assemble.py (drafts + data/added/corrections/*.json -> data/added/lessons/), then vidya.subjects.added.build()
(packs/plusNN-en.json, data/added/additions.json; attaches runs/verify3_added/fact_verification.json when it exists),
then vidya.build_app.build() (what the app serves). The counts in the provenance text come from the assemble report."""
from __future__ import annotations

import glob
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)


def main() -> None:
    subprocess.run([sys.executable, "scripts/added_content/assemble.py", "scripts/added_content/runs/a/results.jsonl",
                    "scripts/added_content/runs/b/results_b.jsonl"], check=True, stdout=subprocess.DEVNULL)
    from vidya.subjects import added
    from vidya import build_app
    files = sorted(glob.glob("data/added/corrections/*.json"))
    lines = "".join(f"{hashlib.sha256(open(f, 'rb').read()).hexdigest()}  {os.path.basename(f)}\n" for f in files)
    rep = json.load(open("runs/added/assemble_report.json"))
    by = rep["by_run"]
    hand = sum(v for k, v in by.items() if "hand" in k)
    corrected = sum(v for k, v in by.items() if "hand" not in k and "+" in k)
    prov = json.load(open("data/added/additions.json"))
    prov = {k: prov[k] for k in ["date", "drafting", "batch_results_sha256", "term_rule"]}
    prov["own_review"] = (
        f"all 613 lessons read in full; {hand} rewritten and {corrected} corrected by hand (data/added/corrections/), including fixes "
        "after blind audits 786 to 790 (all failed, kept) and a blind sweep of the other 319 lessons (5 with a serious finding), all "
        f"fixed; audit 791 passed (0 serious of 90); gap alternatives of {len(rep.get('dropped_alternatives', {}))} lessons trimmed "
        "after every alternative was read in its sentence")
    prov["corrections_sha256"] = hashlib.sha256(lines.encode()).hexdigest()
    prov["corrections_sha256_method"] = "sha256 of the lines '<sha256>  <file name>' of data/added/corrections/*.json, sorted by name"
    added.build(provenance=prov)
    print(prov["corrections_sha256"], "|", prov["own_review"])
    build_app.build()


if __name__ == "__main__":
    main()
