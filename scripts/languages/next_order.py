# Vidya Open: the order in which more app languages are built (D77), computed from the Study 5 result only.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
"""python3 scripts/languages/next_order.py        writes data/languages/next_order.json

Rule (D77): of the FLORES-200 languages that are not yet app languages, take those where at least 9 in 10 of the 200 Study 5
sentences passed every check (coverage >= 0.90), best first by the mean chrF++ of the accepted sentences. This is a build order,
chosen after Study 5 was scored; it is not a study result and tests nothing. Only scores are read and written, never a sentence."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = {"guj", "amh", "arb", "ben", "cmn", "fra", "hau", "hin", "ind", "pbt", "por", "prs", "rus", "spa", "swh", "urd"}
MIN_COVERAGE = 0.90

if __name__ == "__main__":
    res = ROOT / "runs/confirmatory/study5/result.json"
    langs = json.loads(res.read_text(encoding="utf-8"))["languages"]
    others = {k: v for k, v in langs.items() if v["iso"] not in APP}
    ok = [(v["mean_chrfpp_accepted"], k, v) for k, v in others.items()
          if v.get("coverage", 0) >= MIN_COVERAGE and v.get("mean_chrfpp_accepted") is not None]
    ok.sort(key=lambda x: (-x[0], x[1]))
    out = {"rule": "coverage >= 0.90 of the 200 Study 5 sentences, then mean chrF++ of the accepted sentences, best first (D77)",
           "source": "runs/confirmatory/study5/result.json", "languages_not_in_app": len(others), "qualify": len(ok),
           "order": [{"rank": i, "nllb": k, "iso": v["iso"], "name": v["name"], "coverage": v["coverage"], "accepted": v["accepted"],
                      "mean_chrfpp_accepted": v["mean_chrfpp_accepted"]} for i, (_, k, v) in enumerate(ok, 1)]}
    p = ROOT / "data/languages/next_order.json"
    p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"{len(ok)} of {len(others)} languages qualify; first: " + ", ".join(x["name"] for x in out["order"][:5]))
