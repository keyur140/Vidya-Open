# Vidya Open: answer checking in Python (mirror of app/js/mathcore.js checkAnswer)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import re
from fractions import Fraction


def parse_q(s) -> Fraction | None:
    s = re.sub(r"[−–]", "-", str(s).strip())
    s = re.sub(r"\s+", " ", s)
    m = re.fullmatch(r"(-?)(\d+) (\d+)/(\d+)", s)
    if m:
        if int(m.group(4)) == 0:
            return None
        q = Fraction(int(m.group(2))) + Fraction(int(m.group(3)), int(m.group(4)))
        return -q if m.group(1) else q
    s = s.replace(" ", "")
    m = re.fullmatch(r"(-?\d+)/(-?\d+)", s)
    if m:
        return None if int(m.group(2)) == 0 else Fraction(int(m.group(1)), int(m.group(2)))
    if re.fullmatch(r"-?\d*\.\d+", s) or re.fullmatch(r"-?\d+", s):
        return Fraction(s)
    return None


def norm_text(s) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKC", str(s)).lower().replace("‘", "'").replace("’", "'")
    s = re.sub(r"[^\w' ]+|_", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return re.sub(r"^(the|a|an) ", "", s)


def check_answer(item: dict, given) -> bool:
    if given is None:
        return False
    t = item["type"]
    if t == "choice":
        return str(given) == item["answer"]
    if t == "text":
        # a symbol answer such as "=", "<" or "%": the letters-and-digits cleaning below would erase it (mirrors mathcore.js)
        import unicodedata
        bare = lambda s: re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(s))).lower()
        if bare(given) and bare(given) in [bare(a) for a in [item["answer"], *item.get("alts", [])]]:
            return True
        g = norm_text(given)
        if not g:
            return False
        return any(g == n or g == n + "s" or g + "s" == n for n in (norm_text(a) for a in [item["answer"], *item.get("alts", [])]))
    g = parse_q(given)
    if g is None:
        return False
    a = parse_q(item["answer"])
    if t in ("int", "frac"):
        return g == a
    if t == "dec":
        return abs(float(g) - float(a)) <= float(item.get("tol", 1e-9)) + 1e-12
    return False


def extract_final_answer(text: str) -> str | None:
    """Pulls 'ANSWER: x' from a model reply (preregistered parsing rule)."""
    m = re.findall(r"ANSWER\s*[:=]\s*([^\n]+)", text or "", flags=re.I)
    return m[-1].strip().rstrip(".") if m else None
