# Vidya Open: refresh the written reports from the current run files, without re-running any study or translation.
# Author: KEYUR SHAILESHKUMAR PATEL (ORCID https://orcid.org/0009-0008-5261-043X)
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; (2) KP26 Research Lab, London, UK
# Conducted independently; not an official Brunel University London project.
# Licence: AGPL-3.0-only (code) · Ethical Charter: ETHICAL_CHARTER.md — made for learning, never against learners.
"""python scripts/refresh_docs.py

Re-reads reports/results.json, refreshes its language summary from runs/translate/*.json, then rewrites reports/RESULTS.md,
the plain-words block of README.md and every PDF report. Nothing is translated, fetched or re-measured here."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main():
    import run_all
    from vidya import brief_docs, ethics_pdf, exploratory_report, figures, impact_charts, impact_detailed, impact_report, prereg_pdf
    from vidya.plain import markdown as plain
    from vidya.provenance import write_json
    from vidya.study import languages as languages_study
    rf = ROOT / "reports" / "results.json"
    R = json.loads(rf.read_text(encoding="utf-8"))
    R["exploratory_all_languages"] = languages_study.run()
    write_json(rf, R)
    (ROOT / "reports" / "RESULTS.md").write_text(run_all.render_md(R, R["study1_atlas"]), encoding="utf-8")
    rd = (ROOT / "README.md").read_text(encoding="utf-8")
    rd = re.sub(r"<!-- PLAIN:START -->.*?<!-- PLAIN:END -->",
                lambda m: "<!-- PLAIN:START -->\n" + plain(R, heading="## In plain words (for everyone)") + "\n<!-- PLAIN:END -->", rd, flags=re.S)
    (ROOT / "README.md").write_text(rd, encoding="utf-8")
    impact_charts.build()
    figures.build()
    done = ["reports/RESULTS.md", "README.md (plain-words block)", "charts"]
    for name, fn in [("impact_report.pdf", impact_report.build),
                     ("Impact_Summary.pdf", lambda: impact_report.build(ROOT / "reports" / "Impact_Summary.pdf", personal=False)),
                     ("Ethics_and_Compliance_Review.pdf", ethics_pdf.build),
                     ("Project_Brief.pdf", brief_docs.project_brief), ("Introduction.pdf", brief_docs.introduction),
                     ("Exploratory_Run_Report.pdf", exploratory_report.build), ("Preregistration.pdf", prereg_pdf.build),
                     ("Impact_In_Detail.pdf", impact_detailed.build),
                     ("Impact_In_Detail_for_others.pdf", lambda: impact_detailed.build(ROOT / "reports" / "Impact_In_Detail_for_others.pdf", personal=False))]:
        fn()
        done.append("reports/" + name)
    print("refreshed:", ", ".join(done))


if __name__ == "__main__":
    main()
