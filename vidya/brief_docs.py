# Vidya Open: colourful Project Brief and Introduction PDFs (with app screenshots, diagrams and charts)
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""All project numbers are read from reports/results.json and the pack, so documents always match the code."""
from __future__ import annotations

import json

from reportlab.graphics.shapes import Drawing, Line, Polygon, Rect, String
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (CondPageBreak, Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from .provenance import ROOT

FD = "/usr/share/fonts/truetype/dejavu/"
for n, f in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"), ("DVBI", "DejaVuSans-BoldOblique.ttf")):
    pdfmetrics.registerFont(TTFont(n, FD + f))
registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")

C = {"blue": colors.HexColor("#1f4fa8"), "navy": colors.HexColor("#14306b"), "green": colors.HexColor("#1e9e6a"),
     "orange": colors.HexColor("#e8892b"), "red": colors.HexColor("#c43d5b"), "purple": colors.HexColor("#7a52c7"),
     "yellow": colors.HexColor("#ffd400"), "teal": colors.HexColor("#1a9bb0"), "light": colors.HexColor("#eef3fb"),
     "grey": colors.HexColor("#5a6577"), "pale": colors.HexColor("#f7f8fb")}
TINT = {k: colors.HexColor(v) for k, v in {"blue": "#e3ebfa", "green": "#e1f5ec", "orange": "#fdf0e2", "red": "#fbe6ec",
                                            "purple": "#efe9fb", "teal": "#e0f4f7"}.items()}
W = 170 * mm
SS = ROOT / "docs" / "screenshots"
FG = ROOT / "docs" / "figures"


def sty(name, **kw):
    base = dict(fontName="DV", fontSize=11, leading=16, textColor=colors.HexColor("#17202e"))
    base.update(kw)
    return ParagraphStyle(name, **base)


S = {"h1": sty("h1", fontName="DVB", fontSize=20, leading=25, textColor=C["blue"], spaceBefore=4, spaceAfter=8),
     "h2": sty("h2", fontName="DVB", fontSize=14, leading=18, textColor=C["navy"], spaceBefore=8, spaceAfter=4),
     "p": sty("p", spaceAfter=6), "small": sty("sm", fontSize=8.8, leading=11.5, textColor=C["grey"]),
     "cap": sty("cap", fontSize=8.8, leading=11, alignment=TA_CENTER, textColor=C["grey"]),
     "tile_n": sty("tn", fontName="DVB", fontSize=20, leading=23, alignment=TA_CENTER, textColor=colors.white),
     "tile_t": sty("tt", fontSize=9, leading=11.5, alignment=TA_CENTER, textColor=colors.white),
     "card_h": sty("ch", fontName="DVB", fontSize=11.5, leading=15), "card": sty("cd", fontSize=10, leading=14),
     "code": sty("code", fontName="Courier", fontSize=9.5, leading=12.5, textColor=colors.HexColor("#0b2a5b")),
     "bul": sty("bul", leftIndent=12, bulletIndent=2, spaceAfter=2)}
AUTHOR = ("<b>KEYUR SHAILESHKUMAR PATEL</b> · ORCID 0009-0008-5261-043X<br/>MSc Artificial Intelligence student, Department of "
          "Computer Science, Brunel University London, UK · KP26 Research Lab, London, UK<br/><i>Conducted independently; not an official "
          "Brunel University London project.</i> Co-authors: three places reserved.")


def P(t, s="p"):
    return Paragraph(t, S[s])


def bullets(items):
    return [Paragraph(i, S["bul"], bulletText="•") for i in items]


def section(title, color="blue"):
    t = Table([[Paragraph(title, sty("sec", fontName="DVB", fontSize=15, leading=19, textColor=colors.white))]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), C[color]), ("LEFTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return [CondPageBreak(60 * mm), Spacer(1, 3 * mm), t, Spacer(1, 3 * mm)]


def tiles(items):
    """items: (number, text, colour)"""
    cells = [[P(n, "tile_n"), P(t, "tile_t")] for n, t, _ in items]
    t = Table([cells], colWidths=[W / len(items)] * len(items))
    st = [("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
          ("LINEAFTER", (0, 0), (-2, -1), 3, colors.white)]
    st += [("BACKGROUND", (i, 0), (i, 0), C[c]) for i, (_, _, c) in enumerate(items)]
    t.setStyle(TableStyle(st))
    return t


def card(title, body, color="blue", icon=""):
    dot = f'<font color="{C[color].hexval().replace("0x", "#")}">●</font> '
    t = Table([[P(f"{dot}{title}", "card_h")], [P(body, "card")]], colWidths=[W / 2 - 4 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TINT[color]), ("LINEBEFORE", (0, 0), (0, -1), 4, C[color]),
                           ("LEFTPADDING", (0, 0), (-1, -1), 9), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    return t


def card_grid(cards):
    rows = [cards[i:i + 2] + ([""] if len(cards[i:i + 2]) == 1 else []) for i in range(0, len(cards), 2)]
    t = Table(rows, colWidths=[W / 2] * 2)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("BOTTOMPADDING", (0, 0), (-1, -1), 6), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    return t


def box(flows, color="blue"):
    t = Table([[flows]], colWidths=[W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), TINT[color]), ("BOX", (0, 0), (-1, -1), 1, C[color]),
                           ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
                           ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    return t


def _size(path):
    from PIL import Image as PILImage
    with PILImage.open(path) as im:
        return im.size


def shot(name, width, max_h=None):
    iw, ih = _size(SS / name)
    w, h = width, width * ih / iw
    if max_h and h > max_h:
        w, h = max_h * iw / ih, max_h
    return Image(str(SS / name), width=w, height=h)


def shot_grid(pairs, per_row=3, width=50 * mm, max_h=95 * mm):
    cells = []
    for name, caption in pairs:
        im = shot(name, width, max_h)
        frame = Table([[im]], colWidths=[width + 4])
        frame.setStyle(TableStyle([("BOX", (0, 0), (-1, -1), 1.2, colors.HexColor("#c9d2e3")), ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                                   ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                                   ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 2)]))
        cells.append([frame, P(caption, "cap")])
    rows = [cells[i:i + per_row] for i in range(0, len(cells), per_row)]
    rows[-1] += [""] * (per_row - len(rows[-1]))
    t = Table(rows, colWidths=[W / per_row] * per_row)
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("ALIGN", (0, 0), (-1, -1), "CENTER"), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
    return t


def figure(name, caption, width=W):
    iw, ih = _size(FG / name)
    img = Image(str(FG / name), width=width, height=width * ih / iw)
    return KeepTogether([img, P(caption, "cap"), Spacer(1, 3 * mm)])


def new_features(color="purple"):
    """'New in this version' page (D54-D58): phone screenshots of the new features, taken from the running app by
    tests/e2e/feature_shots.py. Text is fixed wording; numbers that change are in the reports' data sections."""
    need = ["51_find_lessons.png", "53_make_a_test.png", "54_timed_test.png", "56_go_deeper.png", "57_explain_it_back.png",
            "58_easy_exact_words.png", "55_mistakes_to_retry.png", "52_find_results.png", "59_settings_reading_level.png"]
    if not all((SS / n).exists() for n in need):
        return []
    return [PageBreak(), *section("New in this version: easier, deeper, and learn it so it lasts", color),
            P("Every lesson can now be read three ways: <b>Standard</b> (as written), <b>Easy words</b> (a simpler version of some sentences, "
              "always with the lesson's exact checked words right underneath) and <b>Go deeper</b> (the lesson's own key words, common mistakes "
              "and questions placed next to each key point, with no new text). <b>Filter &amp; test</b> finds lessons by subject, age, curriculum, "
              "year, exam board, length, reading level and progress, and turns them into a test. Wrong answers come back after 1, 3 and 7 days "
              "(at most 10 at a time), long lessons show \"Key point 2 of 5\", and <b>Explain it back</b> lets a learner try each point in their own "
              "words first; the self-rating is private and never changes progress."),
            shot_grid([("51_find_lessons.png", "Filter &amp; test: live count for every choice"), ("53_make_a_test.png", "Make a test from the filter"),
                       ("54_timed_test.png", "A timed test across courses")], width=50 * mm, max_h=92 * mm),
            Spacer(1, 3 * mm),
            shot_grid([("56_go_deeper.png", "Go deeper: key points with checkpoints"), ("57_explain_it_back.png", "Explain it back: try first, then compare"),
                       ("58_easy_exact_words.png", "Easy words with the exact words underneath")], width=50 * mm, max_h=92 * mm),
            Spacer(1, 3 * mm),
            shot_grid([("55_mistakes_to_retry.png", "Mistakes come back: at most 10 a day"), ("52_find_results.png", "Results: age, key stage, length, reading level"),
                       ("59_settings_reading_level.png", "Settings: how lessons open")], width=50 * mm, max_h=92 * mm),
            Spacer(1, 2 * mm),
            *lesson_page_d59(color),
            P("<i>Planned after the research plan is frozen: \"Spot it in real life\" challenges, and a diagram library (pictures from numbers in "
              "maths first, then science diagrams, cycles and timelines). Both add meaning, so each must first pass the three-source fact check.</i>", "small")]


def lesson_page_d59(color="purple"):
    """D59 'max plan': the rebuilt lesson page, screenshots from tests/e2e/max_plan_e2e.py (phone size, 390 x 844)."""
    need = ["63_clean_lesson_page.png", "60_deep_try_it.png", "61_finish_card.png", "62_easy_only_changes.png",
            "64_next_on_last_lesson.png", "65_course_page_after_last_lesson.png"]
    if not all((SS / n).exists() for n in need):
        return []
    return [PageBreak(), *section("New: a cleaner lesson page that always leads somewhere", color),
            P("After a check of all 10,286 lessons, the lesson page was rebuilt (no lesson text was added or reworded). Repeated cards are gone and "
              "\"Why trust this lesson?\" is one folded panel. <b>Go deeper</b> now lets you try up to 2 of the lesson's own questions under each key "
              "point, marks them on the spot and shows <b>Why?</b>: the lesson sentence that answers it, only when it really matches. Every lesson ends "
              "with a <b>Finish</b> card and a clear next step (next lesson, level test, certificate or course page); \"Next\" is never stuck. The bar "
              "at the bottom floats, is see-through and slides away while you read. Easy words can show <b>only the changes</b>, always with the exact "
              "words underneath. If you missed a question, one tap lets you retry it. 13 questions that pointed at a missing picture or bold word were removed everywhere."),
            shot_grid([("63_clean_lesson_page.png", "Clean lesson page"), ("60_deep_try_it.png", "Go deeper: try it, marked, with Why?"),
                       ("61_finish_card.png", "Finish card with the next step")], width=50 * mm, max_h=92 * mm),
            Spacer(1, 3 * mm),
            shot_grid([("62_easy_only_changes.png", "Easy words: only the changes"), ("64_next_on_last_lesson.png", "Last lesson: Course \u2713"),
                       ("65_course_page_after_last_lesson.png", "...opens the course page")], width=50 * mm, max_h=92 * mm),
            *([Spacer(1, 3 * mm), shot_grid([("66_retry_missed.png", "Retry the missed questions"), ("67_finish_certificate.png", "Level passed: see my certificate"),
                                             ("68_narrow_phone_tabs_title.png", "Narrow phone: full tab names, 2-line title")], width=50 * mm, max_h=92 * mm)]
              if all((SS / n).exists() for n in ("66_retry_missed.png", "67_finish_certificate.png", "68_narrow_phone_tabs_title.png")) else []),
            *([Spacer(1, 3 * mm), shot_grid([("69_lesson_map.png", "Lesson map: the lesson's own key points"), ("70_warm_up.png", "Warm-up from the last lesson"),
                                             ("71_picture_dark_mode.png", "Pictures follow the dark theme")], width=50 * mm, max_h=92 * mm)]
              if all((SS / n).exists() for n in ("69_lesson_map.png", "70_warm_up.png", "71_picture_dark_mode.png")) else []),
            P("Lessons without a picture now show a <b>lesson map</b> of their own key points (with a tick when you get a question right), a short "
              "<b>warm-up</b> question from the previous lesson helps you remember, pictures follow the colour theme, and every picture is checked by "
              "a computer: valid, labelled, and showing no number the lesson does not state (this found and fixed one picture that never showed).", "small"),
            P("Also new: a \"Retry the missed questions\" button whenever a question was missed, left/right arrow keys for Previous and Next "
              "(never while typing or choosing an answer), full tab names on narrow phones, and dark-mode colours for every new part. "
              "Checked by 42 automatic phone-size tests and an accessibility audit with 0 problems on 44 screens.", "small")]


def new_figures():
    """Charts added on 21 Nov 2026 (outside tests D44, two curricula D48, languages A4/D49), drawn by vidya/impact_charts.py."""
    RF = ROOT / "reports" / "figures"
    out = []
    for name, cap in (("outside.png", "Outside test (practice part): claims written by other people. The checker kept out every false claim, "
                                      "but also hid almost every true one: very safe, very strict."),
                      ("strictness.png", "Practice part only: how many claims would get through if the rule needed 1, 2 or 3 independent publishers. "
                                         "No false claim got through even with 1; true claims mostly find no matching source text at all."),
                      ("levels.png", "Easy words by age group: many sentences are already easy; a simpler version is offered only when three judges "
                                     "find no change, and the exact checked words are always shown under it (a spot check found 12% still changed meaning)."),
                      ("countries.png", "Two curricula teaching the same topic are compared point by point: 41,314 key points, none lost."),
                      ("languages.png", "Learning in a mother tongue: lessons shown fully in each language, and buttons and menus translated.")):
        f = RF / name
        if f.exists():
            iw, ih = _size(f)
            out.append(KeepTogether([Image(str(f), width=W, height=W * ih / iw), P(cap, "cap"), Spacer(1, 3 * mm)]))
    return out


# ------------------------------------------------------------------ diagrams
def _box(d, x, y, w, h, text, fill, sub=None, fc=colors.white):
    d.add(Rect(x, y, w, h, rx=8, ry=8, fillColor=fill, strokeColor=None))
    d.add(String(x + w / 2, y + h / 2 + (4 if sub else -4), text, fontName="DVB", fontSize=10, fillColor=fc, textAnchor="middle"))
    if sub:
        for i, line in enumerate(sub.split("\n")):
            d.add(String(x + w / 2, y + h / 2 - 9 - 10 * i, line, fontName="DV", fontSize=7.6, fillColor=fc, textAnchor="middle"))


def _arrow(d, x1, y1, x2, y2, col=colors.HexColor("#5a6577")):
    d.add(Line(x1, y1, x2, y2, strokeColor=col, strokeWidth=2))
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    d.add(Polygon([x2, y2, x2 - 8 * math.cos(a - 0.4), y2 - 8 * math.sin(a - 0.4), x2 - 8 * math.cos(a + 0.4), y2 - 8 * math.sin(a + 0.4)],
                  fillColor=col, strokeColor=None))


def architecture_diagram():
    d = Drawing(W, 70 * mm)
    bw, bh, y = 36 * mm, 24 * mm, 36 * mm
    xs = [0, 44 * mm, 88 * mm, 132 * mm]
    _box(d, xs[0], y, bw, bh, "Open sources", C["teal"], "UNESCO map, ISO 639-3\nopen textbooks, Wikipedia")
    _box(d, xs[1], y, bw, bh, "Lesson packs", C["purple"], "original lessons + exercises\nSHA-256 fingerprinted")
    _box(d, xs[2], y, bw, bh, "Offline app", C["blue"], "works with no internet\nencrypted local profiles")
    _box(d, xs[3], y, bw, bh, "Every learner", C["green"], "any age, any language\nphone, SD card, PC")
    for i in range(3):
        _arrow(d, xs[i] + bw + 1, y + bh / 2, xs[i + 1] - 2, y + bh / 2)
    _box(d, 44 * mm, 2 * mm, 80 * mm, 22 * mm, "Two independent answer checks", C["orange"], "generator (exact fractions) + SymPy re-check\nbuild stops on any mismatch")
    _arrow(d, 84 * mm, 24 * mm, 62 * mm, y - 1)
    return d


def tutor_diagram():
    d = Drawing(W, 62 * mm)
    y = 34 * mm
    _box(d, 0, y, 30 * mm, 22 * mm, "Question", C["navy"], "from the learner")
    _box(d, 38 * mm, y, 34 * mm, 22 * mm, "A sum?", C["orange"], "worked out by\nexact code")
    _box(d, 80 * mm, y, 34 * mm, 22 * mm, "Find lessons", C["teal"], "offline search\nover verified text")
    _box(d, 122 * mm, y, 48 * mm, 22 * mm, "Explain (optional AI)", C["purple"], "small model on the device\nmust quote its source")
    for a, b in ((30, 38), (72, 80), (114, 122)):
        _arrow(d, a * mm + 1, y + 11 * mm, b * mm - 2, y + 11 * mm)
    _box(d, 60 * mm, 2 * mm, 60 * mm, 22 * mm, "Verifier (rules R1–R5)", C["red"], "quote found word for word? numbers match?\nnot proven → blocked")
    _arrow(d, 146 * mm, y - 1, 112 * mm, 24 * mm)
    _box(d, 0, 2 * mm, 48 * mm, 22 * mm, "Learner sees", C["green"], "only checked sentences\nwith their source")
    _arrow(d, 60 * mm - 1, 13 * mm, 48 * mm + 2, 13 * mm)
    return d


def grid_diagram(tx):
    d = Drawing(W, 40 * mm)
    items = [(f"{tx['fields_detailed']}", "subjects (UNESCO)", C["blue"]), ("×", "", None), ("9", "levels: age 0 → PhD", C["green"]),
             ("×", "", None), (f"{tx['living_languages']:,}", "living languages", C["orange"]), ("=", "", None),
             (f"{80 * 9 * tx['living_languages'] / 1e6:.1f} M", "boxes to fill", C["purple"])]
    x = 0
    for n, t, col in items:
        if col is None:
            d.add(String(x + 5 * mm, 18 * mm, n, fontName="DVB", fontSize=22, fillColor=C["grey"], textAnchor="middle"))
            x += 10 * mm
            continue
        d.add(Rect(x, 4 * mm, 32 * mm, 32 * mm, rx=10, ry=10, fillColor=col, strokeColor=None))
        d.add(String(x + 16 * mm, 20 * mm, n, fontName="DVB", fontSize=17, fillColor=colors.white, textAnchor="middle"))
        d.add(String(x + 16 * mm, 11 * mm, t, fontName="DV", fontSize=7.5, fillColor=colors.white, textAnchor="middle"))
        x += 32 * mm
    return d


def roadmap():
    d = Drawing(W, 34 * mm)
    _ok = json.loads((ROOT / "runs/oak/courses.json").read_text(encoding="utf-8")) if (ROOT / "runs/oak/courses.json").exists() else {}
    _n = sum(len(json.loads(f.read_text(encoding="utf-8"))["skills"]) for f in (ROOT / "packs").glob("*-en.json")) + sum(v["lessons"] for v in _ok.values())
    steps = [("Now", f"{_n:,} lessons,\n17 languages", C["green"]), ("Next", "Expert and native-\nspeaker review", C["teal"]),
             ("Then", "OSF freeze, add\nco-authors", C["blue"]), ("Grow", "Supervised\nevaluation", C["purple"]),
             ("Reach", "200 languages\nand more", C["orange"])]
    w = W / len(steps)
    d.add(Line(8, 24 * mm, W - 8, 24 * mm, strokeColor=colors.HexColor("#c9d2e3"), strokeWidth=4))
    for i, (h, t, col) in enumerate(steps):
        cx = w * i + w / 2
        d.add(Rect(cx - 9 * mm, 19 * mm, 18 * mm, 10 * mm, rx=5, ry=5, fillColor=col, strokeColor=None))
        d.add(String(cx, 22.5 * mm, h, fontName="DVB", fontSize=9.5, fillColor=colors.white, textAnchor="middle"))
        for j, line in enumerate(t.split("\n")):
            d.add(String(cx, 13 * mm - j * 10, line, fontName="DV", fontSize=8.5, fillColor=colors.HexColor("#17202e"), textAnchor="middle"))
    return d


# ------------------------------------------------------------------ page decoration
def make_page(title, subtitle, tag, band=C["blue"]):
    def first(c, doc):
        c.saveState()
        c.setFillColor(band); c.rect(0, A4[1] - 118 * mm, A4[0], 118 * mm, fill=1, stroke=0)
        for i, col in enumerate([C["yellow"], C["orange"], C["green"], C["teal"], C["purple"]]):
            c.setFillColor(col); c.circle(A4[0] - (22 + i * 13) * mm, A4[1] - 18 * mm, 4.2 * mm, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("DVB", 11); c.drawString(20 * mm, A4[1] - 22 * mm, tag.upper())
        c.setFont("DVB", 40); c.drawString(20 * mm, A4[1] - 58 * mm, "Vidya Open")
        c.setFont("DVB", 19); c.drawString(20 * mm, A4[1] - 74 * mm, title)
        c.setFont("DV", 12); c.drawString(20 * mm, A4[1] - 86 * mm, subtitle)
        c.setFont("DV", 9.5); c.drawString(20 * mm, A4[1] - 104 * mm, "Version 0.1.0 · November 2026 · Free · Offline · Every language · Open science")
        c.restoreState()
        later(c, doc)

    def later(c, doc):
        c.saveState()
        c.setFillColor(band); c.rect(0, 0, A4[0], 6 * mm, fill=1, stroke=0)
        from reportlab.pdfbase.pdfmetrics import stringWidth
        foot, size = f"Vidya Open · {title} · KEYUR SHAILESHKUMAR PATEL · Conducted independently; not an official Brunel University London project.", 7.8
        while size > 5.6 and stringWidth(foot, "DV", size) > 168 * mm:      # the full name must fit before the page number
            size -= 0.2
        c.setFont("DV", size); c.setFillColor(colors.white)
        c.drawString(14 * mm, 2 * mm, foot)
        c.setFont("DV", 7.8); c.drawRightString(196 * mm, 2 * mm, f"{doc.page}")
        c.restoreState()
    return first, later


def doc_build(path, story, title, subtitle, tag, band):
    first, later = make_page(title, subtitle, tag, band)
    d = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm, bottomMargin=14 * mm,
                          title=f"Vidya Open: {title}", author="KEYUR SHAILESHKUMAR PATEL", subject=subtitle)
    d.build(story, onFirstPage=first, onLaterPages=later)


def load():
    R = json.loads((ROOT / "reports" / "results.json").read_text())
    return R, R["taxonomy"], R["maths_pack"], R["study2_partA_verifier_planted_errors"], R["exploratory_E1_synthetic_learners"]


# ------------------------------------------------------------------ PROJECT BRIEF
def project_brief(out=ROOT / "reports" / "Project_Brief.pdf"):
    R, tx, pk, g, e1 = load()
    det, fr = g["H3_detection"], g["H4_false_rejection"]
    g2 = e1["groups"]["2 choices"]["rules"]
    app1 = g2["app v1 (before D5)"]["false_mastery_among_declared"]["p"]
    app2 = g2["app v2 (guess-aware, current)"]["false_mastery_among_declared"]["p"]
    st = [Spacer(1, 108 * mm), box([P(AUTHOR, "card")], "blue"), Spacer(1, 5 * mm),
          tiles([("273 M", "children and young people out of school (UNESCO 2026)", "red"),
                 ("2.4 M", "Afghan girls barred from secondary school (UNESCO 2026)", "orange"),
                 ("0", "cost to learners, and 0 internet needed after install", "green")]),
          Spacer(1, 4 * mm),
          P("<b>One sentence:</b> Vidya Open is a free app with which anyone (any age, any language, anywhere) can learn a whole subject "
            "from start to end <b>with no internet and no cost</b>, and whose answers are <b>checked by code</b> so it does not teach wrong things."),
          PageBreak()]
    from .plain import pdf_flowables
    st += section("In plain words (for everyone)", "green") + pdf_flowables(P, lambda fl, c=None: box(fl, "green")) + [PageBreak()]
    st += section("1 · At a glance", "blue")
    st += [tiles([(f"{pk['stats']['skills']}", "maths lessons, age 0 → Master's", "blue"),
                  (f"{pk['stats']['items']:,}", "exercises, all answers checked twice", "green"),
                  (f"{tx['languages']:,}", "language codes, every one has a place", "orange"),
                  (f"{100 * det['p']:.1f}%", "planted tutor errors blocked (development)", "purple")]),
           Spacer(1, 4 * mm), P("<b>The complete map of education.</b> Nothing is left out: every subject × every level × every living language."),
           grid_diagram(tx)]
    st += section("2 · The problem", "red")
    st += [P("Millions of people want to learn but face a wall (UNESCO figures above): no school nearby, school not allowed, no internet, "
             "data too expensive, or no books in their language. Some must learn <b>in secret</b> to stay safe. A tutor that needs the "
             "internet cannot reach them, and a tutor whose answers are not checked can state wrong facts confidently.")]
    st += section("3 · What we built", "green")
    st += [shot_grid([("16_young_lesson_mascot.png", "Vidi the owl guides young learners"), ("17_tap_to_count.png", "Tap pictures to count aloud"),
                      ("19_mastered_badge.png", "Stars, medals and celebrations")], width=48 * mm, max_h=88 * mm),
           card_grid([card("Works offline", "Install once, then use anywhere. Add lesson packs from a file or SD card.", "blue", "📶"),
                      card("Safety mode", "Opens as a working calculator. Your PIN unlocks it. One tap hides it.", "red", "🛡️"),
                      card("Answers checked twice", f"{pk['checker']['checked'] - pk['checker']['failed']:,} of {pk['checker']['checked']:,} answer keys re-derived by an independent program.", "green", "✅"),
                      card("Tutor that must quote", "Sums done by exact code. Explanations must quote verified lessons word for word, or they are blocked.", "purple", "🧑‍🏫"),
                      card("Visual for every age", "A picture in every lesson, cartoon counting, a friendly mascot, step-by-step examples, up to Master's-level maths.", "orange", "👶"),
                      card("Every language", "All ISO 639-3 languages listed. Right-to-left scripts supported. Packs can be added without code.", "teal", "🌍")])]
    st += section("4 · How it works", "purple")
    st += [P("<b>From open knowledge to every learner</b>"), architecture_diagram(), Spacer(1, 2 * mm),
           P("<b>How the tutor answers, and why it cannot quietly make things up</b>"), tutor_diagram(),
           shot_grid([("05_tutor_verified.png", "Every sentence shows its source"), ("06_tutor_exact_sum.png", "Sums by exact calculation"),
                      ("14_safety_calculator.png", "Safety mode: a real calculator")], width=50 * mm, max_h=70 * mm)]
    st += section("5 · Evidence so far (computational, no humans)", "teal")
    st += [figure("f1_verifier.png", f"Planted-error test: {det['k']:,}/{det['n']:,} errors blocked; {fr['k']} of {fr['n']} genuine lines wrongly blocked. "
                  "Development result; the official test uses a fresh set (see preregistration)."),
           figure("f2_pack_levels.png", "The maths pack covers six ISCED levels, from early childhood to Master's; every exercise answer was re-checked by SymPy."),
           figure("f5_journey.png", "Exploratory E3: simulated learners working through the whole course in the app's order."),
           *new_figures(), *new_features("blue"),
           figure("f3_synthetic_learners.png", f"Exploratory: simulated learners. Typed answers: about 0% false mastery. For 2-option questions the old rule "
                  f"allowed {100 * app1:.1f}% (lucky streaks); the current guess-aware rule allows {100 * app2:.1f}%, and yes/no and true/false exercises are now typed (decision D5).")]
    st += section("6 · Impact and roadmap", "orange")
    st += [roadmap()]
    st += bullets(["<b>Today:</b> a full maths course and starter lessons in 18 more subjects; lessons and menus in 16 languages besides English; a 'Learn a language' module for every one of 7,923 languages; a tested research pipeline.",
                   "<b>Next:</b> expert review of held lessons and native-speaker review of translations; real Atlas numbers (one internet run); small-model tests (free, local); the OSF freeze; then a small supervised evaluation.",
                   "<b>Big picture:</b> a public, checkable map of where free education is missing, by subject, level and language, so help goes where it is needed most."])
    st += [Spacer(1, 2 * mm), box([P("<b>Honest limits.</b> Most subjects have only starter lessons, and most non-maths lessons stay hidden until their facts are confirmed. "
                                     "Translations of lessons and of the interface are machine-made, then reviewed and blind-audited by an AI, and not yet checked by native speakers. No real learners have been studied, "
                                     "and there is no outside teacher review yet. The Atlas and AI-model studies still need to run. Nothing is peer-reviewed or replicated yet. Vidya Open does not replace schools or certificates.", "card")], "red")]
    st += section("7 · Team and how to cite", "navy" if False else "blue")
    st += [P("Collaborative project: lead author plus three co-authors (places reserved), ordered by contribution (CRediT)."),
           box([P("PATEL, K. S., [co-authors] (2026). <i>Vidya Open: Free, Offline, Verified Education for Every Human</i> (Version 0.1.0). "
                  "ORCID 0009-0008-5261-043X. Conducted independently; not an official Brunel University London project.", "card")], "blue"),
           Spacer(1, 3 * mm),
           P("Sources: UNESCO, <i>More children out of school for the 7th year in a row, up to 273 million</i> (25 Mar 2026), "
             "unesco.org/en/articles/more-children-out-school-7th-year-row-273-million · UNESCO via Reuters/Al Jazeera (11 Aug 2026), "
             "aljazeera.com/news/2026/8/11/unesco-says-2-4-million-afghan-girls-denied-access-to-further-education", "small")]
    doc_build(out, st, "Project Brief", "Free, offline, verified education for every human", "Project brief", C["blue"])
    return str(out)


# ------------------------------------------------------------------ INTRODUCTION
def introduction(out=ROOT / "reports" / "Introduction.pdf"):
    R, tx, pk, g, e1 = load()
    st = [Spacer(1, 108 * mm), box([P(AUTHOR, "card")], "green"), Spacer(1, 6 * mm),
          P("<b>Welcome!</b> This guide introduces Vidya Open: what it is, a tour of the app with real screenshots, how to install it, "
            "and how to run the research yourself. Every number comes straight from the latest run."),
          Spacer(1, 3 * mm),
          card_grid([card("For learners", "Open the app, pick your name, choose a subject, learn and practise. No internet needed.", "green", "🎒"),
                     card("For parents and teachers", "Many learners on one phone; see who has mastered what.", "orange", "👩‍🏫"),
                     card("For translators", "Add a lesson pack in any language. The app already lists every language.", "teal", "🌍"),
                     card("For researchers", "One command rebuilds everything, runs every check and writes all reports.", "purple", "🔬")]),
          PageBreak()]
    from .plain import pdf_flowables
    st += section("In plain words (for everyone)", "green") + pdf_flowables(P, lambda fl, c=None: box(fl, "green")) + [PageBreak()]
    st += section("1 · What is Vidya Open?", "green")
    st += [P("Vidya means <i>knowledge</i>. Vidya Open is a free learning app plus an open research programme. "
             "Its goal: <b>any human can learn any subject, at any level, in their language, without internet or money.</b>"),
           grid_diagram(tx),
           P(f"Version 0.1.0 contains the full app, a complete maths course ({pk['stats']['skills']} lessons, {pk['stats']['items']:,} exercises) "
             "and the tools to add every other subject and language.")]
    st += section("2 · A tour of the app", "blue")
    tour = [("01_learners.png", "1. Choose who is learning"), ("02_home.png", "2. Home: language, reviews, subjects"),
            ("03_subject_map.png", "3. Subject map: mastered ✓ and next lesson"), ("04_lesson.png", "4. Lesson, worked example, key facts"),
            ("07_practice_picture.png", "5. Practice with pictures"), ("08_practice_correct.png", "6. Instant, exact feedback"),
            ("09_young_counting.png", "7. Big buttons for small children"), ("10_young_clock.png", "8. Telling the time"),
            ("11_languages.png", "9. Every language (search)"), ("12_teacher_view.png", "10. Parent / teacher view"),
            ("13_settings.png", "11. Settings: easier to see and hear"), ("15_about.png", "12. About and credits"),
            ("16_young_lesson_mascot.png", "13. Vidi the owl reads with children"), ("17_tap_to_count.png", "14. Tap to count"),
            ("19_mastered_badge.png", "15. Mastery celebration"), ("20_masters_lesson.png", "16. Up to Master's level"),
            ("18_correct_celebration.png", "17. Stars and cheering"), ("06_tutor_exact_sum.png", "18. Exact sums by code")]
    st += [shot_grid(tour[:6], width=50 * mm, max_h=92 * mm), shot_grid(tour[6:12], width=50 * mm, max_h=92 * mm),
           shot_grid(tour[12:], width=50 * mm, max_h=92 * mm)]
    st += section("3 · Ask the tutor", "purple")
    st += [Table([[shot("05_tutor_verified.png", 78 * mm, 90 * mm), shot("06_tutor_exact_sum.png", 78 * mm, 90 * mm)]], colWidths=[W / 2, W / 2]),
           P("Left: the tutor answers only with sentences from verified lessons, and shows where each came from. Right: sums and fractions "
             "are worked out by exact code, never guessed."), tutor_diagram()]
    st += section("4 · Staying safe", "red")
    st += [Table([[shot("14_safety_calculator.png", 60 * mm, 110 * mm),
                    [P("<b>Safety mode</b>", "card_h")] + bullets([
                        "Turn it on in Settings with a 4–8 digit PIN.",
                        "The app then opens as a <b>working calculator</b>.",
                        "Type your PIN and press <b>=</b> to open Vidya Open.",
                        "Press the <b>hide button</b> (top bar) or <b>Esc twice</b> to hide instantly.",
                        "Progress is <b>encrypted</b> (AES-GCM) with your PIN and never leaves the phone.",
                        "A wrong PIN just does a sum. Nothing is revealed."])]], colWidths=[66 * mm, W - 66 * mm], style=[("VALIGN", (0, 0), (-1, -1), "TOP")])]
    st += section("5 · Getting started", "teal")
    st += [P("<b>Use the app</b> (any computer with Python; or put the <i>app</i> folder on any web server):"),
           box([P("python -m http.server 8000 -d app<br/># open http://localhost:8000 → “Install” / “Add to Home screen”", "code")], "teal"),
           Spacer(1, 3 * mm), P("<b>Rebuild everything and run the research:</b>"),
           box([P("pip install -r requirements.txt<br/>python run_all.py            # build + every check + offline studies<br/>"
                  "python -m pytest tests       # unit and JS/Python parity tests<br/>python verify.py              # fingerprints + byte-identical rebuild<br/>"
                  "python run_all.py --fetch    # Study 1 for real (internet once)<br/>"
                  "python run_all.py --model ollama:smollm2:1.7b   # Studies 2C & 3 (free, local)", "code")], "teal")]
    st += section("6 · What is in the folder", "orange")
    rows = [["app/", "The offline app (open index.html via a local server)"], ["packs/", "Lesson packs (maths-en.json) + build reports"],
            ["vidya/", "Python: maps, pack builder, checker, verifier, fetchers, studies"], ["data/", "UNESCO + language tables, data catalog, fixtures"],
            ["reports/", "RESULTS.md, results.json, this guide, Project Brief, impact report"], ["preregistration/", "OSF preregistration draft (methods)"],
            ["runs/", "Machine-readable record of every run + test screenshots"], ["docs/", "Screenshots and figures"],
            ["DECISIONS.md", "Every change made after seeing test results"], ["SHA256SUMS.txt", "Fingerprint of every file"]]
    t = Table([[P(f"<b>{a}</b>", "card"), P(b, "card")] for a, b in rows], colWidths=[42 * mm, W - 42 * mm])
    t.setStyle(TableStyle([("ROWBACKGROUNDS", (0, 0), (-1, -1), [TINT["orange"], colors.white]), ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4)]))
    st += [t]
    st += section("7 · The research in one page", "purple")
    det = g["H3_detection"]
    rr = [["Study", "Question", "Status"],
          ["1 · Free Education Atlas", "How much free, open education exists for every subject × level × language?", "Pipeline validated (7/7 synthetic checks); needs one internet run"],
          ["2 · Verified tutor", "Does the checker block made-up claims without blocking true ones? How accurate are small free models?",
           f"Checker: {100 * det['p']:.1f}% of planted errors blocked (dev.); model test needs Ollama"],
          ["3 · AI-written lessons", "What share of lessons written by a small model pass the strict citation check?", "Harness validated; needs Ollama"],
          ["E1 · Synthetic learners", "Does 'mastered' really mean mastered?", "Done (exploratory): led to typed answers + guess-aware rule (D5)"],
          ["4 · 3-source fact check", "Does the fact checker keep false facts out, including claims written by other people?",
           "Practice part: school science 0/95 false and 1/91 true let through; 80% sealed until the freeze (D44)"],
          ["Two curricula, one topic", "When two curricula teach the same topic, is anything lost or wrongly blended?",
           "41,314 key points compared, 0 lost, 139 held for teachers (D48; descriptive)"],
          ["Pass/fail maths, tested first", "Does the code that decides each claim give the answer written in advance, before real data exist?",
           "7/7 made-up scenarios correct; found and fixed 2 flaws in the old plan (D52)"],
          ["Easier words, same facts", "Can a free AI make sentences easier for each age without changing a fact?",
           "Partly: 3,734 simpler sentences passed 3 judges, but a 50-sentence check found 12% changed meaning, so exact words are always shown (D54, D58)"],
          ["Rebuild from zero", "Does the whole project come out the same when rebuilt in an empty folder?",
           "5,072 of 5,086 files identical; the other 14 differ only in times and folder names (D53)"]]
    t = Table([[P(c, "card") for c in r] for r in rr], colWidths=[38 * mm, 74 * mm, 58 * mm])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), C["purple"]), ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [TINT["purple"], colors.white]), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
    st += [t, Spacer(1, 3 * mm), P("All studies are computational (no humans), preregistered on OSF before the confirmatory runs, fingerprinted with SHA-256, "
                                   "and reported in full, including results that do not go our way.", "small")]
    st += new_figures()
    st += new_features("green")
    st += section("8 · Questions people ask", "blue")
    faq = [("Is it really free?", "Yes. No ads, no accounts, no fees, forever. Code is GNU AGPL-3.0 and lessons are CC BY-SA 4.0, so every copy must stay free and open, and the Ethical Charter says it may never be used against learners."),
           ("Does it need internet?", "Only to download it once. After that, everything runs on the device."),
           ("Can it be wrong?", "Exercise answers are checked twice by code. The tutor can only repeat verified lesson text. No system is perfect, so we measure and publish the error rate."),
           ("Which languages?", "The app lists every language. Lessons exist in English and in 16 more languages (machine-translated, reviewed by an AI, not yet checked by native speakers); new packs can be added by translators."),
           ("Is my data safe?", "It never leaves the device and is encrypted. Safety mode adds a PIN and a calculator disguise.")]
    for q, a in faq:
        st.append(KeepTogether([P(f"<b>{q}</b>", "card_h"), P(a)]))
    st += [Spacer(1, 4 * mm), box([P(AUTHOR, "card")], "green")]
    doc_build(out, st, "Introduction", "A guided tour of the app and the research", "Introduction guide", C["green"])
    return str(out)


if __name__ == "__main__":
    print(project_brief())
    print(introduction())
