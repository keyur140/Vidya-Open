# Vidya Open: the starter lessons get the fact check of the registered run, and nothing else in them changes.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.
import json
import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import attach_registered_check as A  # noqa: E402


def _bare(p):
    p = json.loads(json.dumps(p))
    p.pop("content_sha256")
    for s in p["skills"]:
        s.pop("verification", None)
    return p


def test_only_the_verification_changes(tmp_path, monkeypatch):
    ids = ["geography-en", "geography-hin"]
    for i in ids:
        shutil.copy(ROOT / "packs" / f"{i}.json", tmp_path)
    rows = {k: v for k, v in A.load_rows().items() if k[0] == "geography-en"}
    monkeypatch.setattr(A, "load_rows", lambda: rows)
    old = {i: json.loads((tmp_path / f"{i}.json").read_text(encoding="utf-8")) for i in ids}
    A.attach(tmp_path, write=False)
    assert old["geography-en"] == json.loads((tmp_path / "geography-en.json").read_text(encoding="utf-8"))     # a dry run writes nothing
    A.attach(tmp_path, write=True)
    for i in ids:
        new = json.loads((tmp_path / f"{i}.json").read_text(encoding="utf-8"))
        assert _bare(new) == _bare(old[i])
        assert all(s["verification"]["checked_utc"].startswith("2026-12-18") for s in new["skills"])
    en = {s["id"]: s for s in json.loads((tmp_path / "geography-en.json").read_text(encoding="utf-8"))["skills"]}
    for (_, fid), r in rows.items():
        sid, k = fid.split("#f")
        assert en[sid]["verification"]["facts"][int(k) - 1]["status"] == r["status"]


def test_a_reworded_fact_is_refused():
    p = json.loads((ROOT / "packs" / "geography-en.json").read_text(encoding="utf-8"))
    s = p["skills"][0]
    s["verification"]["facts"][0]["fact"] = "Another sentence."
    with pytest.raises(SystemExit):
        A.verification("geography-en", s, A.load_rows())
