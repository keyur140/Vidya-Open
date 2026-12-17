# Harness helper (not part of the study): lint the AI-written templates and write the language files.
import json, re, sys
sys.path.insert(0, "/home/user/work/review/patterns"); sys.path.insert(0, ".")
from vidya.translate import SIGNS, symbols, structure, numbers, foreign_letters, LANGS, LATIN_WORD
import latin, nonlatin1, nonlatin2
P = {**latin.P, **nonlatin1.P, **nonlatin2.P}; F = {**latin.F, **nonlatin1.F, **nonlatin2.F}
ids = open("/home/user/work/review/patterns/ids.txt").read().split()
en = {p["id"]: p["en"] for p in json.load(open("vidya/engine/patterns/en.json"))["patterns"]}
NLLB = {v[0]: k for k, v in LANGS.items()}
SLOT = re.compile(r"\{([NF]\d)\}")
EN_FRAMES = {"FILL": "Fill the gap: {0}", "WWM": "Which word means: “{0}”", "WDM": "What does “{0}” mean?", "TIM": "That is the meaning of “{0}”."}
EN_EX = ["Fill the gap: People drink _____ every day.", "Which word means: “A clear liquid that people drink.”", "What does “water” mean?", "That is the meaning of “water”."]
AUTHOR = {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}
NAMES = {"spa": "Spanish", "fra": "French", "por": "Portuguese", "ind": "Indonesian", "swh": "Swahili", "hau": "Hausa", "hin": "Hindi", "ben": "Bengali",
         "rus": "Russian", "cmn": "Chinese (Simplified)", "urd": "Urdu", "arb": "Arabic", "prs": "Dari", "pbt": "Pashto"}
def lint(e, t, nllb):
    errs = []
    a, b = SLOT.sub(" ", e), SLOT.sub(" ", t)
    if sorted(SLOT.findall(e)) != sorted(SLOT.findall(t)): errs.append("slots")
    if not all(a.count(c) == b.count(c) for c in SIGNS): errs.append("signs")
    if symbols(a) != symbols(b): errs.append("symbols")
    if structure(a) != structure(b): errs.append("structure")
    if numbers(a) != numbers(b): errs.append("numbers")
    if foreign_letters(a, b, nllb): errs.append("foreign letters")
    if not nllb.endswith("_Latn"):
        src = {w.lower() for w in LATIN_WORD.findall(a)}
        bad = [w for w in LATIN_WORD.findall(b) if w.lower() not in src]
        if bad: errs.append("latin " + ",".join(bad))
    return errs
write = "--write" in sys.argv
total = 0
for iso, txt in P.items():
    nllb = NLLB[iso]; lines = txt.split("\n"); assert len(lines) == 77, iso
    pats = dict(zip(ids, lines))
    for pid, t in pats.items():
        for er in lint(en[pid], t, nllb): print(iso, pid, er, "|", t); total += 1
    fr, ex = F[iso]
    for k, ee in zip(("FILL", "WWM", "WDM", "TIM"), EN_EX):
        if "{0}" not in fr[k]: print(iso, k, "no {0}"); total += 1
    for (k, t), ee in zip(zip(("FILL", "WWM", "WDM", "TIM"), ex), EN_EX):
        for er in lint(ee, t, nllb): print(iso, "example", k, er, "|", t); total += 1
    if write:
        json.dump({"about": f"D62 {NAMES[iso]} sentence patterns, written in {NAMES[iso]} word order (AI-written by Claude for the author; each pattern is used only after it passes the back-translation and formula checks on real course sentences).",
                   "author": AUTHOR, "language": iso, "provenance": "ai-written (Claude), not checked by a native speaker; checked by the pipeline", "patterns": pats},
                  open(f"vidya/engine/patterns/{iso}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        json.dump({"language": iso, "note": f"AI-drafted {NAMES[iso]} question frames (D60/D62) and, later, sentences the machine translation could not pass. Every frame and draft is checked by the same automatic checks before use; a failing one is not used. Drafted by the AI build assistant (Claude); not yet checked by a native speaker.",
                   "author": AUTHOR, "sentences": {}, "frames": fr, "frame_examples": {k: [ee, t] for (k, t), ee in zip(zip(("FILL", "WWM", "WDM", "TIM"), ex), EN_EX)}},
                  open(f"vidya/mt_drafts/{iso}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("problems", total, "written" if write else "lint only")
