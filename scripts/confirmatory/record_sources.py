# Vidya Open: write the record of the source snapshots a fact-check run used (kept in the repository, unlike the snapshots)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Usage: python3 scripts/confirmatory/record_sources.py
Reads data/_cache/corpora/ (local snapshots, never bundled) and writes runs/sources3/: copies of the two builder manifests,
`snapshots.json` (for every snapshot: publisher, family, number of documents, bytes, SHA-256) and the NLI model revisions.
The November 2026 snapshots had no such record in the repository (ISSUES 31); this file closes that gap."""
from __future__ import annotations

import hashlib
import json
import shutil
import sqlite3
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from vidya import verify3 as V  # noqa: E402
from vidya.sources3 import govsources  # noqa: E402,F401  (registers the government families)
from vidya.sources3.corpora import DIR, FAMILY, PUBLISHER  # noqa: E402

OUT = ROOT / "runs" / "sources3"


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    snaps = {}
    for name in V.LOCAL_ORDER:
        f = DIR / f"{name}.sqlite"
        if not f.exists():
            snaps[name] = {"publisher": PUBLISHER.get(name), "family": FAMILY.get(name), "built": False}
            continue
        try:
            n = sqlite3.connect(f"file:{f}?mode=ro", uri=True).execute("select count(*) from docs").fetchone()[0]
        except Exception as ex:
            n = f"error: {ex}"
        snaps[name] = {"publisher": PUBLISHER.get(name), "family": FAMILY.get(name), "built": True, "documents": n,
                       "bytes": f.stat().st_size, "sha256": sha(f),
                       "file_time_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(f.stat().st_mtime))}
    raw = {p.name: {"bytes": p.stat().st_size, "sha256": sha(p)} for p in sorted(DIR.glob("*")) if p.suffix in (".parquet", ".zip", ".txt")}
    hub = Path.home() / ".cache" / "huggingface" / "hub"
    from vidya import nli
    models = {}
    for m in (nli.MODEL, nli.MODEL2, nli.MODEL3):
        d = hub / ("models--" + m.replace("/", "--")) / "snapshots"
        models[m] = sorted(x.name for x in d.iterdir()) if d.exists() else []
    for m in ("corpora_manifest.json", "govsources_manifest.json"):
        if (DIR / m).exists():
            shutil.copy(DIR / m, OUT / m)
    ox = V.OpenStaxIndex()
    out = {"recorded_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "local_snapshots": snaps, "raw_files": raw,
           "openstax_modules_indexed": len(ox.docs), "nli_model_revisions": models,
           "note": "Snapshots are local copies of third-party pages and are never bundled; only their fingerprints are kept here."}
    (OUT / "snapshots.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: (v.get("documents") if v.get("built") else "not built") for k, v in snaps.items()}))


if __name__ == "__main__":
    main()
