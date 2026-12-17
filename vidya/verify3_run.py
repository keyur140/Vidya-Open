# Vidya Open: run 3-source verification over every fact + planted false facts (development/exploratory run)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
from __future__ import annotations

import json
import random
import sys

from . import MASTER_SEED
from . import verify3 as V
from .provenance import ROOT, write_json, run_manifest

OUT = ROOT / "runs" / "verify3"


def fact_rows():
    from .subjects.content import SUBJECTS
    from .maths.curriculum import SKILLS
    rows = []
    for sid, s in SUBJECTS.items():
        for l in s["lessons"]:
            for k, f in enumerate(l["facts"]):
                rows.append({"pack": f"{sid}-en", "skill": l["id"], "fact_id": f"{l['id']}#f{k + 1}", "raw": f, "planted_false": False})
    from .standard_maths import M                          # the standard textbook facts that the maths pack actually uses (D21)
    for s in SKILLS:
        for k, f in enumerate(M[s["id"]]["facts"]):
            rows.append({"pack": "maths-en", "skill": s["id"], "fact_id": f"{s['id']}#f{k + 1}", "raw": f, "planted_false": False})
    rng = random.Random(MASTER_SEED)
    planted = []
    for r in rows:
        if r["pack"] == "maths-en":
            continue
        f2 = V.plant_false(r["raw"], rng)
        if f2 and f2 != r["raw"]:
            planted.append({**r, "fact_id": r["fact_id"] + "-FALSE", "raw": f2, "planted_false": True, "planted_kind": "curated swap or number change"})
    # second family: the key answer of another fact in the same subject (larger and automatic)
    keys_by_pack = {}
    for r in rows:
        k = V.parse_fact(r["raw"])[1]
        if k and r["pack"] != "maths-en":
            keys_by_pack.setdefault(r["pack"], []).append(k)
    for r in rows:
        if r["pack"] == "maths-en":
            continue
        f3 = V.plant_cross(r["raw"], keys_by_pack.get(r["pack"], []), rng)
        if f3 and f3 != r["raw"]:
            planted.append({**r, "fact_id": r["fact_id"] + "-FALSEX", "raw": f3, "planted_false": True, "planted_kind": "key answer of another fact"})
    for r in planted:
        r["planted_set"] = "tuning"
    hold = holdout_false(rows)
    existing = {V.parse_fact(r["raw"])[0] for r in rows + planted + hold}
    return rows + planted + hold + fresh_false(rows, existing)


ANTONYMS = [("largest", "smallest"), ("smallest", "largest"), ("longest", "shortest"), ("more", "fewer"), ("greater", "less"), ("add", "subtract"),
            ("added", "subtracted"), ("addition", "subtraction"), ("multiplied", "divided"), ("multiply", "divide"), ("multiplication", "division"),
            ("positive", "negative"), ("negative", "positive"), ("numerator", "denominator"), ("denominator", "numerator"), ("north", "east"),
            ("before", "after"), ("first", "last"), ("top", "bottom"), ("bottom", "top"), ("sum", "difference"), ("left", "right"),
            ("only", "never"), ("increase", "decrease"), ("away from", "back to"), ("back to", "away from"), ("producers", "consumers"),
            ("herbivore", "carnivore"), ("carnivore", "herbivore"), ("input", "output"), ("output", "input"), ("evaporation", "condensation"),
            ("condensation", "evaporation"), ("freezes", "boils"), ("boils", "freezes"), ("arteries", "veins"), ("veins", "arteries"),
            ("legislature", "judiciary"), ("judiciary", "legislature"), ("deciduous", "evergreen"), ("evergreen", "deciduous"),
            ("hour", "minute"), ("shorter", "longer"), ("longer", "shorter"), ("tens", "hundreds"), ("tenths", "hundredths"), ("hundredths", "tenths"),
            ("sine", "cosine"), ("cosine", "tangent"), ("median", "mode"), ("mean", "median")]   # no number words: "one-point" -> "two-point" can stay true


def holdout_false(rows):
    """A second, separate set of false facts (D22), never used to choose any setting before it is scored.
    Kinds: (a) a word swapped for its opposite or a sibling term; (b) a number changed; (c) a key answer from a DIFFERENT subject.
    Seed MASTER_SEED + 1, so it differs from the tuning set."""
    import re as _re
    rng = random.Random(MASTER_SEED + 1)
    real = [r for r in rows if not r["planted_false"]]
    keys_other = {}
    for r in real:
        k = V.parse_fact(r["raw"])[1]
        if k and not _re.fullmatch(r"[\d.]+", k):
            keys_other.setdefault(r["pack"], []).append(k)
    out = []
    for r in real:
        raw, kind, new = r["raw"], None, None
        low = raw.lower()
        swaps = [(a, b) for a, b in ANTONYMS if _re.search(rf"\b{_re.escape(a)}\b", low)]
        nums = _re.findall(r"(?<![\d.])(\d+)(?![\d.])", raw)
        choice = rng.random()
        if swaps and choice < 0.5:
            a, b = rng.choice(swaps)
            new = _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1, flags=_re.I)
            kind = "word swapped for an opposite or sibling term"
        elif nums and choice < 0.8:
            n = rng.choice(nums)
            m = str(int(n) * 2 + 1 if int(n) < 5 else int(n) + rng.choice([1, 7, 10, -1, -3]))
            new = _re.sub(rf"(?<![\d.]){n}(?![\d.])", m, raw, count=1)
            new = _re.sub(r"\[\[([^\]|]+)\|[^\]]*\]\]", r"[[\1]]", new)    # drop word alternatives, so "eighteenth" cannot rescue "15th"
            kind = "number changed"
        else:
            k = V.parse_fact(raw)[1]
            pool = [x for p, ks in keys_other.items() if p != r["pack"] for x in ks if k and x.lower() != k.lower() and x.lower() not in low]
            if k and pool:
                new = V.GAP.sub(lambda m_: "[[" + rng.choice(sorted(set(pool))) + "]]", raw, count=1)
                kind = "key answer from a different subject"
        if new and V.parse_fact(new)[0] != V.parse_fact(raw)[0]:          # D24 generator fix: must really differ
            out.append({**r, "fact_id": r["fact_id"] + "-HOLDOUT", "raw": new, "planted_false": True, "planted_kind": kind, "planted_set": "holdout"})
    out += traps(real, rng)
    return out


SIBLINGS = [("mitosis", "meiosis"), ("protons", "electrons"), ("electrons", "protons"), ("neutrons", "electrons"), ("oxygen", "carbon dioxide"),
            ("carbon dioxide", "oxygen"), ("evaporation", "condensation"), ("magma", "lava"), ("lava", "magma"), ("Jupiter", "Saturn"),
            ("Mercury", "Venus"), ("Pacific", "Atlantic"), ("Asia", "Africa"), ("bacteria", "viruses"), ("viruses", "bacteria"),
            ("CPU", "monitor"), ("input", "output"), ("bit", "byte"), ("byte", "bit"), ("legislature", "executive"), ("numerator", "denominator"),
            ("radius", "diameter"), ("diameter", "radius"), ("area", "perimeter"), ("perimeter", "area"), ("median", "mean"), ("sine", "tangent"),
            ("photosynthesis", "respiration"), ("herbivore", "omnivore"), ("chlorophyll", "haemoglobin"), ("hypotenuse", "adjacent side"),
            ("derivative", "integral"), ("integration", "differentiation"), ("Nile", "Amazon"), ("pharaohs", "emperors")]
UNITS = [("centimetres", "millimetres"), ("millimetres", "centimetres"), ("metres", "kilometres"), ("kilometres", "metres"), ("grams", "kilograms"),
         ("kilograms", "grams"), ("kilogram", "gram"), ("litre", "millilitre"), ("Celsius", "Fahrenheit"), ("seconds", "minutes"),
         ("minutes", "seconds"), ("newtons", "joules"), ("watt", "volt"), ("amperes", "volts"), ("degrees", "radians"), ("century", "decade"),
         ("decade", "century"), ("hour", "day")]
NEG_VERBS = ("is", "are", "has", "have", "means", "gives", "contains", "makes", "uses", "carry", "carries")


def traps(real, rng):
    """Added after an external suggestion and BEFORE the run (D22 addendum): negation traps, sibling-term swaps, unit swaps.
    These are the edits that similarity-based checkers most often miss."""
    import re as _re
    out = []
    for r in real:
        raw = r["raw"]
        cands = []
        for a, b in SIBLINGS:
            if _re.search(rf"\b{_re.escape(a)}\b", raw):
                cands.append(("sibling term swapped (e.g. mitosis/meiosis)", _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1)))
        for a, b in UNITS:
            if _re.search(rf"\b{_re.escape(a)}\b", raw):
                cands.append(("unit swapped", _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1)))
        if _re.search(r"\bnot\b", raw):
            cands.append(("negation removed", _re.sub(r"\s*\bnot\b", "", raw, count=1)))
        else:
            for v in NEG_VERBS:
                m = _re.search(rf"\b{v}\b", raw)
                if m:
                    neg = {"has": "does not have", "have": "do not have", "means": "does not mean", "gives": "does not give", "contains": "does not contain",
                           "makes": "does not make", "uses": "does not use", "carry": "do not carry", "carries": "does not carry"}.get(v, v + " not")
                    cands.append(("negation added", raw[:m.start()] + neg + raw[m.end():]))
                    break
        for kind, new in cands:
            new = _re.sub(r"\[\[([^\]|]+)\|[^\]]*\]\]", r"[[\1]]", new)
            if V.parse_fact(new)[0] != V.parse_fact(raw)[0]:
                out.append({**r, "fact_id": r["fact_id"] + "-TRAP" + str(len(out)), "raw": new, "planted_false": True, "planted_kind": kind, "planted_set": "holdout"})
    return out


# ------------------------------------------------------------------ fresh clean false set (D24), seed MASTER_SEED + 2
# New word lists, written before any v7 result was seen. Nothing here repeats the held-out lists.
SIBLINGS2 = [("arteries", "veins"), ("veins", "arteries"), ("nucleus", "cytoplasm"), ("cell wall", "cell membrane"), ("chromosomes", "ribosomes"),
             ("DNA", "RNA"), ("acid", "base"), ("anode", "cathode"), ("cathode", "anode"), ("solid", "gas"), ("liquid", "solid"),
             ("north", "south"), ("east", "west"), ("equator", "prime meridian"), ("latitude", "longitude"), ("longitude", "latitude"),
             ("weather", "climate"), ("climate", "weather"), ("producer", "consumer"), ("predator", "prey"), ("prime", "composite"),
             ("even", "odd"), ("odd", "even"), ("square", "cube"), ("cosine", "sine"), ("sum", "product"), ("product", "sum"),
             ("vertical", "horizontal"), ("horizontal", "vertical"), ("noun", "verb"), ("verb", "adjective"), ("vowel", "consonant"),
             ("hardware", "software"), ("software", "hardware"), ("RAM", "hard disk"), ("president", "prime minister"), ("import", "export"),
             ("supply", "demand"), ("demand", "supply"), ("debit", "credit"), ("interest", "tax"), ("Moon", "Sun"), ("Earth", "Mars")]
UNITS2 = [("metre", "kilometre"), ("gram", "kilogram"), ("litres", "millilitres"), ("Kelvin", "Celsius"), ("hours", "minutes"), ("days", "weeks"),
          ("years", "months"), ("pascals", "newtons"), ("joules", "watts"), ("volts", "amperes"), ("hertz", "decibels"), ("kilometres per hour", "metres per second"),
          ("square metres", "cubic metres"), ("per cent", "per mille"), ("calories", "kilocalories")]
NEG2 = [("can", "cannot"), ("always", "never"), ("will", "will never"), ("is", "is no longer"), ("are", "are no longer"), ("must", "must never")]


def fresh_false(rows, existing_texts):
    """D24 fresh set: new sibling and unit lists, new negation forms, role swaps, and antonym / number / cross-subject edits
    drawn with seed MASTER_SEED + 2. Every planted fact must differ from its source fact and from every earlier fact."""
    import re as _re
    rng = random.Random(MASTER_SEED + 2)
    real = [r for r in rows if not r["planted_false"]]
    out, seen = [], set(existing_texts)

    def put(r, kind, new):
        new = _re.sub(r"\[\[([^\]|]+)\|[^\]]*\]\]", r"[[\1]]", new)
        txt = V.parse_fact(new)[0]
        if txt != V.parse_fact(r["raw"])[0] and txt not in seen:
            seen.add(txt)
            out.append({**r, "fact_id": r["fact_id"] + "-FRESH" + str(len(out)), "raw": new, "planted_false": True, "planted_kind": kind, "planted_set": "fresh"})

    for r in real:
        raw = r["raw"]
        for a, b in SIBLINGS2:
            if _re.search(rf"\b{_re.escape(a)}\b", raw):
                put(r, "sibling term swapped (new list)", _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1)); break
        for a, b in UNITS2:
            if _re.search(rf"\b{_re.escape(a)}\b", raw):
                put(r, "unit swapped (new list)", _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1)); break
        if not _re.search(r"\bnot\b|\bnever\b|\bno\b", raw):
            for a, b in NEG2:
                m = _re.search(rf"\b{a}\b", raw)
                if m:
                    put(r, "negation added (new forms)", raw[:m.start()] + b + raw[m.end():]); break
        # role swap: two content nouns of the plain fact text exchanged ("A contains B" -> "B contains A")
        txt, key, _ = V.parse_fact(raw)
        words = [w for w in _re.findall(r"[A-Za-z]{4,}", txt) if w.lower() not in V.STOP]
        if len(words) >= 2 and "[[" not in raw:
            i, j = sorted(rng.sample(range(len(words)), 2))
            a, b = words[i], words[j]
            between = txt[txt.find(a) + len(a):txt.find(b)] if txt.find(a) < txt.find(b) else "x"
            if a.lower() != b.lower() and not _re.fullmatch(r"\s*(,|and|or|, and)?\s*", between):   # "A and B" swaps stay true
                sw = _re.sub(rf"\b{a}\b", "\x00", raw, count=1)
                sw = _re.sub(rf"\b{b}\b", a, sw, count=1).replace("\x00", b)
                put(r, "role swap (two terms exchanged)", sw)
        # antonym / number / cross-subject, with the fresh seed
        low = raw.lower()
        swaps = [(a, b) for a, b in ANTONYMS if _re.search(rf"\b{_re.escape(a)}\b", low)]
        nums = _re.findall(r"(?<![\d.])(\d+)(?![\d.])", raw)
        if swaps and rng.random() < 0.6:
            a, b = rng.choice(swaps)
            put(r, "word swapped for an opposite", _re.sub(rf"\b{_re.escape(a)}\b", b, raw, count=1, flags=_re.I))
        if nums:
            n = rng.choice(nums)
            m = str(int(n) + rng.choice([2, 3, 5, 9, 11, -2]) if int(n) > 2 else int(n) + 3)
            put(r, "number changed (fresh)", _re.sub(rf"(?<![\d.]){n}(?![\d.])", m, raw, count=1))
    return out


def main(enabled=V.DEFAULT_ENABLED):
    rows = fact_rows()
    print(f"facts: {sum(not r['planted_false'] for r in rows)}  planted false: {sum(r['planted_false'] for r in rows)}", flush=True)
    res = V.run(rows, enabled, OUT)
    write_json(OUT / "manifest.json", run_manifest("verify3", {"verifier": ROOT / "vidya/verify3.py", "content": ROOT / "vidya/subjects/content.py"},
                                                   {"results": OUT / "fact_verification.json"}, {"publishers_enabled": list(enabled), "rule": "verifier v7 (D24): lexical guards S0-S8 + polarity + coverage 0.8 + three NLI judges (all must agree)", "independence": "strict families (D14)", "match_mode": V.MATCH_MODE, "nli_model": __import__("vidya.nli", fromlist=["MODEL"]).MODEL, "nli_model_2": __import__("vidya.nli", fromlist=["MODEL2"]).MODEL2, "nli_model_3": __import__("vidya.nli", fromlist=["MODEL3"]).MODEL3, "wikipedia_all": V.WIKIPEDIA_ALL},
                                                   notes="Development run before OSF freeze. Source text cached locally, never bundled."))
    return res


if __name__ == "__main__":
    main()
