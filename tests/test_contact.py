# Vidya Open: Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Licence: AGPL-3.0-only
"""The only email address anywhere in the repository is the lab contact."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED = {"kp26.research.lab@gmail.com", "noreply@anthropic.com"}
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")
SKIP = {"data", "runs", "__pycache__", "node_modules", ".git"}
EXT = {".md", ".py", ".cff", ".txt", ".js", ".html", ".json", ".yaml", ".yml", ".css"}


def test_only_lab_email():
    bad = []
    for p in ROOT.rglob("*"):
        if p.suffix not in EXT or not p.is_file() or SKIP & set(p.relative_to(ROOT).parts):
            continue
        for m in EMAIL.findall(p.read_text(encoding="utf-8", errors="ignore")):
            low = m.lower()
            # lesson examples use reserved placeholder domains (RFC 2606), e.g. user@example.com
            if low in ALLOWED or low.endswith((".png", ".svg", ".js", ".json", "@example.com", "@domain.com", ".example")):
                continue
            if True:
                bad.append((str(p.relative_to(ROOT)), m))
    assert not bad, bad
