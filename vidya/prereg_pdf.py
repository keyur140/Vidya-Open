# Vidya Open: render the preregistration to PDF (reports/Preregistration.pdf), stamped with the SHA-256 of its source file
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) KP26 Research Lab, London, UK. Conducted independently; not an official Brunel University London project.
#               Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""
The PDF is a faithful rendering of preregistration/osf_preregistration.md, never a separate text. Its header carries the SHA-256
of the markdown it was made from, so a reader can check that the PDF and the registered file are the same document. Until the
OSF freeze it is stamped "DRAFT FOR REVIEW — NOT YET FROZEN".

In plain words: this turns the study plan into a tidy PDF for reviewers, with a fingerprint that proves it matches the real file.
"""
from __future__ import annotations

import hashlib
import re
import subprocess
import tempfile
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "preregistration" / "osf_preregistration.md"
OUT = ROOT / "reports" / "Preregistration.pdf"

CSS = """
body { font-family: 'DejaVu Sans', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; color: #1d2433; }
.banner { background: #14306b; color: #fff; padding: 14pt 16pt 12pt; margin: 0 0 12pt; border-radius: 6pt; }
.banner .tag { font-size: 9pt; font-weight: bold; letter-spacing: 1pt; color: #ffd400; }
.banner .t { font-size: 26pt; font-weight: bold; margin: 4pt 0 2pt; } .banner .s { font-size: 11.5pt; }
.dots span { display: inline-block; width: 10pt; height: 10pt; border-radius: 5pt; margin-left: 4pt; }
h1 { color: #14306b; font-size: 17pt; margin: 6pt 0 6pt; }
h2 { color: #fff; background: #1f4fa8; font-size: 13pt; margin: 18pt 0 8pt; padding: 4pt 8pt; border-radius: 3pt; page-break-after: avoid; }
h3 { color: #7a52c7; font-size: 11.5pt; margin: 12pt 0 4pt; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0 10pt; font-size: 9pt; page-break-inside: avoid; }
th, td { border: 1px solid #c9d0de; padding: 4pt 5pt; vertical-align: top; text-align: left; }
th { background: #1f4fa8; color: #fff; } tr:nth-child(even) td { background: #eef3fb; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 8.5pt; background: #f3f5f9; padding: 0 2pt; word-break: break-all; }
.stamp { border: 1.5px solid #e8892b; color: #8a4b12; background: #fdf0e2; padding: 6pt 9pt; margin: 0 0 12pt; font-size: 9.5pt; }
.meta { color: #5b6472; font-size: 9pt; margin-bottom: 10pt; border-left: 4pt solid #1e9e6a; background: #e1f5ec; padding: 6pt 9pt; }
"""


def build(frozen: bool = False) -> str:
    md = SRC.read_text(encoding="utf-8")
    # markdown needs a blank line before a list; the source file is left untouched, only the rendering is corrected
    md = re.sub(r"(?m)^(?!\s*[-*] |\s*\d+\. |\s*$)(.+)\n(\s*[-*] )", r"\1\n\n\2", md)
    digest = hashlib.sha256(SRC.read_bytes()).hexdigest()
    body = markdown.markdown(md, extensions=["tables", "fenced_code", "sane_lists"])
    stamp = "" if frozen else (
        f'<div class="stamp"><b>DRAFT FOR REVIEW — NOT YET FROZEN.</b> Shared before the OSF freeze so that reviewers can '
        f'still change the design. Rendered {date.today().isoformat()}.</div>')
    meta = (f'<div class="meta">KEYUR SHAILESHKUMAR PATEL · ORCID https://orcid.org/0009-0008-5261-043X · MSc Artificial '
            f'Intelligence student, Department of Computer Science, Brunel University London, UK; KP26 Research Lab, London, UK. '
            f'<i>Conducted independently; not an official Brunel University London project.</i><br>'
            f'Source file <code>preregistration/osf_preregistration.md</code> · SHA-256 <code>{digest}</code></div>')
    banner = ('<div class="banner"><div class="tag">OSF PREREGISTRATION · OPEN SCIENCE <span class="dots">'
              + "".join(f'<span style="background:{c}"></span>' for c in ("#ffd400", "#e8892b", "#1e9e6a", "#1a9bb0", "#7a52c7"))
              + '</span></div><div class="t">Vidya Open</div><div class="s">Research plan, written before the final tests '
              'are run · version 0.1.0</div></div>')
    html = f"<html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{banner}{stamp}{meta}{body}</body></html>"
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False, encoding="utf-8") as fh:
        fh.write(html)
        tmp = fh.name
    OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["wkhtmltopdf", "--quiet", "--encoding", "utf-8", "--page-size", "A4", "--margin-top", "16mm",
                    "--margin-bottom", "16mm", "--margin-left", "16mm", "--margin-right", "16mm",
                    tmp, str(OUT)], check=True, stderr=subprocess.DEVNULL)
    Path(tmp).unlink(missing_ok=True)
    return str(OUT)


if __name__ == "__main__":
    print(build())
