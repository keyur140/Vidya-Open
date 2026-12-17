# REPRODUCE.md: how to rebuild and check Vidya Open

Author: KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X
Affiliations: (1) MSc AI student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK.
Conducted independently; not an official Brunel University London project.
Contact: kp26.research.lab@gmail.com

## In easy words
Anyone can download this project and get the same results on their own computer. You install Python, run one command, and compare the fingerprints (SHA-256) the program prints with the ones in `SHA256SUMS.txt`. If they match, nothing has changed.

## 1. What you need
- Python 3.13 (tested with 3.13.18); `pip install -r requirements.txt`
- About 2 GB of disk space for the translation model (optional step 4)
- The app itself needs only a web browser.

## 2. Frozen settings
| Item | Value |
|---|---|
| Master seed | `MASTER_SEED = 20261111` (`vidya/__init__.py`) |
| Translation model | facebook/nllb-200-distilled-600M, converted to CTranslate2 int8 |
| Translation model fingerprint | SHA-256 `8121bae4e639c16e3f61bd0eadf26e4f53a6e731f8b7bffbbc674a5757f772a2` (`data/_cache/mt/model.sha256`) |
| Easy-level model | Qwen/Qwen2.5-1.5B-Instruct (open weights) |
| Blind-audit seeds | Listed per language in `runs/translate/audit/*-gate.json` and `runs/ui_translate/audit/*-gate.json` |

## 3. Rebuild and check everything (offline)
```
python run_all.py          # build + all checks + studies; writes reports/RESULTS.md
python verify.py           # checks every file against SHA256SUMS.txt and MERKLE_ROOT.txt
python -m pytest tests     # unit tests
```

## 4. Optional: re-run the translations
```
python -m vidya.translate <lang>       # lesson sentences, e.g. guj
python -m vidya.ui_translate <lang>    # interface strings
```
Reviewed and audited texts are stored in `vidya/mt_review/`, so a re-run gives the same output.

## 5. Optional: online steps
- `python run_all.py --fetch` downloads public sources once. It sends an honest User-Agent and respects robots.txt.
- `python run_all.py --model ollama:smollm2:1.7b` runs the studies that need a free local model.

## 6. What you will not be able to reproduce exactly
- The AI grader verdicts (🟡 AI grading): the graders are hosted AI models. Their saved grade files and the sha256 of each file are kept in `runs/*/audit/`, so the recorded verdicts can still be checked.
- Release signatures: only the author holds the signing key.

## 7. How to cite
See `CITATION.cff`.
