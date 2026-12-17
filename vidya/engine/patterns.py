# Vidya Open — D61 step 4: the code-built sentence engine (patterns + exact formula slots).
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
"""A sentence that matches an English pattern is built by code from that language's own
pattern, written in its own word order. Slot contents (numbers, fractions, formulas) are
copied byte for byte, never translated.

Rules (D61):
- N slots must be numbers/fractions/ratios; F slots must be maths only (no English word of
  3+ letters except sin, cos, tan, log, ln, lim, exp, dx). Otherwise the pattern does not match.
- A language pattern is USED only after it passes on real course sentences: every slot appears
  exactly once and unchanged, and the built sentence passes the same back-translation / meaning
  checks as any AI draft (formulas masked during the round trip). All examples must pass (max 5).
- Results, examples and checks are saved in runs/engine/patterns/<iso>.json.
- D62 (15 Dec 2026): a language whose pattern file says "digit_grouping": "none" (comma = decimal mark, house style 12000)
  gets number slots without thousands commas (1,000 -> 1000). The digits themselves are never changed.
"""
import json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PDIR = Path(__file__).resolve().parent / "patterns"
RUN = ROOT / "runs" / "engine" / "patterns"
SLOT = re.compile(r"\{([NF]\d)\}")
MATHWORDS = {"sin", "cos", "tan", "log", "ln", "lim", "exp", "dx", "dy"}
NUMBER = re.compile(r"^[−\-+]?[\d.,]+(?:\s*[/:]\s*[−\-+]?[\d.,]+)?%?$")
EXAMPLES_MAX = 5
GROUPED = re.compile(r"^[−\-+]?\d{1,3}(?:,\d{3})+(?:\.\d+)?%?$")    # a number with thousands commas, e.g. 1,000 or 12,500.5


def _slot_ok(name: str, val: str) -> bool:
    val = val.strip()
    if not val:
        return False
    if name[0] == "N":
        return bool(NUMBER.match(val))
    words = re.findall(r"[A-Za-z]+", val)
    return all(len(w) <= 2 or w.lower() in MATHWORDS for w in words)


class Patterns:
    def __init__(self, iso: str):
        en = json.loads((PDIR / "en.json").read_text(encoding="utf-8"))["patterns"]
        f = PDIR / f"{iso}.json"
        self.iso = iso
        d = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
        self.tr = d.get("patterns", {})
        self.ungroup = d.get("digit_grouping") == "none"     # D62 (15 Dec 2026): this language writes 12000, never 12,000
        self.items = []
        for p in en:
            last, rx = 0, "^"
            for m in SLOT.finditer(p["en"]):
                rx += re.escape(p["en"][last:m.start()]) + f"(?P<{m.group(1)}>.+?)"
                last = m.end()
            rx += re.escape(p["en"][last:]) + "$"
            self.items.append((p["id"], re.compile(rx), p["en"]))

    def match(self, s: str):
        """First pattern that fully matches with valid slots and has a translation in this language."""
        for pid, rx, _ in self.items:
            m = rx.match(s)
            if m and pid in self.tr and all(_slot_ok(k, v) for k, v in m.groupdict().items()):
                return pid, m.groupdict()
        return None

    def render(self, pid: str, slots: dict) -> str | None:
        tpl = self.tr.get(pid)
        if not tpl or sorted(SLOT.findall(tpl)) != sorted(slots):
            return None                                   # every slot exactly once, no extra slot
        if self.ungroup:   # D62: where the comma is the decimal mark, "1,000" would read as 1; the digits stay the same
            slots = {k: v.replace(",", "") if k[0] == "N" and GROUPED.match(v.strip()) else v for k, v in slots.items()}
        out = SLOT.sub(lambda m: slots[m.group(1)], tpl)
        return out if all(out.count(v) >= 1 for v in slots.values()) else None


def apply(pt, sentences: list[str]) -> dict:
    """Builds every matching sentence by code; validates each pattern on up to 5 real examples
    with pt._check_draft. Returns {english: verdict} for sentences built by a validated pattern."""
    P = Patterns(pt.e.iso)
    if not P.tr:
        return {}
    by = {}
    for s in dict.fromkeys(sentences):
        m = P.match(s)
        if m:
            txt = P.render(*m)
            if txt:
                by.setdefault(m[0], []).append((s, txt))
    RUN.mkdir(parents=True, exist_ok=True)
    logf = RUN / f"{pt.e.iso}.json"
    log = json.loads(logf.read_text(encoding="utf-8")) if logf.exists() else {"patterns": {}}
    out = {}
    course = getattr(pt, "subject", "?")
    for pid, pairs in by.items():
        ex = pairs[:EXAMPLES_MAX]
        tpl = P.tr[pid]
        rec = log["patterns"].setdefault(pid, {"template": tpl, "by_course": {}})
        if rec.get("template") != tpl:
            rec.update({"template": tpl, "by_course": {}})
        cr = rec["by_course"].get(course)
        if not cr or [e[0] for e in cr["examples"]] != [e[0] for e in ex]:
            checks = pt._check_draft(ex)
            cr = {"examples": [[e[0], e[1], bool(c["ok"]), c.get("check") or ("round trip" if c["ok"] else
                  "; ".join(k for k in ("t1", "t2", "pure") if not c.get(k)) or "meaning not confirmed")] for e, c in zip(ex, checks)]}
            cr["validated"] = all(e[2] for e in cr["examples"])
            rec["by_course"][course] = cr
        cr["uses"] = len(pairs)
        rec["validated"] = all(c["validated"] for c in rec["by_course"].values())
        if cr["validated"]:
            for s, txt in pairs:
                out[s] = {"ok": True, "t1": True, "t2": True, "bi": None, "chrf": None, "pure": True, "text": txt,
                          "retry": "code-built", "pattern": pid}
    log.update({"language": pt.e.iso, "patterns_defined": len(P.tr), "patterns_matched": len(log["patterns"]),
                "patterns_validated_everywhere": sum(1 for r in log["patterns"].values() if r["validated"]),
                "sentences_code_built_total": sum(c["uses"] for r in log["patterns"].values() for c in r["by_course"].values() if c["validated"]),
                "author": "KEYUR SHAILESHKUMAR PATEL (https://orcid.org/0009-0008-5261-043X)"})
    logf.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    return out
