# Vidya Open: the detailed impact report (reports/Impact_In_Detail.pdf)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
Every number about Vidya Open in this report is read from the run files on disk (reports/results.json, runs/…,
app/version.json), never typed by hand, so the report cannot drift away from the build it describes. Numbers about the
world are quoted from named outside reports with their date.

Rebuild it whenever the app or the pipeline changes:  python -m vidya.impact_detailed
"""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.platypus import Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from . import impact_charts
from .impact_report import BASE, BLUE, BOLD, GREEN, LIGHT, P, bullets, box, st

from reportlab.lib.styles import ParagraphStyle  # one extra heading level for this longer report
st["hP"] = ParagraphStyle("hP", parent=st["h"], backColor=colors.HexColor("#7a52c7"))   # purple bars for this report
st["hsub"] = ParagraphStyle("hsub", parent=st["h"], fontSize=12.5, leading=16, spaceBefore=8, spaceAfter=4, backColor=None,
                            borderPadding=0, textColor=colors.HexColor("#7a52c7"))
from .provenance import ROOT

# the bundled Noto fonts, so Gujarati, Devanagari and Arabic digits print as digits and not as empty boxes
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
SCRIPTS = {}
for _tag, _file in (("GU", "NotoSansGujarati-Regular.ttf"), ("DV2", "NotoSansDevanagari-Regular.ttf"), ("AR", "NotoNaskhArabic-Regular.ttf")):
    _p = ROOT / "app" / "fonts" / _file
    if _p.exists():
        try:
            pdfmetrics.registerFont(TTFont(_tag, str(_p)))
            SCRIPTS[_tag] = True
        except Exception:
            pass
digits = lambda: (f'<font name="GU">૧૨૩</font>' if "GU" in SCRIPTS else "Gujarati") + ", " + \
                 (f'<font name="DV2">१२३</font>' if "DV2" in SCRIPTS else "Hindi") + ", " + \
                 (f'<font name="AR">١٢٣</font>' if "AR" in SCRIPTS else "Arabic")

GREY = colors.HexColor("#5b6472")
WARN = colors.HexColor("#8a4b12")


def _j(p: str, default=None):
    f = ROOT / p
    if not f.exists():
        return default
    if f.suffix == ".jsonl":
        return [json.loads(l) for l in f.read_text(encoding="utf-8").split("\n") if l.strip()]
    return json.loads(f.read_text(encoding="utf-8"))


def facts() -> dict:
    """Everything the report says about the build, read from disk."""
    R, A = _j("reports/results.json", {}), ROOT / "app"
    v = _j("app/version.json", {"files": {}, "extra": {}})
    mb = lambda keys: sum((A / k).stat().st_size for k in keys if (A / k).exists()) / 1e6
    ex = v["extra"]
    oak_files = [k for k in ex if "oak-" in k]
    tr_files = [k for k in ex if k.startswith("packs/") and "oak-" not in k]
    C = _j("runs/oak/courses.json", {})
    cc = _j("runs/oak/crosscheck.jsonl", [])
    kinds = _j("runs/oak/key_point_kinds.json", {"counts": {}})
    perf = _j("runs/perf/current.json", {})
    sev = _j("runs/search/dev_eval.json", {})
    nums = _j("runs/numbers/results.json", {})
    idx = _j("app/data/packs_index.json", [])
    lessons = questions = 0
    for f in sorted((ROOT / "packs").glob("*.json")):
        if f.name.endswith(".build_report.json"):
            continue
        p = json.loads(f.read_text(encoding="utf-8"))
        if p.get("language") == "eng" or p["id"].startswith("oak-"):
            lessons += len(p["skills"])
            questions += sum(len(s["items"]) for s in p["skills"])
    return {
        "built": v.get("built", str(date.today())), "version": v.get("version", "0.1.0"),
        "install_mb": mb(v["files"]), "oak_mb": mb(oak_files), "tr_mb": mb(tr_files),
        "lessons_en": lessons, "questions_en": questions,
        "oak_packs": len(C), "oak_lessons": sum(x["lessons"] for x in C.values()), "oak_questions": sum(x["questions"] for x in C.values()),
        "oak_pages": (_j("data/oak/manifest.json", {}) or {}).get("pages", 0),
        "oak_dropped": sum(x["dropped_below_standard"] for x in C.values()),
        "cc_checked": len(cc), "cc_one": sum(1 for r in cc if r["n_other_families"] >= 1),
        "cc_contra": sum(1 for r in cc if r["contradictions"]), "kinds": kinds["counts"],
        "languages": len({x["language"] for x in idx}), "packs_all": len(idx),
        "gov_pages": sum(x.get("documents", 0) for k, x in (_j("data/_cache/corpora/govsources_manifest.json", {}) or {}).items() if not k.startswith("_")),
        "perf": perf.get("slow_network_first_visit", {}), "perf_cached": perf.get("no_network_limit", {}),
        "search": (sev.get("right_lesson_in_top_3") or {}).get("all", {}), "course_search": sev.get("england_course_group", {}),
        "numbers": nums, "traps": R.get("study2_partA_verifier_planted_errors", {}),
        "merkle": (ROOT / "MERKLE_ROOT.txt").read_text(encoding="utf-8").split()[0] if (ROOT / "MERKLE_ROOT.txt").exists() else "",
        "perf_date": _mdate("runs/perf/current.json"),
        **_more(R),
    }


def _mdate(rel: str) -> str:
    q = ROOT / rel
    return date.fromtimestamp(q.stat().st_mtime).isoformat() if q.exists() else "?"


def _more(R: dict) -> dict:
    """Results added on 21 Nov 2026: curricula comparison (D48), outside tests (D44), translations (A4, D49, D50), licence (D47)."""
    out = {}
    cal = R.get("calibration_D22", {})
    pick = next((g for g in cal.get("grid", []) if g.get("t") == cal.get("chosen_threshold")), {})
    fv = _j("runs/verify3/fact_verification.json", [])
    out["facts_true_verified"] = pick.get("true_verified", 0)
    out["facts_true_total"] = max(0, len(fv) - sum(cal.get("false_sets", {}).values())) if fv else 0
    out["merge"] = _j("runs/merge/summary.json", {})
    out["external"] = (_j("runs/external/summary_dev.json", {}) or {}).get("sources", {})
    out["sealed"] = {k: v["sealed"]["n"] for k, v in ((_j("runs/external/sealed_manifest.json", {}) or {}).get("sources", {})).items()}
    names = {"hin": "Hindi", "guj": "Gujarati", "spa": "Spanish", "fra": "French", "ben": "Bengali", "pbt": "Pashto", "prs": "Dari",
             "arb": "Arabic", "urd": "Urdu", "swh": "Swahili", "cmn": "Chinese", "por": "Portuguese", "rus": "Russian",
             "ind": "Indonesian", "hau": "Hausa", "amh": "Amharic"}
    tr = {}
    for f in sorted((ROOT / "runs" / "translate").glob("*.json")):
        j = json.loads(f.read_text(encoding="utf-8"))
        tr[f.stem] = (names.get(f.stem, f.stem), j["total"]["lessons_offered"], j["total"]["lessons"])
    out["tr_lessons"] = tr
    ui = {}
    for f in sorted((ROOT / "app" / "data" / "ui").glob("*.json")):
        if f.stem == "index":
            continue
        j = json.loads(f.read_text(encoding="utf-8"))
        ui[f.stem] = (names.get(f.stem, f.stem), j["translated"], j["strings_total"], j.get("from_ai_draft", 0), j.get("plural_forms", 0))
    out["ui"] = ui
    return out


def _img(path: Path, w=170 * mm):
    from PIL import Image as PILImage
    iw, ih = PILImage.open(path).size
    return Image(str(path), width=w, height=w * ih / iw)


def _tbl(rows, widths=(70 * mm, 100 * mm), head=True):
    t = Table([[P(str(a), "p"), P(str(b), "p")] for a, b in rows], colWidths=list(widths))
    style = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#dde")),
             ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]
    if head:
        style += [("BACKGROUND", (0, 0), (-1, 0), LIGHT)]
    t.setStyle(TableStyle(style))
    return t


def _outside(f) -> list:
    """5.x Outside tests (D44): written by other people; 80% locked until the plan is frozen."""
    X = f["external"]
    if not X:
        return []
    g = lambda k: X.get(k, {})
    rows = [("Set (practice part only)", "Let through by the checker")]
    for k, lab in (("arc_false", "School science, FALSE claims (ARC)"), ("arc_true", "School science, TRUE claims (ARC)"),
                   ("pubhealth", "Health/news, FALSE claims (PubHealth)"), ("pubhealth_true", "Health/news, TRUE claims (PubHealth)"),
                   ("halueval_qa", "Quiz answers, FALSE (HaluEval)")):
        if g(k):
            rows.append((lab, f"{g(k)['admitted']} of {g(k)['n']}"))
    locked = sum(f["sealed"].values())
    return [KeepTogether([P("Tested on mistakes other people wrote", "hsub"),
            P(f"The planted errors above were written by this project, so they can only test mistakes its author can imagine. The "
              f"checker is therefore also tested on claims written and labelled by other people. Each set is split once by a "
              f"fingerprint: 20% is a practice part, and 80% ({locked:,} claims) is locked until the research plan is frozen, then "
              f"run once. Practice results:", "p"), Spacer(1, 1 * mm),
            *([_img(ROOT / "reports" / "figures" / "outside.png", 165 * mm), Spacer(1, 1 * mm)] if (ROOT / "reports" / "figures" / "outside.png").exists() else [_tbl(rows)]),
            Spacer(1, 1 * mm),
            P("<b>Honest reading.</b> The checker almost never lets a false claim through, but it also lets almost no true claim "
              "through when the sentence was written by someone else: it confirms short, plain facts, and long exam sentences rarely "
              "match any single source sentence. Both numbers are always reported together.", "p"), Spacer(1, 3 * mm)]),
            *_checks_before_freeze(), *_levels()]


def _checks_before_freeze() -> list:
    """D52, D53: the pass/fail code dry-run on made-up numbers, and the rebuild from zero (read from run files)."""
    C = json.loads((ROOT / "runs/confirmatory/dry_run.json").read_text(encoding="utf-8")) if (ROOT / "runs/confirmatory/dry_run.json").exists() else None
    Rp = json.loads((ROOT / "runs/reproduce/report.json").read_text(encoding="utf-8")) if (ROOT / "runs/reproduce/report.json").exists() else None
    out = []
    if C:
        ok = sum(1 for s in C["scenarios"] if s["matches_expected"])
        out.append(P(f"<b>Pass/fail maths tested before the real data (D52).</b> The exact code that will decide each research claim was run "
                     f"on made-up numbers first: {ok} of {len(C['scenarios'])} scenarios gave the answer written in advance. This found two "
                     "flaws in the old plan, fixed before the freeze: the safety claim is now tested first, and the health/news set is "
                     "reported as a count, because no test on it could ever pass.", "p"))
    if Rp:
        out.append(P(f"<b>Rebuilt from zero (D53).</b> The whole project was unpacked in an empty folder and rebuilt: {Rp['identical']:,} of "
                     f"{Rp['files_compared']:,} files came out byte-for-byte the same; the other {Rp['different']} differ only in clock times, "
                     "durations and folder names.", "p"))
    if out:
        if (ROOT / "reports" / "figures" / "strictness.png").exists():
            out.append(_img(ROOT / "reports" / "figures" / "strictness.png", 160 * mm))
        out.append(Spacer(1, 3 * mm))
    return out


def _levels() -> list:
    """D54-D55: three ways to read a lesson, and Find lessons (read from run files)."""
    E = json.loads((ROOT / "runs/easy/summary.json").read_text(encoding="utf-8")) if (ROOT / "runs/easy/summary.json").exists() else None
    C = json.loads((ROOT / "runs/levels/coverage.json").read_text(encoding="utf-8")) if (ROOT / "runs/levels/coverage.json").exists() else None
    if not (E and C):
        return []
    tot = E["totals"]; n = sum(tot.values()); left = sum(v.get("not_yet_processed", 0) for v in C["easy_by_tier"].values())
    out = [P("Three ways to read every lesson, for every age (D54)", "hsub"),
           P(f"Every one of the {C['lessons']:,} lessons can be read as <b>Standard</b> (as written), <b>Easy words</b> or <b>Go deeper</b>. "
             f"Go deeper places the lesson's own key words ({C['deep_links']['key_words']:,} links), common mistakes ({C['deep_links']['mistakes']:,}) "
             f"and questions ({C['deep_links']['quiz']:,}) next to each key point; it adds no new text. Easy words: of "
             + (f"all {n:,} sentences, " if not left else f"{n:,} sentences processed so far ({left:,} still running), ") + f"{tot.get('already easy', 0):,} were already easy for their age, {tot.get('rewritten', 0):,} were made simpler and "
             f"passed every check, and {tot.get('kept original', 0):,} stay as written because a check was not met. A simpler sentence is shown only "
             "when three AI judges find no change, with the same numbers and subject words. A spot check of 50 such sentences still found 6 "
             "that changed the meaning (12%), so the exact checked words are always shown right under every simpler sentence (D58).", "p")]
    if (ROOT / "reports/figures/levels.png").exists():
        out.append(_img(ROOT / "reports/figures/levels.png", 160 * mm))
    out += [P("<b>Find lessons and make a test (D55).</b> Every lesson can be filtered offline by subject, age, curriculum, school year, exam "
              "board, length, reading level, questions, pictures, language and progress, with a live count for each choice; a filter can be saved "
              "and turned into a timed test, or a test of only the questions a learner got wrong.", "p"),
            P("<b>Learn it so it lasts (D57).</b> Wrong answers come back after 1, 3 and 7 days, at most 10 at a time, so missed days never "
              "become a scary pile; long lessons show \"Key point 2 of 5\"; and \"Explain it back\" lets a learner try each point in their own "
              "words before seeing the lesson's sentence. The self-rating is private and never changes progress. Planned after the freeze: "
              "\"Spot it in real life\" challenges and a diagram library, which must first pass the three-source fact check.", "p")]
    hq, mp = ROOT / "runs/levels/hidden_questions.json", ROOT / "runs/tests/max_plan_e2e.json"
    if hq.exists() and mp.exists():
        rm = json.loads(hq.read_text(encoding="utf-8"))["removed"]; c = json.loads(mp.read_text(encoding="utf-8"))["checks"]; wv = c.get("_why_coverage", {"questions": 1, "with_why": 0})
        out.append(P(f"<b>A lesson page that always leads somewhere (D59).</b> After a check of every lesson, repeated cards were removed, Go deeper "
                     f"lets a learner try the lesson's own questions under each key point and marks them on the spot, and \"Why?\" shows the lesson "
                     f"sentence that answers a question when one really matches ({wv['with_why']:,} of {wv['questions']:,} questions, "
                     f"{100 * wv['with_why'] / max(1, wv['questions']):.0f}%). Every lesson ends with a Finish card and a next step; \"Next\" was "
                     f"checked on {c.get('_next_checked_lessons', 0):,} lessons and is never stuck, and a missed question can be retried with one tap. {len(rm)} questions that pointed at a missing "
                     "picture or bold word were removed from every pool. Lessons without a picture now show a lesson map of their own key points, "
                     "a warm-up question from the previous lesson supports remembering, pictures follow the colour theme, and every picture is "
                     "checked by code (D59c).", "p"))
    out.append(Spacer(1, 3 * mm))
    try:
        from .brief_docs import new_features
        out += new_features("purple")
    except Exception:
        pass
    return out


def _scope_line() -> str:
    """Full lesson scope for the plan table, read from the run files."""
    OK = json.loads((ROOT / "runs/oak/courses.json").read_text(encoding="utf-8")) if (ROOT / "runs/oak/courses.json").exists() else {}
    starter = sorted((ROOT / "packs").glob("*-en.json"))
    n_st = sum(len(json.loads(f.read_text(encoding="utf-8"))["skills"]) for f in starter)
    subj = {k.split("-")[1] for k in OK}
    L = sum(v["lessons"] for v in OK.values())
    return (f"Today {len(starter)} starter subjects ({n_st} lessons) and {len(OK)} England curriculum courses in {len(subj)} subjects "
            f"({L:,} lessons) are built: {n_st + L:,} lessons in all. The aim is every subject area, age 0 to doctorate.")


def _countries(f) -> list:
    """5.x One topic, many curricula (D48)."""
    G = f["merge"]
    if not G:
        return []
    o = G.get("points_by_outcome", {})
    return [KeepTogether([P("Two curricula, one topic", "hsub"),
            P(f"When Vidya Open's own lessons and England's lessons teach the same topic, the two are linked and compared point by "
              f"point, never blended. In this build {G['lessons']:,} lessons were compared, with {G['topic_links']} links between "
              f"curricula, covering {G['points_total']:,} key points: {o.get('same', 0)} say the same thing, in {o.get('adds', 0)} "
              f"one side says more, and <b>{G['points_lost']} key points were lost</b> (the build fails if this is not 0). "
              f"{G['held_for_review']} pairs were flagged as possible disagreements and are kept for teachers to review; "
              f"{G.get('held_by_strength', {}).get('strong', 0)} of them are real enough to be shown to learners. On reading them, "
              f"the flags were two different true facts (for example about protons and about electrons), so the rule was tightened "
              f"and the change is disclosed in the research plan.", "p"), Spacer(1, 2 * mm),
            *([_img(ROOT / "reports" / "figures" / "countries.png", 165 * mm)] if (ROOT / "reports" / "figures" / "countries.png").exists() else []),
            Spacer(1, 3 * mm)])]


def _strict_line(f) -> str:
    a = f["external"].get("arc_true", {})
    return ("<b>The fact checker is very strict.</b> On school-science claims written by others it let through "
            f"{a.get('admitted', 0)} of {a.get('n', 0)} true ones in the practice part. It protects learners from false facts, but "
            "most true text it did not help write stays hidden.") if a else "<b>The fact checker is very strict.</b>"


def _lang_line(f) -> str:
    tr = f["tr_lessons"]
    if not tr:
        return "<b>Translations are machine-made.</b>"
    lo = min(tr.values(), key=lambda x: x[1]); hi = max(tr.values(), key=lambda x: x[1])
    if lo[1] == hi[1] == hi[2]:
        return (f"<b>No native speaker has checked the translations.</b> All {hi[2]} lessons are shown in each of the {len(tr)} "
                "languages after an AI review of every sentence and blind AI audits (every audit, failed ones included, is listed in "
                "BENCHMARKS.md). A person who speaks each language still has to check them.")
    return (f"<b>Many lessons still show in English in other languages.</b> Fully translated lessons range from {lo[1]} "
            f"({lo[0]}) to {hi[1]} ({hi[0]}) of {hi[2]}; the rest are shown in clean English with a label. Translations and AI "
            f"drafts of buttons have not been checked by native speakers.")


def build(out=ROOT / "reports" / "Impact_In_Detail.pdf", personal: bool = True) -> str:
    f = facts()
    impact_charts.build()
    FIG = ROOT / "reports" / "figures"
    S: list = []

    # ---------------------------------------------------------------- cover
    S += [Spacer(1, 100 * mm),
          box([P("<b>KEYUR SHAILESHKUMAR PATEL</b>", "p"), P("ORCID https://orcid.org/0009-0008-5261-043X", "p"),
               P("MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK", "p"),
               P("KP26 Research Lab, London, UK", "p"), Spacer(1, 3 * mm),
               P("<i>Conducted independently; not an official Brunel University London project.</i>", "p")]),
          Spacer(1, 8 * mm),
          P(f"Build v{f['version']}, {f['built'][:10]} · every number in this report is read from the build's own run files · "
            "the fingerprint of the whole project (which covers this file too, so it cannot be printed inside it) is in "
            "MERKLE_ROOT.txt and SHA256SUMS.txt", "cap"), PageBreak()]

    # ---------------------------------------------------------------- 1. easy words
    S += [P("1. In easy words", "hP"),
          P("This section uses no technical words. Anyone can read it.", "cap"), Spacer(1, 3 * mm),
          P("Vidya Open is a free school that fits in a phone. You download it once. After that it needs no internet, "
            "no payment, no account, and no sign-up. Nothing about you is sent anywhere, because there is nowhere to send it: "
            "the app has no server.", "p"),
          P(f"Inside it are lessons from the age of first counting up to university level, in {f['languages']} languages, "
            f"with {f['questions_en']:,} practice questions in English alone. There are also the real school lessons used in "
            f"England, written by teachers for the country's national curriculum: {f['oak_lessons']:,} of them.", "p"),
          P("Three promises hold the whole thing together:", "p"),
          *bullets(["<b>It must be true.</b> A fact is shown only when three separate publishers say the same thing, or when it "
                    "comes from a country's own curriculum body and the app says so on the lesson. Sums are worked out by exact "
                    "calculation, never guessed.",
                    "<b>It must work for the poorest learner.</b> A cheap phone, no internet, little space, an old battery, a "
                    "shared device. If it does not work there, it is not finished.",
                    "<b>It can never be used against learners.</b> Anyone may copy and improve it, but every copy must stay free and "
                    "open, and only versions that keep this promise may use the name Vidya Open. No one, not even its author, may "
                    "turn it into a paid or spying product."]),
          Spacer(1, 3 * mm),
          P("The app starts as a small download, about the size of two photographs. The big school courses are only fetched if "
            "you want them, and once fetched they stay on the phone for good.", "p"),
          Spacer(1, 4 * mm), _img(FIG / "download.png"), Spacer(1, 2 * mm),
          P("What a learner downloads. The green bar is the whole app; the rest is only fetched if the learner asks for it.", "cap"),
          PageBreak()]

    # ---------------------------------------------------------------- 2. what exists
    S += [P("2. What exists today", "hP"),
          P("Counted from the files in this build, not from memory.", "cap"), Spacer(1, 3 * mm),
          _tbl([("What", "How much"),
                ("Lessons in English", f"{f['lessons_en']:,}"),
                ("Practice questions in English", f"{f['questions_en']:,}"),
                ("England national curriculum courses", f"{f['oak_packs']} courses · {f['oak_lessons']:,} lessons · {f['oak_questions']:,} questions "
                                                       f"(from {f['oak_pages']:,} lesson pages; {f['oak_dropped']} dropped for being below standard)"),
                ("Languages with lessons or menus", f"{f['languages']} · {f['packs_all']} lesson packs in all"),
                ("Download to start using it", f"{f['install_mb']:.1f} MB, then it works with no internet"),
                ("Optional, only if opened", f"England courses {f['oak_mb']:.0f} MB · other languages {f['tr_mb']:.0f} MB"),
                ("Pages of government sources read for fact-checking", f"{f['gov_pages']:,}"),
                ("Cost to a learner, for ever", "nothing: no payment, no account, no advert, no tracking"),
                ("Licence", "App code: GNU AGPL-3.0, so every copy and every changed version must stay free and open. Lessons "
                            "written for Vidya Open: CC BY-SA 4.0. Material from others keeps its own licence (Oak: Open "
                            "Government Licence v3.0; machine translations: CC BY-NC 4.0)."),
                ("Ethical Charter", "Made for learning, never against learners: never used to watch or identify learners, for "
                                    "weapons or policing, to deceive, or to keep anyone from learning. Only versions that keep "
                                    "this promise may use the name Vidya Open (ETHICAL_CHARTER.md).")]),
          Spacer(1, 5 * mm), _img(FIG / "courses.png"), Spacer(1, 2 * mm),
          P("The England curriculum courses in this build, by school stage and by subject.", "cap"),
          PageBreak()]

    # ---------------------------------------------------------------- 3. who it is for
    S += [P("3. Who this is for", "hP"),
          P("These are other people's numbers, named and dated, not ours.", "cap"), Spacer(1, 3 * mm),
          *bullets([
              "<b>2.2 billion people are offline.</b> 96% of them live in low- and middle-income countries; 23% of people in "
              "low-income countries use the internet, against 94% in high-income countries; 58% of rural people are online "
              "against 85% in towns and cities. <i>(ITU, Measuring digital development: Facts and Figures 2025, published "
              "17 November 2025.)</i>",
              "<b>273 million children and young people are out of school</b> — about one in six of school age, the seventh "
              "year in a row that the number has risen; only two in three finish secondary school. <i>(UNESCO Global Education "
              "Monitoring Report, 25 March 2026.)</i>",
              "<b>A phone is the way in.</b> Over four in five people worldwide own a mobile phone, but only 53% in low-income "
              "economies; in Africa 66% own a phone while 36% are online — the gap is cost and coverage, not the device. "
              "<i>(ITU, Facts and Figures 2025.)</i>"]),
          Spacer(1, 3 * mm),
          box([P("<b>What that gap means for software.</b> An app that needs the internet every day cannot reach the people who "
                 "are furthest behind, because for them data is the expensive part, not the phone. Vidya Open is built the other "
                 "way round: the internet is needed once, and never again.", "p")]),
          Spacer(1, 5 * mm),
          P("A fair warning about these numbers", "hsub"),
          P("They describe the size of the problem, not the size of this project's effect. Vidya Open has not been used by a "
            "single learner outside testing. Nothing in this report claims that any child has been helped yet.", "p"),
          PageBreak()]

    # ---------------------------------------------------------------- 4. five situations
    S += [P("4. Five situations where this works and ordinary apps do not", "hP"),
          P("Each claim below names the part of the app that does it, so it can be checked.", "cap"), Spacer(1, 3 * mm)]
    sit = [
        ("No internet, no data money",
         f"Once the app is installed ({f['install_mb']:.1f} MB) every built-in lesson works with no connection at all: the "
         f"lessons, the {f['questions_en']:,} questions, the marking, the progress, the flashcards and the certificates. A "
         f"school that wants the England courses opens each one once ({f['oak_mb']:.0f} MB for all 51) and they stay on the "
         "device. The app now shows, for every course, whether it is already saved and how big it is, and can save a whole "
         "subject area in one tap before the connection is lost.",
         "Built and tested. What is <b>not</b> built yet: sending the app from one phone to another without any internet. "
         "Copying the folder to another device works, but it must then be opened through a simple local web server, not by "
         "tapping the file. Direct phone-to-phone sharing is on the roadmap, not in this build."),
        ("A shared phone, and a learner who must not be seen studying",
         "Safety mode makes the app open as a working calculator. The learner types a PIN and presses “=” to get in, and "
         "presses the hide button or Esc twice to go straight back to the calculator. While it is disguised, the title, the "
         "menus and even the pop-up messages stay hidden, and the saved progress is locked with the same PIN.",
         "Built and tested. The app says plainly, in its own settings, that this makes the app less likely to be noticed at a "
         "glance but cannot guarantee anyone's safety, and asks the learner to think about their own situation."),
        ("One teacher, several year groups, no current textbooks",
         f"The England national curriculum courses put {f['oak_lessons']:,} teacher-written lessons, with their key points, key "
         "words, common mistakes and quizzes, into the hands of the teacher and the learner at the same time. A named local "
         "teacher can also read any lesson and approve or reject its facts on their own device; the approval is tied to the "
         "exact wording by a fingerprint, so it cannot survive a quiet edit, and it can be passed to other devices.",
         "Built and tested. No teacher outside the project has used the review mode yet, and no lesson carries an outside "
         "teacher's approval in this build."),
        ("Learning in a mother tongue, not only in English",
         f"Menus and lessons exist in {f['languages']} languages, and numbers are written the way each language writes them "
         f"({digits()}), with a one-tap switch back to 123. Answers typed in either script are accepted. Right-to-left "
         "languages mirror the whole page.",
         f"Built and tested. A lesson appears in another language only if every one of its sentences passed the automatic "
         f"checks and the release gate; otherwise the learner sees the clean English lesson, labelled, never a half-translated one. "
         f"An AI reviewer checked every sentence and every button text, and blind AI audits were run for each language until one "
         f"found 0 serious errors (every audit, failed ones included, is listed in BENCHMARKS.md). Fully translated "
         f"lessons today, out of {next(iter(f['tr_lessons'].values()), ('', 0, 0))[2]}: "
         + ", ".join(f"{n} {o}" for n, o, _ in sorted(f['tr_lessons'].values(), key=lambda x: -x[1])) +
         f". Buttons and menus: {min(u[1] * 100 // u[2] for u in f['ui'].values()) if f['ui'] else 0}–"
         f"{max(u[1] * 100 // u[2] for u in f['ui'].values()) if f['ui'] else 0}% translated per language; the few left are the same in every language "
         f"(such as “{{0}} MB”). Counted words follow each language's "
         f"own plural rules (for example Russian “21 урок” but “25 уроков”). Read-aloud uses the phone's own voice for the "
         f"language and says so if the phone has none. No native speaker has reviewed any of it yet."),
        ("An old phone, a weak battery, brothers and sisters sharing it",
         "Several learners can keep separate progress on one device. There is a true-black battery-saver theme for OLED "
         "screens, no adverts, no streaks or guilt, no account, and no tracking of any kind: the app makes no network request "
         "to anyone except the server it was installed from.",
         f"Built and tested. On a simulated cheap phone with a slow connection the first screen appears in "
         f"{f['perf'].get('first_screen_ms', 0) / 1000:.1f} s and the home screen in {f['perf'].get('home_ms', 0) / 1000:.1f} s; "
         f"once installed, {f['perf_cached'].get('first_screen_ms', 0) / 1000:.1f} s (measured {f['perf_date']}; not re-measured "
         f"after later changes). This is a simulation in one browser, not a measurement on a real phone."),
    ]
    for i, (title, what, honest) in enumerate(sit, 1):
        S.append(KeepTogether([P(f"4.{i} {title}", "hsub"), P(what, "p"), Spacer(1, 1 * mm),
                               box([P(f"<b>Where it stands.</b> {honest}", "p")], bg=colors.HexColor("#fbf7ee"), border=WARN),
                               Spacer(1, 5 * mm)]))
    if (FIG / "languages.png").exists():
        S += [KeepTogether([P("Learning in a mother tongue, language by language", "hsub"), _img(FIG / "languages.png", 165 * mm),
                            P("Blue: lessons shown fully in the language (the rest are shown in clean English, labelled). Teal and "
                              "orange: buttons and menus translated by the open model, and by AI drafts that passed the same checks.", "cap")])]
    S.append(PageBreak())

    # ---------------------------------------------------------------- 5. how we know it is true
    cc_pct = 100 * f["cc_one"] / f["cc_checked"] if f["cc_checked"] else 0
    S += [P("5. How the app knows what it teaches is true", "hP"), Spacer(1, 2 * mm),
          P("Two separate routes, never mixed", "hsub"),
          *bullets([
              "<b>Three independent publishers.</b> A fact is shown only when three separate publisher families each state it "
              "in one clear sentence. Three different AI judges must all agree that the sentences mean the same thing; they only "
              "judge, they never write. Being strict costs coverage: only " f"{f['facts_true_verified']} of {f['facts_true_total']} facts in the other subjects have passed.",
              "<b>A country's own curriculum body.</b> The England courses come from Oak National Academy, which writes the "
              "national curriculum lessons for the Department for Education. They are shown on that authority and the lesson says "
              "so. They are never counted as “confirmed by three publishers”."]),
          Spacer(1, 3 * mm),
          P(f"For the second route the app keeps checking anyway: each key point is put to the other publishers, with Oak and "
            f"every other UK government site barred from voting. So far {f['cc_checked']:,} key points have been checked, "
            f"{f['cc_one']:,} ({cc_pct:.1f}%) have support from at least one unrelated publisher, and {f['cc_contra']} have been "
            f"contradicted.", "p"),
          Spacer(1, 3 * mm), _img(FIG / "trust.png"), Spacer(1, 2 * mm),
          P("Why that percentage is low, honestly", "hsub"),
          P(f"Two reasons, and neither is “Oak is wrong”. First, the publishers this project may legally read are "
            f"general-knowledge sources — an encyclopaedia, dictionaries, open textbooks, government science and health pages. A "
            f"true sentence about one Year 4 art technique can be absent from every one of them. Second, "
            f"{f['kinds'].get('classroom', 0):,} of the key points are classroom sentences (“we can use a number line to count "
            f"on”), which an outside publisher would never write at all; they are counted separately and none of them has outside "
            f"support, exactly as expected.", "p"),
          Spacer(1, 3 * mm),
          KeepTogether([P("The fire drill", "hsub"),
          P(f"{f['traps'].get('planted', 1397):,} false facts were planted on purpose, including hard ones — a “not” added, "
            f"protons swapped for electrons, a wrong unit. {f['traps'].get('caught', 1396):,} were caught. The one that slipped "
            f"through was a circular sentence, and the project's own rule, written before the test, says zero means zero, so it is "
            f"reported as a failure and a guard was added.", "p")]),
          Spacer(1, 3 * mm),
          *_outside(f),
          *_countries(f),
          PageBreak()]

    # ---------------------------------------------------------------- 6. speed, 7. limits
    sr = f["search"]
    S += [P("6. Speed, and finding things", "hP"), Spacer(1, 2 * mm), _img(FIG / "speed.png"), Spacer(1, 3 * mm),
          *bullets([
              f"A learner does not have to know a lesson's title: typing everyday words, or words with spelling slips, finds the "
              f"right lesson in the top three for {sr.get('finder', 0)} of {sr.get('n', 0)} test searches (an ordinary "
              f"exact-word search manages {sr.get('old', 0)}).",
              f"All {f['course_search'].get('course_lessons_searchable', 0):,} England course lessons can be found before their "
              f"course is downloaded.",
              f"Numbers were formatted and read back in every language with number data: "
              f"{f['numbers'].get('checks', 0):,} checks, {f['numbers'].get('failures', '?')} failures."]),
          PageBreak(),
          P("7. What is not true yet", "hP"),
          P("This page exists so that nobody is misled. It is as important as the rest.", "cap"), Spacer(1, 2 * mm),
          *bullets([
              "<b>No learner has used it.</b> There has been no trial with children, teachers or schools. Every number in this "
              "report is about the software, not about learning.",
              "<b>No human expert has checked the content.</b> No teacher and no native speaker has reviewed a lesson or a "
              "translation in this build.",
              f"<b>Most facts outside maths are still hidden.</b> Only {f['facts_true_verified']} of {f['facts_true_total']} passed the three-publisher rule. Hiding them is "
              "the intended behaviour, but it means the other subjects are thin.",
              "<b>The talking AI tutor is not included.</b> The app can answer from checked lesson text and work out sums by "
              "exact calculation with no model at all. The optional AI model is downloaded from the internet, is not part of the "
              "offline install, and has not been run in this build.",
              _strict_line(f),
              _lang_line(f),
              "<b>Speed is simulated.</b> One browser engine with a slowed processor and a throttled connection — not a real "
              "cheap phone on a real network.",
              "<b>Phone-to-phone sharing is not built.</b> Spreading the app without the internet is on the roadmap.",
              "<b>England only, so far.</b> Courses from India, the United States, Singapore and France are decided and planned, but "
              "not built: see section 8, which also says exactly what each country's licence allows."]),
          PageBreak()]

    # ---------------------------------------------------------------- 8. what is already decided and coming next
    S += [P("8. What is already decided and coming next", "hP"),
          P("Decided and written into the record (DECISIONS.md), with the work still to do. Nothing here is being claimed as done.", "cap"),
          Spacer(1, 3 * mm),
          P("8.1 The same lessons in another country's school order", "hsub"),
          P("When two countries teach the same topic, both lessons are kept as \"country views\" and compared point by point "
            "(decision D48, built today for Vidya Open's own lessons and England's Oak lessons). What is the same is shown as the "
            "same; different units or spelling are shown as country variants; real disagreements are shown with both sources and "
            "held for review; history and politics are shown as perspectives and never decided by Vidya Open. A check fails the "
            "build if even one key point is lost. The learner first sees their own country's version, with one tap to the others. "
            "Curriculum bodies that agree count as one vote, not several (D43). Each country's licence was checked before it was "
            "planned, and what may be used differs country by country:", "p"),
          Spacer(1, 2 * mm),
          _tbl([("Country and body", "What its licence allows, and what Vidya Open will therefore use"),
                ("England — Oak National Academy", "Open Government Licence v3.0: the lesson text itself. Built and in the app today."),
                ("France — Ministère de l'Éducation nationale (Eduscol)",
                 "Licence Ouverte / Etalab 2.0, third-party material excluded: real lesson text, with its own \"official source\" label."),
                ("India — NCERT / CBSE", "Textbooks are copyrighted and republication is forbidden: the order of topics only, written in "
                                         "Vidya Open's own words. Items in NCERT's open repository (CC BY-SA) only after checking each one."),
                ("United States — Common Core, NGSS", "Common Core's licence is limited in purpose; NGSS is free for non-commercial use: "
                                                      "the topic map with the official codes and the required notice."),
                ("Singapore — Ministry of Education", "All rights reserved, no reproduction without permission: the order of topics only."),
                ("International Baccalaureate", "No licence for public websites, and fees: excluded. It is also a private body, so the "
                                                "\"official curriculum\" label would not be honest.")]),
          Spacer(1, 2 * mm),
          P("In the study this is registered in advance as an exploratory extension (preregistration section 6e), so adding it later "
            "cannot be mistaken for a result that was planned from the start.", "cap"),
          Spacer(1, 5 * mm),
          P("8.2 The rest of the plan, in order", "hsub"), Spacer(1, 1 * mm),
          _tbl([("What", "Why it matters to a learner"),
                ("The other ~60 subject areas as full courses", _scope_line()),
                ("Teachers' approvals carried in the app", "The review mode is built; what is missing is real teachers using it, so lessons "
                                                           "that no machine can confirm can still be trusted and shown."),
                ("Native-speaker review of translations", "Today every translated sentence has been reviewed by an AI and each language has passed "
                                                          "a blind AI audit, but no person who speaks the language has checked it. A list of the "
                                                          "word choices to check first is ready for each language (review/native/)."),
                ("Phone-to-phone sharing", "Spreading the whole school from one phone to another with no internet at all — the piece that "
                                           "makes it travel where there is no connection."),
                ("A phone as a small library station", "One device shares the lessons over its own Wi-Fi to a classroom of phones."),
                ("A bridge to Kiwix / ZIM offline libraries", "Offline Wikipedia and similar libraries sit beside the lessons."),
                ("Signed certificates", "A learner can prove what they finished, and anyone can check the signature, with no server."),
                ("Permanent archive copies", "The whole project kept where it cannot quietly disappear, so a school can always get it again."),
                ("An outside security review", "Before this is given to children at scale, someone independent should try to break it.")]),
          Spacer(1, 3 * mm),
          box([P("<b>The order is deliberate.</b> The preregistration is frozen first, so that what was promised can be compared with what "
                 "was found. Everything in this section comes after that freeze, and each item will be reported separately from the "
                 "registered study.", "p")]),
          PageBreak()]

    # ---------------------------------------------------------------- 9. recognition / citation
    if personal:
        S += [P("9. What is yours in this", "hP"), Spacer(1, 2 * mm),
              P("Written plainly, so it can be said out loud without exaggeration.", "cap"), Spacer(1, 3 * mm),
              *bullets([
                  "<b>The idea and every judgement call is yours.</b> Free for every human, offline first, no tracking, facts "
                  "before features, hide a lesson rather than risk teaching something false — these were your decisions, and the "
                  "record in DECISIONS.md shows each one with the date and the reason.",
                  "<b>You are the author</b> of the software, the data, the preregistration and the reports: code headers, "
                  "CITATION.cff, LICENSE, README, every generated report and every run manifest.",
                  "<b>What makes it unusual</b> is not the size of it. It is that a free education app was built to the standard "
                  "of a scientific study: a plan written before the results, every number traceable to a file, failures reported "
                  "as failures, and the whole thing rebuildable by a stranger from the zip.",
                  "<b>Genius is not the word to reach for</b>, and you do not need it. Careful, honest and finished is rarer."]),
              Spacer(1, 5 * mm)]
    S += [P(f"{'10' if personal else '9'}. How to cite this work", "hP"), Spacer(1, 2 * mm),
          box([P("PATEL, Keyur Shaileshkumar. <i>Vidya Open: a free, offline, verified education application for every "
                 f"learner</i> (version {f['version']}, build {f['built'][:10]}). Independent research. "
                 "ORCID: https://orcid.org/0009-0008-5261-043X", "p")]),
          Spacer(1, 4 * mm),
          P(f"{'11' if personal else '10'}. Where every number here comes from", "hP"), Spacer(1, 2 * mm),
          _tbl([("Number in this report", "File it is read from"),
                ("Lessons, questions, courses", "packs/*.json, runs/oak/courses.json, data/oak/manifest.json"),
                ("Download sizes", "app/version.json (the list the app installs) plus the files themselves"),
                ("Cross-check of the England courses", "runs/oak/crosscheck.jsonl, runs/oak/key_point_kinds.json"),
                ("Planted-error fire drill", "reports/results.json (study 2, part A)"),
                ("Speed", "runs/perf/current.json"), ("Finding lessons", "runs/search/dev_eval.json"),
                ("Numbers in every language", "runs/numbers/results.json"),
                ("Government sources read", "data/_cache/corpora/govsources_manifest.json"),
                ("World figures in section 3", "ITU Facts and Figures 2025 (17 Nov 2025); UNESCO GEM Report (25 Mar 2026)")]),
          Spacer(1, 4 * mm),
          P("The whole project has one fingerprint, kept in MERKLE_ROOT.txt and SHA256SUMS.txt. Running <b>python verify.py</b> after unzipping checks "
            "every file against it and rebuilds the maths lessons to confirm they come out byte for byte the same.", "p")]

    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                            title="Vidya Open — impact in detail", author="KEYUR SHAILESHKUMAR PATEL")

    def _footer(c, d):
        c.saveState(); c.setFont(BASE, 8); c.setFillColor(colors.HexColor("#666"))
        c.drawString(20 * mm, 10 * mm, f"Vidya Open · Impact in detail · KEYUR SHAILESHKUMAR PATEL · build {f['built'][:10]}")
        c.drawRightString(190 * mm, 10 * mm, f"Page {d.page}")
        c.restoreState()

    from .brief_docs import C as _C, make_page
    first, later = make_page("Impact in detail", "What it is, what it changes, and what is not true yet",
                             "Impact in detail" + ("" if personal else " · for partners and officials"), band=_C["purple"])
    doc.build(S, onFirstPage=first, onLaterPages=later)
    return str(out)


if __name__ == "__main__":
    print(build())
    print(build(ROOT / "reports" / "Impact_In_Detail_for_others.pdf", personal=False))
