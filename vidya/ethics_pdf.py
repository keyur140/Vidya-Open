# Vidya Open: build reports/Ethics_and_Compliance_Review.pdf from ETHICS_AND_COMPLIANCE.md
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""The PDF is generated from the Markdown file, so the two can never say different things."""
from __future__ import annotations

import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer, TableStyle

from .provenance import ROOT

FD = "/usr/share/fonts/truetype/dejavu/"
try:
    for n, f in (("DV", "DejaVuSans.ttf"), ("DVB", "DejaVuSans-Bold.ttf"), ("DVI", "DejaVuSans-Oblique.ttf"), ("DVBI", "DejaVuSans-BoldOblique.ttf")):
        pdfmetrics.registerFont(TTFont(n, FD + f))
    registerFontFamily("DV", normal="DV", bold="DVB", italic="DVI", boldItalic="DVBI")
    BASE, BOLD = "DV", "DVB"
except Exception:                                            # pragma: no cover
    BASE, BOLD = "Helvetica", "Helvetica-Bold"

BLUE, GREEN, AMBER, GREY = colors.HexColor("#c43d5b"), colors.HexColor("#1e7d4f"), colors.HexColor("#b25e00"), colors.HexColor("#555555")
BAND = colors.HexColor("#c43d5b")          # colour theme of this report (shared palette with the other Vidya Open PDFs)
ST = {
    "h1": ParagraphStyle("h1", fontName=BOLD, fontSize=22, leading=27, textColor=BLUE, spaceAfter=6),
    "h2": ParagraphStyle("h2", fontName=BOLD, fontSize=14, leading=18, textColor=colors.white, backColor=BAND, borderPadding=(4, 7, 5, 7),
                         spaceBefore=16, spaceAfter=9),
    "h3": ParagraphStyle("h3", fontName=BOLD, fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=8, spaceAfter=3),
    "p": ParagraphStyle("p", fontName=BASE, fontSize=10, leading=14.5, spaceAfter=5),
    "b": ParagraphStyle("b", fontName=BASE, fontSize=10, leading=14.5, leftIndent=14, bulletIndent=3, spaceAfter=2.5),
    "c": ParagraphStyle("c", fontName=BASE, fontSize=8.2, leading=11),
    "ch": ParagraphStyle("ch", fontName=BOLD, fontSize=8.4, leading=11, textColor=colors.white),
}
# The status marks are drawn as coloured words, because emoji do not print reliably in PDF fonts.
MARKS = [("✅", f'<font color="#1e7d4f"><b>[Done]</b></font>'), ("⚠️", '<font color="#b25e00"><b>[To do]</b></font>'), ("⚠", '<font color="#b25e00"><b>[To do]</b></font>'),
         ("ℹ️", '<font color="#555555"><b>[Info]</b></font>'), ("ℹ", '<font color="#555555"><b>[Info]</b></font>')]


def inline(t: str) -> str:
    t = t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    t = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", lambda m: f'<link href="{m.group(2)}" color="#1f4fa8"><u>{m.group(1)}</u></link>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"(?<![\*\w])\*(?!\s)(.+?)(?<!\s)\*(?![\*\w])", r"<i>\1</i>", t)
    t = re.sub(r"`([^`]+)`", r'<font face="Courier">\1</font>', t)
    for a, b in MARKS:
        t = t.replace(a, b)
    return t


def table(rows: list[list[str]], width: float):
    n = len(rows[0])
    lens = [max(len(r[i]) if i < len(r) else 0 for r in rows) for i in range(n)]
    w = [min(max(L, 11), 90) ** 0.75 for L in lens]             # wider text gets a wider column, gently
    cw = [width * x / sum(w) for x in w]
    data = [[Paragraph(inline(c), ST["ch"]) for c in rows[0]]] + [[Paragraph(inline(c), ST["c"]) for c in (r + [""] * n)[:n]] for r in rows[1:]]
    t = LongTable(data, colWidths=cw, repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), BLUE), ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#c5cfdf")),
                           ("VALIGN", (0, 0), (-1, -1), "TOP"), ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#fbe6ec")]),
                           ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]))
    return t


def build(src=None, out=None):
    src = src or ROOT / "ETHICS_AND_COMPLIANCE.md"
    out = out or ROOT / "reports" / "Ethics_and_Compliance_Review.pdf"
    page = landscape(A4)
    doc = SimpleDocTemplate(str(out), pagesize=page, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                            title="Vidya Open: Ethics, safety and regulatory review", author="KEYUR SHAILESHKUMAR PATEL")
    width = page[0] - 30 * mm
    flow, rows, para = [], [], []

    def flush():
        nonlocal rows, para
        if para:
            flow.append(Paragraph(inline(" ".join(para)), ST["p"]))
            para = []
        if rows:
            flow.extend([table(rows, width), Spacer(1, 6)])
            rows = []

    for line in src.read_text(encoding="utf-8").split("\n"):
        s = line.strip()
        if s.startswith("|"):
            if para:
                flush()
            cells = [c.strip() for c in s.strip("|").split("|")]
            if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                rows.append(cells)
            continue
        if rows:
            flush()
        if not s or s == "---":
            flush()
            continue
        m = re.match(r"(#{1,3})\s+(.*)", s)
        if m:
            flush()
            flow.append(Paragraph(inline(m.group(2)), ST["h" + str(len(m.group(1)))]))
        elif re.match(r"[-•]\s+", s):
            flush()
            flow.append(Paragraph(inline(re.sub(r"^[-•]\s+", "", s)), ST["b"], bulletText="•"))
        elif re.match(r"\d+\.\s+", s):
            flush()
            num, rest = s.split(".", 1)
            flow.append(Paragraph(inline(rest.strip()), ST["b"], bulletText=num + "."))
        else:
            para.append(s)
    flush()

    def footer(canvas, d):
        canvas.saveState()
        canvas.setFillColor(BAND); canvas.rect(0, 0, page[0], 7 * mm, fill=1, stroke=0)
        canvas.setFont(BASE, 7.5)
        canvas.setFillColor(colors.white)
        canvas.drawString(15 * mm, 2.4 * mm, "Vidya Open · Ethics, safety and regulatory review · KEYUR SHAILESHKUMAR PATEL · a self-check, not legal advice")
        canvas.drawRightString(page[0] - 15 * mm, 2.4 * mm, f"Page {d.page}")
        canvas.restoreState()

    def cover(canvas, d):
        canvas.saveState()
        canvas.setFillColor(BAND); canvas.rect(0, page[1] - 44 * mm, page[0], 44 * mm, fill=1, stroke=0)
        for i, col in enumerate(["#ffd400", "#e8892b", "#1e9e6a", "#1a9bb0", "#7a52c7"]):
            canvas.setFillColor(colors.HexColor(col)); canvas.circle(page[0] - (20 + i * 12) * mm, page[1] - 14 * mm, 3.8 * mm, fill=1, stroke=0)
        canvas.setFillColor(colors.white)
        canvas.setFont(BOLD, 10); canvas.drawString(15 * mm, page[1] - 14 * mm, "ETHICS · SAFETY · LAW")
        canvas.setFont(BOLD, 28); canvas.drawString(15 * mm, page[1] - 30 * mm, "Vidya Open")
        canvas.setFont(BASE, 12); canvas.drawString(15 * mm, page[1] - 39 * mm, "Ethics, safety and regulatory review — a self-check, not legal advice")
        canvas.restoreState()
        footer(canvas, d)

    flow.insert(0, Spacer(1, 34 * mm))
    doc.build(flow, onFirstPage=cover, onLaterPages=footer)
    return out


if __name__ == "__main__":
    print(build())
