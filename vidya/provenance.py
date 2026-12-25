# Vidya Open: provenance (SHA-256 hashing, Merkle root, run manifests)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Every input, output and report is fingerprinted so any change is detectable."""
from __future__ import annotations

import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import AUTHOR, __version__

ROOT = Path(__file__).resolve().parent.parent

# Files that are themselves outputs of hashing (excluded to avoid self-reference).
EXCLUDE_NAMES = {"SHA256SUMS.txt", "MERKLE_ROOT.txt"}
EXCLUDE_DIRS = {".git", "__pycache__", ".pytest_cache", "node_modules", "_cache", "dist"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical_json(obj) -> bytes:
    """Deterministic JSON encoding: sorted keys, no spaces, UTF-8."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def read_json_or_gz(path: Path):
    """The JSON file at path or, when only its gzip copy (path + ".gz") is there, that copy unpacked. A result file over
    the 100 MB that GitHub accepts for one file is held in the repository as its gzip copy."""
    path = Path(path)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    import gzip
    return json.loads(gzip.decompress(path.with_name(path.name + ".gz").read_bytes()).decode("utf-8"))


def write_json(path: Path, obj, pretty: bool = True) -> str:
    path.parent.mkdir(parents=True, exist_ok=True)
    if pretty:
        data = (json.dumps(obj, sort_keys=True, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    else:
        data = canonical_json(obj)
    path.write_bytes(data)
    return sha256_bytes(data)


def merkle_root(hashes: list[str]) -> str:
    """Binary Merkle tree over hex digests (sorted by caller). Odd leaf is duplicated."""
    if not hashes:
        return sha256_bytes(b"")
    level = [bytes.fromhex(h) for h in hashes]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def tracked_files(root: Path = ROOT) -> list[Path]:
    out = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if p.name in EXCLUDE_NAMES or p.suffix == ".zip":
            continue
        if (rel.parts[0] == "packs" and p.suffix == ".json" and not p.stem.endswith("-en")
                and not p.name.endswith(".build_report.json")
                and not p.stem.startswith(("oak-", "topics-"))):   # Oak courses (oak-<course>-ks<N>) and topic packs (topics-<field>-<level>, D69) are English-only: always listed
            if not (root / "runs" / "translate" / f"{p.stem.rsplit('-', 1)[-1]}.json").exists():
                continue                                    # a language still being translated is not part of this release
        out.append(p)
    return out


def build_manifest(root: Path = ROOT) -> tuple[list[tuple[str, str]], str]:
    entries = [(sha256_file(p), p.relative_to(root).as_posix()) for p in tracked_files(root)]
    entries.sort(key=lambda e: e[1])
    return entries, merkle_root([h for h, _ in entries])


def write_sha256sums(root: Path = ROOT) -> str:
    entries, root_hash = build_manifest(root)
    (root / "SHA256SUMS.txt").write_text("".join(f"{h}  {p}\n" for h, p in entries), encoding="utf-8")
    (root / "MERKLE_ROOT.txt").write_text(root_hash + "\n", encoding="utf-8")
    return root_hash


def run_manifest(run_name: str, inputs: dict[str, Path], outputs: dict[str, Path], params: dict,
                 notes: str = "") -> dict:
    """Machine-readable record of a run: who, when, environment, parameters, input/output hashes."""
    def h(p: Path):
        return sha256_file(p) if p.exists() else None

    def rel(v):
        v = Path(v)
        try:
            return v.resolve().relative_to(ROOT).as_posix()
        except ValueError:
            return str(v)

    return {
        "project": "Vidya Open",
        "version": __version__,
        "run": run_name,
        "utc_time": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "author": AUTHOR,
        "environment": {"python": sys.version.split()[0], "platform": platform.platform()},
        "parameters": params,
        "inputs": {k: {"path": rel(v), "sha256": h(Path(v))} for k, v in inputs.items()},
        "outputs": {k: {"path": rel(v), "sha256": h(Path(v))} for k, v in outputs.items()},
        "notes": notes,
    }
