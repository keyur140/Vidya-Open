# Vidya Open: recurring-term miner (D61)
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""Find English words that the review corrected the same way in two or more lessons, and
propose them as subject-scoped dictionary entries (term@subject).

Rules (all logged):
  * evidence: the original machine translation lacked the Gujarati form and the reviewed
    sentence has it, in at least MIN_LESSONS different lessons of one subject;
  * scope: every entry is tied to one subject (never unscoped);
  * regression: the chosen form(s) (at most 2) must appear in EVERY reviewed sentence of that
    subject that contains the English term; one miss rejects the candidate;
  * specificity: the form must be much more common in sentences with the term than without;
  * existing entries for the same term (unscoped or same subject) are never overwritten.

Usage: python3 -m vidya.engine.recurring_terms <iso> [--write]
Output: runs/engine/recurring_terms_<iso>.json (accepted + skipped with reasons).
"""
from __future__ import annotations

import collections
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MIN_LESSONS = 2
MAX_FORMS = 2
MIN_LIFT = 20.0
MIN_SENTENCES = 2
GU_STOP_TOP = 250
WATCH = ["midwife", "acupuncture", "chambers of the heart", "chamber", "ones", "tens", "carry",
         "numerator", "denominator", "mean", "median", "mode", "borrow"]
STOP = set("""a an the and or but of to in on at by for with from as is are was were be been it its
this that these those there their they them we you your our he she his her i me my not no yes do does
did can could will would should must may might has have had so if then than too very also only just
what which who whom how why when where all any each every some many more most less few one two three
four five six seven eight nine ten first second other another same such into out up down over about
after before people some think says say said use used make made find give get take put say tell""".split())
# Reviewer step (AI, Claude; not a native speaker): the miner proposes, the reviewer keeps only
# entries whose form really translates the term, and may correct a form (e.g. the miner cuts
# હવાનું to હવાન; the reviewer gives હવા). Every kept entry is regression-checked again with the
# final forms. Anything not listed here is logged as "rejected in review".
# Deliberately NOT kept although mined with a correct form: mean@maths (મધ્યક) — "mean" is also the verb in
# "What does … mean?", so a maths entry would wrongly demand મધ્યક there (the old bug); left to the reviewer.
CURATE = {
    ("care", "pulse"): ["નાડી"], ("care", "recovery"): ["સાજા"],
    ("engineering", "safety"): ["સલામતી"],
    ("geography", "air"): ["હવા"], ("geography", "earth"): ["પૃથ્વી"],
    ("health", "toothpaste"): ["ટૂથપેસ્ટ"],
    ("maths", "amount"): ["જથ્થ"], ("maths", "amounts"): ["જથ્થ"], ("maths", "base"): ["આધાર"],
    ("maths", "bottom number"): ["નીચેની"], ("maths", "top number"): ["ઉપરની"],
    ("maths", "coefficients"): ["સહગુણક"], ("maths", "curve"): ["વક્ર"], ("maths", "denominators"): ["છેદ"],
    ("maths", "digit"): ["અંક"], ("maths", "edge"): ["કિનારી"], ("maths", "expressions"): ["પદાવલિ"],
    ("maths", "factorial"): ["ક્રમગુણિત"], ("maths", "function"): ["વિધેય"],
    ("maths", "linear equations"): ["સુરેખ સમીકરણ"], ("maths", "ones column"): ["એકમના"],
    ("maths", "ones digit"): ["એકમનો"], ("maths", "operation"): ["ક્રિયા"], ("maths", "operations"): ["ક્રિયા"],
    ("maths", "opposite side"): ["સામેની બાજુ"], ("maths", "row"): ["હરોળ"], ("maths", "rows"): ["હરોળ"],
    ("maths", "sign"): ["ચિહ્ન"], ("maths", "terms"): ["પદ"], ("maths", "theorem"): ["પ્રમેય"],
    ("maths", "two-digit number"): ["અંકની"], ("maths", "tens"): ["દશક"],
    ("engineering", "tube"): ["નળી"], ("engineering", "bulb"): ["બલ્બ"], ("health", "skin"): ["ચામડી"],
    ("science", "container"): ["પાત્ર"], ("science", "living things"): ["સજીવ"],
    ("science", "matter"): ["દ્રવ્ય", "પદાર્થ"], ("science", "oxygen"): ["ઑક્સિજન", "ઓક્સિજન"],
}
AUTHOR = {"name": "KEYUR SHAILESHKUMAR PATEL", "orcid": "https://orcid.org/0009-0008-5261-043X"}


def words(en: str) -> list[str]:
    return re.findall(r"[a-z][a-z'\-]*", en.lower())


def grams(en: str) -> set[str]:
    w = words(en)
    out = {x for x in w if len(x) >= 3 and x not in STOP}
    out |= {f"{a} {b}" for a, b in zip(w, w[1:]) if a not in STOP and b not in STOP and len(a) > 2 and len(b) > 2}
    return out


_PLURAL_OK: dict[str, bool] = {}


def plural_ok(term: str) -> bool:
    """D61 fix: an -s/-es ending counts as the same term only for nouns. For a word used mainly as a verb ("mean"),
    "means" is another word, so it does not match (the old "means" -> મધ્યક bug)."""
    if term not in _PLURAL_OK:
        try:
            import nltk
            wd = str(ROOT / "data" / "_cache" / "nltk_data")
            if wd not in nltk.data.path:
                nltk.data.path.insert(0, wd)
            from nltk.corpus import wordnet as wn
            head = term.split()[-1]
            _PLURAL_OK[term] = len(wn.synsets(head, wn.NOUN)) >= len(wn.synsets(head, wn.VERB))
        except LookupError:
            _PLURAL_OK[term] = True
    return _PLURAL_OK[term]


def has_term(en: str, term: str) -> bool:
    suf = r"(?:s|es)?" if plural_ok(term) else ""
    return re.search(r"(?<![A-Za-z])" + re.escape(term) + suf + r"(?![A-Za-z])", en, re.I) is not None


def has_form(tr: str, form: str) -> bool:
    """D61 fix: a Gujarati form must start a word (ક્રિયા must not be found inside પ્રક્રિયા)."""
    return re.search(r"(?<![\u0A80-\u0AFF])" + re.escape(form), tr) is not None


def is_nounish(term: str) -> bool:
    """WordNet (offline): the head word must be used mainly as a noun (technical terms), not a verb/adverb."""
    import nltk
    wd = str(ROOT / "data" / "_cache" / "nltk_data")
    if wd not in nltk.data.path:
        nltk.data.path.insert(0, wd)
    from nltk.corpus import wordnet as wn
    head = term.split()[-1]
    lem = wn.morphy(head, wn.NOUN) or head
    n = len(wn.synsets(lem, wn.NOUN))
    v = len(wn.synsets(wn.morphy(head, wn.VERB) or head, wn.VERB))
    a = len(wn.synsets(head, wn.ADJ)) + len(wn.synsets(head, wn.ADV))
    return n > 0 and n >= v and n >= a


GU_STOP: set[str] = set()


def gu_forms(tr: str) -> set[str]:
    out = set()
    for t in re.findall(r"[઀-૿]+", tr):
        for n in range(max(3, len(t) - 2), len(t) + 1):
            if t[:n] not in GU_STOP:
                out.add(t[:n])
    return out


def used_in_from_packs() -> list[dict]:
    sys.path.insert(0, str(ROOT))
    from vidya.translate import lesson_strings, split_sentences, SKIP_PACKS
    where: dict[str, set] = {}
    for f in sorted((ROOT / "packs").glob("*-en.json")):
        if f.stem in SKIP_PACKS:
            continue
        pk = json.loads(f.read_text(encoding="utf-8"))
        for sk in pk["skills"]:
            xs = lesson_strings(sk) + [y for it in sk["items"] for y in [it.get("prompt"), it.get("hint"), str(it.get("answer", ""))] + list(it.get("choices") or [])]
            for x in xs:
                for y in split_sentences(x) if isinstance(x, str) else []:
                    where.setdefault(y, set()).add(f"{pk['id']}:{sk['id']}")
    return [{"en": e, "used_in": sorted(w)} for e, w in where.items()]


def main(iso: str, write: bool) -> dict:
    store = json.loads((ROOT / "vidya/mt_review" / f"{iso}.json").read_text(encoding="utf-8"))["items"]
    queue = used_in_from_packs()          # D61: subjects come from the fixed English packs, not from the last run's queue
    terms_f = ROOT / "vidya/mt_terms" / f"{iso}.json"
    tdoc = json.loads(terms_f.read_text(encoding="utf-8"))
    terms = tdoc["terms"]
    have = {(k.partition("@")[0].lower(), k.partition("@")[2]) for k in terms}

    # sentence -> subjects/lessons
    rows = []
    for q in queue:
        r = store.get(q["en"])
        if not r:
            continue
        les = collections.defaultdict(set)
        for u in q["used_in"]:
            pack, _, lesson = u.partition(":")
            les[pack.rsplit("-", 1)[0]].add(lesson)
        for subj, ls in les.items():
            rows.append({"en": q["en"], "tr": r["tr"], "was": r.get("was", r["tr"]), "subject": subj, "lessons": ls})
    tok = collections.Counter(t for r in rows for t in set(re.findall(r"[\u0A80-\u0AFF]+", r["tr"])))
    for t, _ in tok.most_common(GU_STOP_TOP):
        GU_STOP.update(t[:n] for n in range(max(3, len(t) - 2), len(t) + 1))
    by_subj = collections.defaultdict(list)
    for r in rows:
        by_subj[r["subject"]].append(r)

    accepted, skipped = [], []
    for subj, rs in sorted(by_subj.items()):
        cand = collections.Counter()
        for r in rs:
            if r["tr"] != r["was"]:
                for g in grams(r["en"]):
                    cand[g] += 1
        for term in sorted(set(cand) | {w for w in WATCH if any(has_term(r["en"], w) for r in rs)}):
            if cand[term] < MIN_LESSONS and term not in WATCH:
                continue
            S = [r for r in rs if has_term(r["en"], term)]
            N = [r for r in rs if not has_term(r["en"], term)]
            if not S or (len(S) < MIN_SENTENCES and term not in WATCH):
                continue
            if term not in WATCH and not is_nounish(term):
                continue
            base = {"term": term, "subject": subj, "sentences": len(S)}
            if (term, "") in have or (term, subj) in have:
                if term in WATCH:
                    skipped.append({**base, "reason": "already in dictionary"})
                continue
            # score forms by coverage of approved sentences + correction evidence
            cov = collections.Counter(f for r in S for f in gu_forms(r["tr"]))
            best = None
            for f, c in cov.most_common(40):
                inN = sum(1 for r in N if has_form(r["tr"], f)) / max(1, len(N))
                inS = c / len(S)
                lift = inS / max(inN, 1e-3)
                if lift < MIN_LIFT:
                    continue
                fixed = {l for r in S if has_form(r["tr"], f) and not has_form(r["was"], f) for l in r["lessons"]}
                key = (c, len(fixed), len(f))
                if best is None or key > best[0]:
                    best = (key, f, fixed, lift)
            if best is None:
                if term in WATCH or cand[term] >= 3:
                    skipped.append({**base, "reason": "no specific Gujarati form (too generic)"})
                continue
            if best[0][0] / len(S) < 0.4:
                skipped.append({**base, "reason": "no single form covers 40% of sentences (meaning varies)"}) if (term in WATCH or len(S) >= 3) else None
                continue
            forms = [best[1]]
            miss = [r for r in S if not any(has_form(r["tr"], x) for x in forms)]
            if miss and MAX_FORMS > 1:  # try one more form covering the rest
                cov2 = collections.Counter(f for r in miss for f in gu_forms(r["tr"]))
                for f, c in cov2.most_common(20):
                    inN = sum(1 for r in N if has_form(r["tr"], f)) / max(1, len(N))
                    if c == len(miss) and (c / len(S)) >= 0.2 and (c / len(miss)) / max(inN, 1e-3) >= MIN_LIFT:
                        forms.append(f)
                        break
                miss = [r for r in S if not any(has_form(r["tr"], x) for x in forms)]
            fixed = {l for r in S if any(has_form(r["tr"], x) for x in forms) and not any(has_form(r["was"], x) for x in forms) for l in r["lessons"]}
            info = {**base, "forms": forms, "lift": round(best[3], 1), "lessons_corrected": sorted(fixed)[:8],
                    "lessons_corrected_n": len(fixed)}
            if miss:
                skipped.append({**info, "reason": "regression: form missing in a reviewed sentence",
                                "failing": [{"en": r["en"], "tr": r["tr"]} for r in miss[:3]]})
            elif len(fixed) < MIN_LESSONS:
                if term in WATCH or len(S) >= 3:
                    skipped.append({**info, "reason": f"corrected in fewer than {MIN_LESSONS} lessons"})
            else:
                accepted.append({**info, "examples": [{"en": r["en"], "tr": r["tr"]} for r in S[:2]]})

    # keep at most one accepted entry per (term-head, subject): drop bigrams whose unigram head already accepted with same form
    seen = {(a["subject"], tuple(a["forms"])) for a in accepted if " " not in a["term"]}
    accepted = [a for a in accepted if " " not in a["term"] or (a["subject"], tuple(a["forms"])) not in seen]

    # reviewer step
    mined = {(a["subject"], a["term"]): a for a in accepted}
    final = []
    for a in accepted:
        if (a["subject"], a["term"]) not in CURATE:
            skipped.append({**a, "reason": "rejected in review: mined form is context, not a translation of the term"})
    for (subj, term), forms in CURATE.items():
        S = [r for r in by_subj.get(subj, []) if has_term(r["en"], term)]
        miss = [r for r in S if not any(has_form(r["tr"], f) for f in forms)]
        fixed = {l for r in S if any(has_form(r["tr"], f) for f in forms) and not any(has_form(r["was"], f) for f in forms) for l in r["lessons"]}
        e = {"term": term, "subject": subj, "sentences": len(S), "forms": forms, "lessons_corrected_n": len(fixed),
             "lessons_corrected": sorted(fixed)[:8], "source": "mined" if (subj, term) in mined else "reviewer-added",
             "mined_forms": mined[(subj, term)]["forms"] if (subj, term) in mined else None}
        mine = terms.get(f"{term}@{subj}") == forms                    # entry written by an earlier run of this miner: re-verify it
        e["support_rewritten"] = sum(1 for r in S if r["tr"] != r["was"])
        e["support_confirmed_only"] = sum(1 for r in S if r["tr"] == r["was"])
        if ((term, "") in have or (term, subj) in have) and not mine:
            skipped.append({**e, "reason": "already in dictionary"})
        elif miss:
            skipped.append({**e, "reason": "regression: form missing in a reviewed sentence",
                            "failing": [{"en": r["en"], "tr": r["tr"]} for r in miss[:3]]})
        elif len(fixed) < MIN_LESSONS:
            skipped.append({**e, "reason": f"corrected in fewer than {MIN_LESSONS} lessons"})
        else:
            final.append({**e, "examples": [{"en": r["en"], "tr": r["tr"]} for r in S[:2]]})
    accepted = final

    out = {"language": iso, "rule": {"min_lessons": MIN_LESSONS, "max_forms": MAX_FORMS, "min_lift": MIN_LIFT,
                                      "scope": "term@subject always", "regression": "forms must appear in every reviewed sentence of the subject containing the term"},
           "author": AUTHOR, "accepted_n": len(accepted), "skipped_n": len(skipped),
           "accepted": accepted, "skipped": skipped}
    blob = json.dumps(out, ensure_ascii=False, indent=1, sort_keys=False)
    out["sha256"] = hashlib.sha256(blob.encode()).hexdigest()
    p = ROOT / "runs/engine" / f"recurring_terms_{iso}.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    if write:
        for s_ in skipped:                     # an earlier miner entry that no longer passes is taken out again
            k = f"{s_['term']}@{s_['subject']}"
            if s_.get("source") and s_["reason"] != "already in dictionary" and terms.get(k) == s_.get("forms"):
                del terms[k]
        for a in accepted:
            terms[f"{a['term']}@{a['subject']}"] = a["forms"]
        tdoc["terms"] = dict(sorted(terms.items()))
        terms_f.write_text(json.dumps(tdoc, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"accepted {len(accepted)}, skipped {len(skipped)} -> {p.relative_to(ROOT)}" + (" (dictionary updated)" if write else ""))
    return out


if __name__ == "__main__":
    main(sys.argv[1], "--write" in sys.argv)
