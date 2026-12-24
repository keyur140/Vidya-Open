# Vidya Open: corrections after the blind reading of the gap lessons (decision D69, addendum 10)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Two steps. The readers' verdicts (runs/gaps/sweep/grades) are never changed by either.

Step 1, by rule (`auto`): accepted alternatives of a blank that do not fit their sentence are removed. The key term stays.
  rule 1  an alternative that a reader named as not fitting or as wrong (the reader's words quote it)
  rule 2  the word before the blank is "a" or "an" and the alternative needs the other one
  rule 3  the alternative repeats the word that stands directly after or before the blank
Rules 2 and 3 run over every lesson, read or not, because readers reported that they had missed such cases.
A reader's quoted word is not removed where the reader's sentence says to accept or keep it, or calls it fine.

Step 2, by hand (`claim`, `show`, `submit`): every other finding of a reader goes to a fixer with the reader's words.
The tool adds two kinds of note for the fixer, over every lesson: the key term itself takes the other article (must be
changed), and an accepted answer is the key term in the other number while the words before the blank fix the number
(to be judged: "are called kelp" reads well, "are called intron" does not; no rule removes these).

  python3 gap_sweep_fix.py auto [--dry]         -> stores the removals as fixes; writes runs/gaps/sweep/auto_removed.json and fix_queue.json
  python3 gap_sweep_fix.py claim --worker W     -> a unit (up to 25 lessons of one field) or NONE
  python3 gap_sweep_fix.py show UNIT            -> the lessons of the unit with the readers' findings
  python3 gap_sweep_fix.py terms UNIT           -> key terms and titles already used in the unit's field
  python3 gap_sweep_fix.py submit UNIT FILE     -> checks and stores
      FILE: {"fixes": [{"ref", "set": {"dotted.path": value}, "why"} | {"ref", "lesson": {...}, "why"} | {"ref", "unchanged": true, "because", "why"}]}
      "because" (with "unchanged"): done_by_rule | reader_wrong | cannot_be_done_here
      "not_followed" (optional, with "set" or "lesson"): which finding of the reader was not followed, and why
      "wrong_field" (optional): the 4-digit field the fixer suggests when the lesson sits in the wrong field (no lesson is moved here)
      Records of round 1 (22 Dec 19:56 to 20:00 UTC) have kind "reader_not_followed" for every unchanged lesson and no "because".
  python3 gap_sweep_fix.py render OUTDIR        -> OUTDIR/UNIT.txt (as `show`) and OUTDIR/FIELD.terms.txt (as `terms`) for every open unit
  python3 gap_sweep_fix.py status
"""
from __future__ import annotations

import fcntl
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gap_collect as C                                         # noqa: E402
import gap_fix as F                                             # noqa: E402

DIR = C.GAPS / os.environ.get("VIDYA_SWEEP", "sweep")           # "sweep" = after the first reading; "sweep2" = after the second (addendum 11)
ROUND = {"sweep": "addendum 10", "sweep2": "addendum 11, second reading", "audit795": "addendum 13, sample audit 795", "sweep3": "addendum 14, third reading",
         "altsfix": "addendum 14, check of accepted answers", "fix566": "addendum 15, batch 566 of the first reading",
         "sweep3h": "addendum 15, second reading of the 55 lessons"}.get(DIR.name) or os.environ.get("VIDYA_SWEEP_ROUND") or f"addendum 14, reading {DIR.name}"
FIND, QUEUE, AUTO = DIR / "findings.json", DIR / "fix_queue.json", DIR / "auto_removed.json"
DONE, CLAIMS = DIR / "fix_done.jsonl", DIR / "fix_claims"
UNIT = 25
BECAUSE = ("done_by_rule", "reader_wrong", "cannot_be_done_here")   # why a fixer left a lesson as it is
GAP = C.G.GAP
QUOTED = re.compile(r"'([^']{2,80})'|\"([^\"]{2,80})\"|\u2018([^\u2019]{2,80})\u2019|\u201c([^\u201d]{2,80})\u201d")
PARTS = re.compile(r"quiz|body|example|glossary|picture|summary|title|easy|deeper|activity|mistake|objective|level|whole|caption")
SILENT_H = ("hour", "honest", "honor", "honour", "heir")
YOO = ("uni", "use", "usa", "usu", "uti", "uto", "ute", "ura", "ure", "uri", "uro", "ubi", "uku", "uvu", "unanim", "eu", "ew")
KEEP = re.compile(r"\b(?:accept|keep|use|leave)(?: only| just)?\b[^.;]*$", re.I)                    # "Accept only 'X' or 'Y'": X and Y stay
FINE = re.compile(r"^[\s,]*(?:is|are|reads?)(?: also)? (?:fine|right|correct|acceptable|well formed|well-formed|good|ok)\b", re.I)
AN_LETTERS = "AEFHILMNORSX"
SINGULAR_CUE = {"a", "an", "one", "each", "every", "another"}
PLURAL_CUE = re.compile(r"\b(?:are|were)(?: often| also| sometimes| usually| commonly| collectively| together)? (?:called|known as|termed|named)(?: the)?\s*$", re.I)
PLURAL_WORD = {"these", "those", "many", "several", "two", "three", "four", "five", "six", "both", "various", "multiple"}
STOP = {"the", "and", "for", "its", "his", "her", "are", "was", "not", "that", "this", "with", "from"}
LV = {0: "early childhood, ages 3 to 5", 1: "primary, ages 6 to 11", 2: "lower secondary", 3: "upper secondary", 4: "post-secondary vocational",
      5: "short-cycle tertiary", 6: "bachelor's degree", 7: "master's degree", 8: "doctoral"}      # as shown to the readers (gap_sweep.py)


def article(form: str) -> str | None:
    """The article the first word of an answer takes; None where the rule cannot tell."""
    first = re.split(r"[\s\-\u2013/]", form.strip())[0].strip("()'\"")
    if not first or not first[0].isascii() or not first[0].isalnum():
        return None
    if first[0].isdigit():
        return "an" if first[0] == "8" or re.match(r"1[18](\D|$)|1[18]\d{2}(\D|$)", first) else "a"
    if len(first) == 1:
        return "an" if first.upper() in AN_LETTERS else "a"
    if first.isupper() or re.fullmatch(r"[A-Z0-9]{2,6}s?", first):   # an initialism, read letter by letter
        if (len(first) >= 3 and re.search(r"[AEIOUY]", first[1:])) or first == "SQL":
            return None                                         # may be read as a word (NATO, RAM): not decided here
        return "an" if first[0] in AN_LETTERS else "a"
    if not first.islower() and not first.istitle():
        return None                                             # mixed case (mRNA, pH)
    w = first.lower()
    if w.startswith(SILENT_H):
        return "an"
    if w.startswith(("herb", "uniss", "hors")) or re.match(r"uni[dmn]", w):
        return None
    if w.startswith(("euler", "ytt")):
        return "an"
    if w.startswith(YOO) or w in ("one", "once"):
        return "a"
    return "an" if w[0] in "aeiou" else "a"


def singulars(t: str) -> set[str]:
    out = set()
    if t.endswith("ies") and len(t) > 4:
        out.add(t[:-3] + "y")
    if t.endswith("es") and len(t) > 3:
        out.add(t[:-2])
    if t.endswith("s") and not t.endswith("ss") and len(t) > 2:
        out.add(t[:-1])
    return out


def gate(l: dict) -> tuple[list[dict], list[str], list[str]]:
    """Rules 2 and 3 on one lesson: removals; what a fixer must change (the key term takes the other article); what a fixer must judge (number)."""
    rem, msg, ask = [], [], []
    for i, f in enumerate(l.get("facts") or []):
        m = GAP.search(f)
        if not m:
            continue
        key = m.group(1).strip()
        alts = [a.strip() for a in (m.group(2) or "").split("|") if a.strip()]
        before, after = f[:m.start()], f[m.end():]
        wb = re.search(r"([A-Za-z][\w\-']*)\s*$", before)
        wa = re.match(r"\s+([A-Za-z][\w\-']*)", after)
        wb, wa = (wb.group(1) if wb else ""), (wa.group(1) if wa else "")
        art = wb.lower() if wb in ("a", "an") or (wb in ("A", "An") and before.strip() == wb) else None
        if art:                                                 # rule 2
            if article(key) not in (None, art):
                msg.append(f"fact {i + 1}: the sentence has {art!r} before the blank but the key term {key!r} takes {article(key)!r}: rewrite the sentence so that the article fits (or put no article before the blank)")
            for a in alts:
                if article(a) not in (None, art) and article(key) in (None, art):
                    rem.append({"fact": i, "alt": a, "rule": 2, "why": f"{art} {a}"})
        for a in alts:                                          # rule 3
            if wa and len(wa) >= 3 and a.split()[-1].lower() == wa.lower() and key.split()[-1].lower() != wa.lower():
                rem.append({"fact": i, "alt": a, "rule": 3, "why": f"{a} {wa}"})
            elif wb and len(wb) >= 3 and wb.lower() not in STOP and a.split()[0].lower() == wb.lower() and key.split()[0].lower() != wb.lower():
                rem.append({"fact": i, "alt": a, "rule": 3, "why": f"{wb} {a}"})
        need = "s" if art or wb.lower() in SINGULAR_CUE else ("p" if PLURAL_CUE.search(before) or wb.lower() in PLURAL_WORD else None)
        if need:                                                # number: for a fixer to judge
            kl = key.lower()
            for a in alts:
                al = a.lower()
                if need == "s" and kl in singulars(al):
                    ask.append(f"fact {i + 1}: {wb!r} stands before the blank and the accepted answer {a!r} looks plural: read the sentence with it; remove it if the sentence is not well formed, keep it if it is (as in 'a request for proposals')")
                elif need == "p" and al in singulars(kl):
                    ask.append(f"fact {i + 1}: the words before the blank read as plural and the accepted answer {a!r} looks singular: read the sentence with it; remove it if the sentence is not well formed, keep it if it is (a mass noun, as in 'are called kelp')")
                elif need == "p" and kl in singulars(al):
                    ask.append(f"fact {i + 1}: the words before the blank read as plural but the key term {key!r} is singular and {a!r} is accepted too: check that every accepted answer makes a well-formed sentence (make the plural the key term, or reword, or remove what does not fit)")
    seen, out = set(), []
    for x in rem:
        if (x["fact"], x["alt"]) not in seen:
            seen.add((x["fact"], x["alt"]))
            out.append(x)
    return out, msg, ask


def named(l: dict, issue: dict) -> list[dict]:
    """Rule 1: the alternatives that a reader's finding quotes."""
    text = issue.get("where", "") + " " + issue.get("what", "")
    if "alternative" not in text.lower() and "accepted answer" not in text.lower():
        return []
    quotes = [m.group(0)[1:-1].strip().lower() for m in QUOTED.finditer(text) if not KEEP.search(text[:m.start()]) and not FINE.match(text[m.end():])]
    which = {int(n) - 1 for n in re.findall(r"\bfacts? (\d)", issue.get("where", "").lower())} | \
            {int(n) - 1 for n in re.findall(r"\bfacts? \d and (\d)", issue.get("where", "").lower())}
    out = []
    for i, f in enumerate(l.get("facts") or []):
        m = GAP.search(f)
        if not m or (which and i not in which):
            continue
        forms = [m.group(1).strip()] + [a.strip() for a in (m.group(2) or "").split("|") if a.strip()]
        for q in quotes:
            hit = [x for x in forms if len(x) >= 2 and (q == x.lower() or q.endswith(" " + x.lower()) or q.startswith(x.lower() + " ") or f" {x.lower()} " in q)]
            if hit:
                best = max(hit, key=len)
                if best.lower() != forms[0].lower() and (i, best) not in {(x["fact"], x["alt"]) for x in out}:
                    out.append({"fact": i, "alt": best, "rule": 1, "why": issue.get("what", "")[:160]})
    return out


def remove(l: dict, rem: list[dict]) -> tuple[dict, int]:
    l = json.loads(json.dumps(l))
    quiz = 0
    for i in {x["fact"] for x in rem}:
        gone = {x["alt"].lower() for x in rem if x["fact"] == i}

        def cut(m):
            return "[[" + "|".join([m.group(1)] + [a for a in (m.group(2) or "").split("|") if a.strip() and a.strip().lower() not in gone]) + "]]"
        l["facts"][i] = GAP.sub(cut, l["facts"][i])
        q = l.get("mcq") or {}
        bare = re.sub(r"^(a|an|the)\s+", "", str(q.get("correct", "")).strip(), flags=re.I).lower()
        if q.get("fact") == i and bare in gone:
            q["correct"], quiz = GAP.search(l["facts"][i]).group(1), 1
    return l, quiz


def handled(issue: dict, rem: list[dict]) -> bool:
    w = issue.get("where", "").lower().strip()
    return bool(rem) and issue.get("code") in ("S4", "M") and w.startswith("fact") and not PARTS.search(w) and "main answer" not in issue.get("what", "").lower() \
        and "key term" not in issue.get("what", "").lower()


def setpath(l: dict, path: str, value) -> None:
    cur = l
    ks = path.split(".")
    for k in ks[:-1]:
        cur = cur[int(k)] if isinstance(cur, list) else cur[k]
    k = ks[-1]
    if isinstance(cur, list):
        cur[int(k)] = value
    else:
        if k not in cur:
            raise KeyError(k)
        cur[k] = value


def done() -> dict:
    out = {}
    if DONE.exists():
        for x in DONE.read_text(encoding="utf-8").splitlines():
            if x.strip():
                d = json.loads(x)
                out[d["ref"]] = d
    return out


def stray(l: dict) -> list[str]:
    rest = json.dumps({k: v for k, v in l.items() if k != "facts"}, ensure_ascii=False)
    return ["'[[' or ']]' stands outside the facts"] if "[[" in rest or "]]" in rest else []


def terms_text(f: str, rows: list[dict], terms: dict, titles: dict) -> str:
    return (f"Titles already used in field {f}:\n" + "; ".join(sorted(titles[f] | {r['lesson'].get('title', '').lower() for r in rows}))
            + f"\n\nKey terms already used in field {f} (normalised):\n" + ", ".join(sorted(terms[f] | {k for r in rows for k in C.keys(r['lesson'])})) + "\n")


def unit_text(u: str, f: str, todo: list[str], q: dict, by: dict) -> str:
    out = [f"UNIT {u}: {len(todo)} lessons to correct (field {f})."]
    for ref in todo:
        it, r = q["items"][ref], by[ref]
        out.append(f"\nREF {ref} (level {r['level']} = {LV.get(r['level'], '')}; reader's verdict: {it['verdict']})")
        out += [f"  - [{iss['code']}] {iss['where']}: {iss['what']}" for iss in it["issues"]]
        out += [f"  - [rule] {m}" for m in it["tool"]]
        if it["removed_by_tool"]:
            out.append("  (already done by rule, nothing to do: removed alternative " + "; ".join(it["removed_by_tool"]) + ")")
        out.append(json.dumps(r["lesson"], ensure_ascii=False))
    return "\n".join(out) + "\n"


def main() -> None:
    cmd = sys.argv[1]
    CLAIMS.mkdir(parents=True, exist_ok=True)
    if cmd == "auto":
        dry = "--dry" in sys.argv
        rows = C.collect()
        find = json.loads(FIND.read_text(encoding="utf-8"))
        auto, items, n = {}, {}, Counter()
        extra = json.loads((DIR / "extra_notes.json").read_text(encoding="utf-8")) if (DIR / "extra_notes.json").exists() else {}   # ref -> notes of the coordinator
        lock = open(C.GAPS / "gap_fixes.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        fo = None if dry else F.FIX.open("a", encoding="utf-8")
        read = {x["ref"] for g in sorted((DIR / "grades").glob("grade_*.json")) for x in json.loads(g.read_text(encoding="utf-8"))["lessons"]}
        for r in rows:
            l, ref = r["lesson"], r["ref"]
            if ref not in read:                                 # the batch no reader finished: nothing is done to it here
                n["lessons_not_read_left_as_they_are"] += 1
                continue
            issues = (find.get(ref) or {}).get("issues") or []
            rem, done_issue = [], []
            for k, iss in enumerate(issues):
                got = named(l, iss)
                rem += got
                if handled(iss, got):
                    done_issue.append(k)
            grem, must, ask = gate(l)
            gmsg = must + ask
            have, once = set(), []
            for x in rem + grem:                                # each alternative once, the reader's naming first
                if (x["fact"], x["alt"].lower()) not in have:
                    have.add((x["fact"], x["alt"].lower()))
                    once.append(x)
            rem = once
            if rem:
                new, quiz = remove(l, rem)
                bad = C.G.check_lesson(new)
                if bad:
                    sys.exit(f"{ref}: {bad}")
                again, must, ask = gate(new)
                if again:
                    sys.exit(f"{ref}: a rule still finds {again}")
                gmsg = must + ask
                n["lessons_changed"] += 1
                n["quiz_answers_set_to_key_term"] += quiz
                for x in rem:
                    n[f"removed_rule_{x['rule']}"] += 1
                if fo:
                    fo.write(json.dumps({"ref": ref, "field": r["field"], "lesson": new, "written_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()),
                                         "why": f"accepted answer removed (D69 {ROUND}): " + "; ".join(f"rule {x['rule']}: {x['alt']!r} ({x['why'][:80]})" for x in rem)}, ensure_ascii=False) + "\n")
            gmsg = gmsg + list(extra.get(ref) or [])
            if rem or gmsg:
                auto[ref] = {"removed": rem, "issues_handled": done_issue, "for_writer": gmsg}
            left = [dict(iss, n=k) for k, iss in enumerate(issues) if k not in done_issue]
            if left or gmsg:
                items[ref] = {"field": r["field"], "level": r["level"], "verdict": (find.get(ref) or {}).get("verdict", "not flagged by a reader"),
                              "issues": left, "tool": gmsg, "removed_by_tool": [f"fact {x['fact'] + 1}: {x['alt']}" for x in rem]}
            if ref in find:
                n["read_lessons_with_findings"] += 1
                n["all_findings_handled_by_rule" if not left and not gmsg else "lessons_for_fixers_with_reader_findings"] += 1
            elif gmsg:
                n["lessons_for_fixers_from_rules_only"] += 1
        if fo:
            fo.close()
        byf = defaultdict(list)
        order = {r["ref"]: C.rank(r) for r in rows}
        for ref, it in items.items():
            byf[it["field"]].append(ref)
        units = {}
        for f, refs in sorted(byf.items()):
            refs.sort(key=lambda x: (items[x]["verdict"] != "serious", order[x]))
            for k in range(0, len(refs), UNIT):
                units[f"{f}-{k // UNIT + 1:02d}"] = refs[k:k + UNIT]
        n["units"], n["lessons_for_fixers"] = len(units), len(items)
        if not dry:
            AUTO.write_text(json.dumps(auto, ensure_ascii=False, indent=0), encoding="utf-8")
            QUEUE.write_text(json.dumps({"made_utc": time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), "units": units, "items": items}, ensure_ascii=False, indent=0), encoding="utf-8")
        else:
            (Path("/tmp") / "sweep_auto_dry.json").write_text(json.dumps({"auto": auto, "items": items}, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(dict(n), indent=1))
        return
    q = json.loads(QUEUE.read_text(encoding="utf-8"))
    dn = done()
    if cmd == "status":
        c = Counter(d["kind"] + (":" + d["because"] if d.get("because") else "") for d in dn.values())
        c["suggested_another_field"] = sum(1 for d in dn.values() if d.get("wrong_field"))
        c["units_set_aside"] = sum(1 for f in CLAIMS.iterdir() if f.read_text(encoding="utf-8").startswith("HELD"))
        print(json.dumps({"lessons_for_fixers": len(q["items"]), "units": len(q["units"]), "units_open": sum(any(x not in dn for x in v) for v in q["units"].values()), **dict(c)}))
    elif cmd == "claim":
        if "--worker" not in sys.argv or "--help" in sys.argv or "-h" in sys.argv:
            sys.exit("usage: gap_sweep_fix.py claim --worker NAME   (prints a unit, or NONE)")
        w = sys.argv[sys.argv.index("--worker") + 1]
        ser = lambda u: -sum(q["items"][x]["verdict"] == "serious" for x in q["units"][u])     # noqa: E731
        lk = open(DIR / "fix_claims.lock", "w")                 # one claim at a time: two runs could otherwise take the same lapsed claim
        fcntl.flock(lk, fcntl.LOCK_EX)
        for u in sorted(q["units"], key=lambda u: (ser(u), u)):
            c = CLAIMS / u
            if all(x in dn for x in q["units"][u]) or (c.exists() and time.time() - c.stat().st_mtime < 3600):
                continue
            if c.exists() and c.read_text(encoding="utf-8").startswith("HELD"):   # set aside by the coordinator: nobody takes it
                continue
            try:
                fd = os.open(c, os.O_CREAT | os.O_EXCL | os.O_WRONLY) if not c.exists() else None
            except FileExistsError:
                continue
            if fd is None:
                c.touch()
            else:
                os.write(fd, w.encode())
                os.close(fd)
            print(u)
            return
        print("NONE")
    elif cmd == "render":
        out = Path(sys.argv[2])
        out.mkdir(parents=True, exist_ok=True)
        rows = C.collect()
        by = {r["ref"]: r for r in rows}
        terms, _, titles = F.existing()
        n = 0
        for u, refs in q["units"].items():
            todo = [x for x in refs if x not in dn]
            if not todo:
                continue
            f = u.split("-")[0]
            (out / f"{u}.txt").write_text(unit_text(u, f, todo, q, by), encoding="utf-8")
            if not (out / f"{f}.terms.txt").exists() or u.endswith("-01"):
                (out / f"{f}.terms.txt").write_text(terms_text(f, [r for r in rows if r["field"] == f], terms, titles), encoding="utf-8")
            n += 1
        print(f"{n} units written to {out}")
    elif cmd in ("show", "terms"):
        u = sys.argv[2]
        f = u.split("-")[0]
        rows = [r for r in C.collect() if r["field"] == f]
        if cmd == "terms":
            terms, _, titles = F.existing()
            print(terms_text(f, rows, terms, titles))
            return
        by = {r["ref"]: r for r in rows}
        print(unit_text(u, f, [x for x in q["units"][u] if x not in dn], q, by))
    elif cmd == "submit":
        u, file = sys.argv[2], Path(sys.argv[3])
        f = u.split("-")[0]
        try:
            data = json.loads(file.read_text(encoding="utf-8"))
        except Exception as ex:                                  # noqa: BLE001
            sys.exit(f"FAIL\n- not JSON: {ex}")
        lock = open(C.GAPS / "gap_fixes.lock", "w")
        fcntl.flock(lock, fcntl.LOCK_EX)
        dn = done()
        rows = [r for r in C.collect() if r["field"] == f]
        by = {r["ref"]: r for r in rows}
        new, keep, errs = {}, {}, []
        for fx in data.get("fixes") or []:
            ref = fx.get("ref")
            if ref not in q["units"].get(u, []):
                errs.append(f"{ref}: not a lesson of unit {u}")
                continue
            if ref in dn:
                continue
            why = str(fx.get("why", "")).strip()
            if len(why) < 20:
                errs.append(f"{ref}: 'why' must say in a sentence what was changed, or why nothing was")
            if str(fx.get("wrong_field") or "") and not re.fullmatch(r"\d{4}", str(fx["wrong_field"])):
                errs.append(f"{ref}: 'wrong_field' is the 4-digit code of the field you suggest, for example \"0811\"")
            if fx.get("unchanged"):
                if fx.get("because") not in BECAUSE:
                    errs.append(f"{ref}: an unchanged lesson needs \"because\": one of {', '.join(BECAUSE)}")
                keep[ref] = why
                continue
            r = by[ref]
            l = json.loads(json.dumps(fx["lesson"] if "lesson" in fx else r["lesson"]))
            try:
                for p, v in (fx.get("set") or {}).items():
                    setpath(l, p, v)
            except (KeyError, IndexError, ValueError, TypeError) as ex:
                errs.append(f"{ref}: path not found in the lesson: {ex}")
                continue
            for k in ("level", "topic", "id"):
                if l.get(k) != r["lesson"].get(k):
                    errs.append(f"{ref}: {k} must stay {r['lesson'].get(k)!r}")
            if l == r["lesson"]:
                errs.append(f"{ref}: nothing was changed; to leave a lesson as it is use \"unchanged\": true with the reason")
            errs += [f"{ref}: {m}" for m in C.G.check_lesson(l) + C.length(l) + stray(l)]
            grem, gmsg, _ = gate(l)
            errs += [f"{ref}: accepted alternative {x['alt']!r} of fact {x['fact'] + 1} does not fit its sentence ({x['why']}): remove it" for x in grem] + [f"{ref}: {m}" for m in gmsg]
            new[ref] = {**r, "lesson": l}
        missing = [x for x in q["units"].get(u, []) if x not in dn and x not in new and x not in keep]
        if not errs and new:
            after = [new.get(r["ref"], r) for r in rows]
            left, before = F.problems(after, []), F.problems(rows, [])
            drop, drop0 = C.answers(after)["drop"], C.answers(rows)["drop"]
            for ref in new:
                errs += [f"{ref}: accepted alternative {a!r} must go ({why_}): remove it" for a, why_ in (drop.get(ref) or {}).items() if a not in (drop0.get(ref) or {})]
            for ref in new:
                errs += [f"{ref}: {p}" for p in left.get(ref, [])]
            for other, ps in left.items():
                if other not in new and len(ps) > len(before.get(other, [])):
                    errs.append(f"the change makes {other} a repeat: {ps[-1]}")
        if errs:
            print("FAIL (nothing stored)\n" + "\n".join("- " + e for e in errs[:60]))
            return
        stamp = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        why_of = {x.get("ref"): str(x.get("why", "")).strip() for x in data["fixes"]}
        part = {x.get("ref"): str(x["not_followed"]).strip() for x in data["fixes"] if str(x.get("not_followed") or "").strip()}
        more = {x.get("ref"): {k: x[k] for k in ("because", "wrong_field") if x.get(k)} for x in data["fixes"]}
        with F.FIX.open("a", encoding="utf-8") as fo:
            for ref, r in new.items():
                fo.write(json.dumps({"ref": ref, "field": f, "lesson": r["lesson"], "why": f"blind reading (D69 {ROUND}): " + why_of[ref], "written_utc": stamp}, ensure_ascii=False) + "\n")
        with DONE.open("a", encoding="utf-8") as fo:
            for ref in new:
                fo.write(json.dumps({"ref": ref, "unit": u, "kind": "corrected", "why": why_of[ref], **({"not_followed": part[ref]} if ref in part else {}),
                                     **{k: v for k, v in more.get(ref, {}).items() if k == "wrong_field"}, "written_utc": stamp}, ensure_ascii=False) + "\n")
            for ref, why in keep.items():
                fo.write(json.dumps({"ref": ref, "unit": u, "kind": "unchanged", "why": why, **more.get(ref, {}), "written_utc": stamp}, ensure_ascii=False) + "\n")
        print(f"PASS: {len(new)} corrected, {len(keep)} left as they are with a reason." + (f" STILL OPEN in this unit: {len(missing)} ({', '.join(missing[:5])}...)" if missing else " The unit is complete."))


if __name__ == "__main__":
    main()
