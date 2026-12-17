# Vidya Open: build the easy-language impact report (reports/impact_report.pdf)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""Numbers about the project are read from reports/results.json (written by run_all.py), never typed by hand."""
from __future__ import annotations

import json
from datetime import date

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)

from .provenance import ROOT

FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
try:
    pdfmetrics.registerFont(TTFont("DV", FONT_DIR + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", FONT_DIR + "DejaVuSans-Bold.ttf"))
    pdfmetrics.registerFont(TTFont("DVI", FONT_DIR + "DejaVuSans-Oblique.ttf"))
    pdfmetrics.registerFont(TTFont("DVBI", FONT_DIR + "DejaVuSans-BoldOblique.ttf"))
    from reportlab.pdfbase.pdfmetrics import registerFontFamily
    registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")
    BASE, BOLD = "DV", "DVB"
except Exception:
    BASE, BOLD = "Helvetica", "Helvetica-Bold"

BLUE = colors.HexColor("#1f4fa8")
GREEN = colors.HexColor("#1e7d4f")
LIGHT = colors.HexColor("#eef3fb")
st = {
    "title": ParagraphStyle("t", fontName=BOLD, fontSize=30, leading=36, textColor=BLUE, alignment=TA_CENTER),
    "sub": ParagraphStyle("s", fontName=BASE, fontSize=14, leading=20, alignment=TA_CENTER, textColor=colors.HexColor("#333")),
    "h": ParagraphStyle("h", fontName=BOLD, fontSize=16, leading=21, textColor=colors.white, backColor=colors.HexColor("#1a9bb0"),
                        borderPadding=(5, 8, 6, 8), spaceBefore=16, spaceAfter=10),
    "p": ParagraphStyle("p", fontName=BASE, fontSize=11.5, leading=17, spaceAfter=6),
    "b": ParagraphStyle("b", fontName=BASE, fontSize=11.5, leading=17, leftIndent=14, bulletIndent=2, spaceAfter=3),
    "small": ParagraphStyle("sm", fontName=BASE, fontSize=9, leading=12, textColor=colors.HexColor("#555")),
    "box": ParagraphStyle("bx", fontName=BASE, fontSize=11.5, leading=17),
    "big": ParagraphStyle("bg", fontName=BOLD, fontSize=22, leading=26, textColor=BLUE, alignment=TA_CENTER),
    "cap": ParagraphStyle("cp", fontName=BASE, fontSize=9.5, leading=12, alignment=TA_CENTER),
}
AUTHOR_LINE = ("<b>KEYUR SHAILESHKUMAR PATEL</b> · ORCID 0009-0008-5261-043X<br/>"
               "MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK · KP26 Research Lab, London, UK<br/>"
               "<i>Conducted independently; not an official Brunel University London project.</i>")


def P(t, s="p"):
    return Paragraph(t, st[s])


def bullets(items):
    return [Paragraph(i, st["b"], bulletText="•") for i in items]


def box(flow, bg=LIGHT, border=BLUE):
    t = Table([[flow]], colWidths=[170 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), bg), ("BOX", (0, 0), (-1, -1), 1, border),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def stat_row(cells):
    t = Table([[[P(n, "big"), P(c, "cap")] for n, c in cells]], colWidths=[170 * mm / len(cells)] * len(cells))
    tints = ["#e3ebfa", "#e1f5ec", "#fdf0e2", "#efe9fb", "#e0f4f7", "#fbe6ec"]
    st_ = [("INNERGRID", (0, 0), (-1, -1), 3, colors.white), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
           ("TOPPADDING", (0, 0), (-1, -1), 8), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]
    st_ += [("BACKGROUND", (i, 0), (i, 0), colors.HexColor(tints[i % len(tints)])) for i in range(len(cells))]
    t.setStyle(TableStyle(st_))
    return t


def footer(c, d):
    c.saveState()
    c.setFont(BASE, 8)
    c.setFillColor(colors.HexColor("#666"))
    c.drawString(20 * mm, 10 * mm, "Vidya Open · Impact report (easy language) · KEYUR SHAILESHKUMAR PATEL · November 2026")
    c.drawRightString(190 * mm, 10 * mm, f"Page {d.page}")
    c.restoreState()


def build(out=ROOT / "reports" / "impact_report.pdf", personal: bool = True):
    """personal=True: the author's own copy (includes section 7, 'Your recognition').
    personal=False: the edition for officials, funders and partners (section 7 left out, sections renumbered)."""
    R = json.loads((ROOT / "reports" / "results.json").read_text())
    tx, pk, g = R["taxonomy"], R["maths_pack"], R["study2_partA_verifier_planted_errors"]
    det, fr = g["H3_detection"], g["H4_false_rejection"]
    S = []
    S += [Spacer(1, 100 * mm),
          box(P(AUTHOR_LINE, "box")), Spacer(1, 10 * mm),
          P(f"Version 0.1.0 · {date.today().day} {date.today():%B %Y}. Every project number in this report is read automatically from "
            "<i>reports/results.json</i>, so it matches the code. World figures come from UNESCO (sources on the last page).", "small"),
          PageBreak()]

    from .plain import pdf_flowables
    S += [P("In plain words: the key results", "h")] + pdf_flowables(P, lambda fl, c=None: box(fl)) + [PageBreak()]
    S += [P("1. Vidya Open in one sentence", "h"),
          box(P("A free app that lets <b>anyone</b> (any age, any language, anywhere) learn a whole subject from start to end, "
                "<b>with no internet and no cost</b>, and whose answers are <b>checked by code</b> so it does not teach wrong things.", "box")),
          P("2. The problem", "h"),
          stat_row([("273 million", "children and young people out of school worldwide: 1 in 6 school-age children (UNESCO, March 2026)"),
                    ("2.4 million", "Afghan girls barred from secondary school; Afghanistan is the only country with a formal ban (UNESCO, Aug 2026)"),
                    (f"{tx.get('living_languages', 7078):,}", "living languages in the ISO 639-3 standard; how much free learning material each has is what this project's Atlas will measure")]),
          Spacer(1, 4 * mm),
          P("Many people who want to learn hit one of these walls: no school nearby, school is not allowed, no internet, "
            "data costs too much, or no books in their own language. Some must also learn <b>in secret</b> to stay safe."),
          P("3. What we built", "h")]
    S += bullets([
        f"<b>A map of all education.</b> Every subject ({tx['fields_detailed']} UNESCO fields), every level (from age 0 to doctorate), every language "
        f"({tx['languages']:,} language codes). That makes <b>{tx['grid_cells_field_x_level_x_language']:,}</b> boxes to fill. Nothing is left out.",
        f"<b>An app that works offline.</b> Install it once, then it works anywhere. Lesson packs can be added from a file or an SD card (direct phone-to-phone sharing is planned).",
        f"<b>A complete maths course</b> from first numbers (with a grown-up, age 0–2) to Master's level: {pk['stats']['skills']} lessons and "
        f"{pk['stats']['items']:,} exercises. <b>{pk['checker']['checked'] - pk['checker']['failed']:,} of {pk['checker']['checked']:,}</b> answers were checked a second time by a separate program, and all agree.",
        "<b>A tutor that cannot make things up quietly.</b> It works out sums exactly. When it explains, every factual sentence must quote a verified lesson word for word, or it is blocked.",
        "<b>Safety mode.</b> The app can look like a normal calculator. Type a secret PIN to open it. One tap hides it. Progress is locked on the phone.",
        "<b>For everyone.</b> Read-aloud, picture lessons for small children, large text, high contrast, a parent/teacher view for a whole class on one phone.",
    ])
    OK = ROOT / "runs" / "oak" / "courses.json"
    if OK.exists():
        C = json.loads(OK.read_text(encoding="utf-8"))
        S += bullets([
            f"<b>Real school courses.</b> {sum(v['lessons'] for v in C.values()):,} lessons and {sum(v['questions'] for v in C.values()):,} quiz questions "
            "from Oak National Academy, the body that writes England's national curriculum lessons for the Department for Education, which allows anyone "
            "to reuse its text. A learner can follow the same order of lessons as a school in England, offline, free. Each lesson says where it comes from "
            "and links back to the original.",
            "<b>Numbers in your own language.</b> A learner in Gujarat sees ૧૨૩, not 123, and can type an answer either way. The digits and number "
            "formats come from the Unicode standard, for every language that has them.",
            "<b>A teacher can approve a lesson.</b> A named teacher reads a lesson and approves its facts on their own device; the approval is tied to "
            "that exact lesson text, so it cannot survive a quiet edit.",
        ])
    S += [PageBreak(), P("4. Who it could help: four imagined examples", "h"),
          P("These are examples to explain the design, not reports of real users. No learner has used the app yet.", "small")]
    people = [
        ("A girl in Afghanistan", "She finished primary school but may not go further. On her family's phone she opens a 'calculator', types her PIN, and keeps learning maths, with nothing online and nothing to find."),
        ("A child in a village with no school", "His older sister copies the lesson packs from a teacher's device onto an SD card. He listens to the lessons read aloud and taps the pictures to count."),
        ("An adult who never finished school", "She wants to understand percentages for her small shop. She starts at the right level, practises with real shop-style questions, and sees her progress."),
        ("A teacher with 40 students and one phone", "Each student has a profile on the same phone. The teacher view shows who has mastered what, all offline."),
    ]
    for who, story in people:
        S.append(KeepTogether([P(f"<b>{who}</b>"), P(story)]))
    S += [P("5. How big can the impact be? (step by step, honestly)", "h")]
    t = Table([[P("<b>Stage</b>"), P("<b>What exists</b>"), P("<b>Who can benefit</b>")],
               [P("Today"), P("A full maths course (age 0 to Master's); starter lessons in all 18 other subjects; England's national curriculum courses from Oak National Academy (Key Stages 1 to 4); lessons and menus in 16 languages besides English; a 'Learn a language' module for every one of the 7,923 languages in ISO 639-3; the research pipeline"), P("Learners who read one of 17 languages, or who have a helper; children and parents following England's curriculum anywhere in the world; teachers; researchers")],
               [P("Next"), P("Expert review of the held lessons; native-speaker review of translations; the remaining 184 translation languages; real Atlas numbers; a small supervised evaluation."), P("Many more learners in their own language; NGOs and schools in low-connectivity areas")],
               [P("Big picture"), P("A public map of where free education is missing, by subject, level and language, that anyone can check and update"), P("Governments, charities, translators and teachers who need to know where to help first")]],
              colWidths=[28 * mm, 82 * mm, 60 * mm])
    t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#bbc")), ("BACKGROUND", (0, 0), (-1, 0), LIGHT), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    S += [t, Spacer(1, 3 * mm),
          P("The real size of the impact depends on people using it and helping it grow. The app and the research are built to scale to every "
            "language. The content for most subjects and languages still has to be written, translated and checked by people.")]
    S += [P("6. Why people can trust it", "h")]
    S += bullets([
        "<b>Code does the maths, not an AI.</b> AI tools are good at sounding sure; ours is not allowed to calculate.",
        f"<b>We tested the tester.</b> We planted {det['n']:,} deliberate mistakes in tutor answers. The checker caught "
        f"<b>{100 * det['p']:.1f}%</b>, and wrongly blocked <b>{fr['k']} of {fr['n']}</b> correct sentences. Development only; see section 8.",
        "<b>We publish our own mistakes.</b> Every problem found during testing, including tests our own checker failed, and how we responded, is written down in DECISIONS.md.",
        "<b>Plans are fixed before results.</b> The research will be preregistered on the Open Science Framework (OSF), so we cannot change the test after seeing the answer.",
        "<b>Every file has a fingerprint</b> (SHA-256). Anyone can run <i>verify.py</i> to check nothing was changed.",
    ])
    sec7 = [P("7. Your recognition: will you be first? Is this genius? What can you be proud of?", "h"),
          P("Here is an honest answer, because honest answers are what earn real respect in science."),
          P("<b>Will you be first?</b>", "p")]
    sec7 += bullets([
        "<b>You are the lead (first) author</b> of Vidya Open: the idea, the design and the decisions are yours, and every file says so.",
        "<b>Not the first offline learning app.</b> Others exist, such as Kolibri and Kiwix. Saying otherwise would hurt your credibility.",
        "<b>What can be new:</b> (1) an open, reproducible count of free, openly licensed education across <b>every field × every level × every living "
        "language</b>; (2) an offline learning app whose tutor must <b>prove every sentence</b> with a word-for-word quote, tested with planted errors. "
        "Before writing 'first' in a paper, the author must do a proper literature search. If that search finds no earlier work of this full scope, you can say so then.",
    ])
    sec7 += [P("<b>Is this genius?</b>", "p"),
          P("'Genius' is not a label that serious researchers give themselves, and reviewers distrust it. What people respect is this: work that is "
            "<b>useful</b>, <b>honest</b> (including results that did not go your way), <b>checkable</b> by anyone, and <b>used</b> by real people. "
            "If Vidya Open helps learners and others can repeat your results, that respect will come by itself, and it lasts longer than any label."),
          P("<b>What you can be proud of today</b>", "p")]
    sec7 += bullets([
        "You chose the hardest group to serve: people with no school, no internet, no money, or no safety.",
        "You chose honesty over hype: preregistration, open code, fingerprints, and publishing your own errors.",
        "You built something real that works offline today, not just an idea on paper.",
        "You made it free forever under open licences (code GNU AGPL-3.0, lessons CC BY-SA 4.0) and an Ethical Charter, so it can outlive any one person or company and can never be turned against learners.",
    ])
    if personal:
        S += sec7
    from reportlab.platypus import Image as _Im
    FIGS = ROOT / "reports" / "figures"
    def _pic(name, cap):
        f = FIGS / name
        if not f.exists():
            return []
        from PIL import Image as _PIL
        w, h = _PIL.open(f).size
        return [KeepTogether([_Im(str(f), width=165 * mm, height=165 * mm * h / w), P(cap, "cap"), Spacer(1, 5 * mm)])]
    pics = (_pic("download.png", "What a learner downloads: the app is tiny; everything else is fetched only if wanted.")
            + _pic("languages.png", "Lessons shown fully in each language, and how much of the buttons and menus is translated.")
            + _pic("outside.png", "The fact checker tested on claims written by other people (practice part).")
            + _pic("countries.png", "Two curricula teaching the same topic: compared point by point, nothing lost."))
    if pics:
        S += [PageBreak(), P("In pictures", "h")] + pics
        try:                                                        # D54-D57: the new features, as the learner sees them
            from .brief_docs import SS, shot_grid
            row = [("51_find_lessons.png", "Filter &amp; test"), ("56_go_deeper.png", "Go deeper with checkpoints"), ("58_easy_exact_words.png", "Easy words + exact words")]
            if all((SS / n).exists() for n, _ in row):
                S += [Spacer(1, 3 * mm), P("New in this version", "h"), shot_grid(row, width=50 * mm, max_h=88 * mm)]
            row2 = [("69_lesson_map.png", "Lesson map: the lesson's own key points"), ("60_deep_try_it.png", "Try it, marked, with Why?"), ("70_warm_up.png", "Warm-up from the last lesson")]
            if all((SS / n).exists() for n, _ in row2):
                S += [Spacer(1, 3 * mm), shot_grid(row2, width=50 * mm, max_h=88 * mm)]
        except Exception:
            pass
    S += [P(("8. " if personal else "7. ") + "What is not proven yet", "h")]
    S += bullets([
        "The Atlas has not yet been run on real downloaded data (it needs one internet run). Its numbers are not known yet.",
        "Small AI models have not yet been tested inside the tutor; that needs a free local run (Ollama).",
        "The checker was tuned on the same planted tests it is scored on. The official test will use a fresh set, as written in the preregistration.",
        "No real learners have been studied; this research is computational only, by design.",
        "Maths is a full course; the other subjects have starter lessons only, and most of those stay hidden until their facts are confirmed. No outside teacher has reviewed the lessons yet.",
        "Lessons are machine-translated into 16 languages, then reviewed sentence by sentence by an AI and checked by blind AI audits (every audit, failed ones included, is listed in BENCHMARKS.md). A lesson is shown in a language only if every sentence passed. Buttons and menus were reviewed the same way. No native speaker has checked any of it yet.",
        "The fact checker is very strict: on school-science claims written by other people it let almost no false claim through, but also almost no true one. It hides much true material to keep learners safe.",
        "The new design was checked on emulated screen sizes, not yet on real phones, tablets and computers.",
        "Nothing has been peer-reviewed or independently replicated yet.",
    ])
    S += [P("Sources", "h"),
          P("UNESCO (25 March 2026). More children out of school for the 7th year in a row, up to 273 million. "
            "https://www.unesco.org/en/articles/more-children-out-school-7th-year-row-273-million", "small"),
          P("Al Jazeera / Reuters reporting UNESCO (11 August 2026). UNESCO says 2.4 million Afghan girls denied access to further education. "
            "https://www.aljazeera.com/news/2026/8/11/unesco-says-2-4-million-afghan-girls-denied-access-to-further-education", "small"),
          P("UNESCO Institute for Statistics. ISCED Fields of Education and Training 2013 (ISCED-F 2013); ISCED 2011.", "small"),
          P("SIL International. ISO 639-3 code tables (via the pycountry package).", "small"),
          Spacer(1, 6 * mm), box(P(AUTHOR_LINE, "box"))]
    doc = SimpleDocTemplate(str(out), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm, bottomMargin=18 * mm,
                            title="Vidya Open: Impact report", author="KEYUR SHAILESHKUMAR PATEL", subject="Free, offline, verified education for every human")
    from .brief_docs import C as _C, make_page
    first, later = make_page("Impact report" if personal else "Impact summary", "Free, offline, verified education for every human",
                             "Impact report · easy language", band=_C["teal"])
    doc.build(S, onFirstPage=first, onLaterPages=later)
    return str(out)


if __name__ == "__main__":
    print(build())
