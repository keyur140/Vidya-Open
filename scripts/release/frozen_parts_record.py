# Vidya Open: record the parts of the 0.1.0 English packs that release 0.2.0 must leave unchanged (decision D76 addendum 2)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only (code)
"""Usage: python3 scripts/release/frozen_parts_record.py

Reads every pack named in data/added/frozen_packs_0.1.0.json from the registered commit (git show), checks that it is the
recorded file, and writes data/added/frozen_packs_0.1.0_parts.json with two SHA-256 per pack: of the pack without its version
field, its content fingerprint and the fact-check field of each lesson ("content"), and of the list of those fact-check fields
("checks"). tests/test_added.py uses it: a 0.1.0 pack may change only in its version and in the fact check that the registered
run of 18 December 2026 gave its lessons."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya.provenance import canonical_json, write_json  # noqa: E402

REGISTERED_COMMIT = "7bdf0c53c00d3276236d79a870f73befb7158b68"


def parts(pack: dict) -> dict:
    rest = {k: v for k, v in pack.items() if k not in ("version", "content_sha256", "skills")}
    rest["skills"] = [{k: v for k, v in s.items() if k != "verification"} for s in pack["skills"]]
    checks = [s.get("verification") for s in pack["skills"]]
    return {"content": hashlib.sha256(canonical_json(rest)).hexdigest(), "checks": hashlib.sha256(canonical_json(checks)).hexdigest()}


def main() -> int:
    rec = json.loads((ROOT / "data" / "added" / "frozen_packs_0.1.0.json").read_text(encoding="utf-8"))["files"]
    out = {}
    for name, sha in sorted(rec.items()):
        b = subprocess.run(["git", "show", f"{REGISTERED_COMMIT}:packs/{name}"], cwd=ROOT, capture_output=True, check=True).stdout
        if hashlib.sha256(b).hexdigest() != sha:
            raise SystemExit(f"{name}: the file of the registered commit is not the recorded one")
        out[name] = parts(json.loads(b))
    write_json(ROOT / "data" / "added" / "frozen_packs_0.1.0_parts.json",
               {"note": "Parts of every English pack of version 0.1.0 (registered commit 7bdf0c5): 'content' = the pack without its version, "
                        "content fingerprint and the fact check of each lesson; 'checks' = the fact checks. Written by "
                        "scripts/release/frozen_parts_record.py (D76 addendum 2).", "registered_commit": REGISTERED_COMMIT, "files": out})
    print(len(out), "packs recorded")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
