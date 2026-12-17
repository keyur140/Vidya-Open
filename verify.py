#!/usr/bin/env python3
# Vidya Open: verify every file hash and re-derive the maths pack byte-for-byte
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""python verify.py  -> exit code 0 only if (1) every file matches SHA256SUMS.txt, (2) the Merkle root
matches MERKLE_ROOT.txt, and (3) rebuilding the maths pack from source gives the identical SHA-256."""
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from vidya.provenance import merkle_root, sha256_file  # noqa: E402


def main():
    ok = True
    sums = ROOT / "SHA256SUMS.txt"
    entries = [l.split("  ", 1) for l in sums.read_text(encoding="utf-8").splitlines() if l.strip()]
    bad = [p for h, p in entries if not (ROOT / p).exists() or sha256_file(ROOT / p) != h]
    print(f"[1] File hashes: {len(entries) - len(bad)}/{len(entries)} match")
    for p in bad[:20]:
        print("    CHANGED OR MISSING:", p)
    ok &= not bad
    root = merkle_root([h for h, _ in entries])
    expected = (ROOT / "MERKLE_ROOT.txt").read_text().strip()
    print(f"[2] Merkle root {'matches' if root == expected else 'DOES NOT match'}: {root}")
    ok &= root == expected
    from vidya.maths import build_pack
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "maths-en.json"
        build_pack.build(out=out, write_reports=False)
        same = sha256_file(out) == sha256_file(ROOT / "packs" / "maths-en.json")
    print(f"[3] Rebuilt maths pack is {'byte-identical' if same else 'DIFFERENT'}")
    ok &= same
    print("VERIFIED" if ok else "VERIFICATION FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
