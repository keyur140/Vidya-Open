# REPRODUCE.md: how to rebuild and check Vidya Open

Author: KEYUR SHAILESHKUMAR PATEL, ORCID 0009-0008-5261-043X
Affiliations: (1) MSc AI student, Department of Computer Science, Brunel University London, UK; (2) KP26 Research Lab, London, UK.
Conducted independently; not an official Brunel University London project.
Contact: kp26.research.lab@gmail.com

## In easy words
Anyone can download this project and get the same results on their own computer. You install Python, run one command, and compare the fingerprints (SHA-256) the program prints with the ones in `SHA256SUMS.txt`. If they match, nothing has changed.

## 1. What you need
- Python 3.13 (tested with 3.13.18); `pip install -r requirements.txt`
- About 3.2 GB of disk space for the models and word data of optional step 4 (NLLB 651 MB, LaBSE 1.9 GB, NLI 369 MB, MiniLM 91 MB, WordNet data 171 MB)
- The app itself needs only a web browser.

## 2. Frozen settings
| Item | Value |
|---|---|
| Master seed | `MASTER_SEED = 20261111` (`vidya/__init__.py`) |
| Translation model | facebook/nllb-200-distilled-600M, converted to CTranslate2 int8 |
| Translation model fingerprint | `model.bin`, 622,596,105 bytes, SHA-256 `8121bae4e639c16e3f61bd0eadf26e4f53a6e731f8b7bffbbc674a5757f772a2` (each run writes it to `data/_cache/mt/model.sha256`, a local file that is not in the repository; all files of the model: `runs/translate/models_pass2_sha256.txt`) |
| Sentence check model | sentence-transformers/LaBSE, revision `836121a0533e5664b21c7aacc5d22951f2b8b25b`; `model.safetensors`, 1,883,734,344 bytes, SHA-256 `77d8e1f2dbab6eb5d3c261ce9d3dbf1e3c69e02938c95f934f94f42c22dfa31f` (all files: `runs/translate/models_pass2_sha256.txt`) |
| Meaning check model (NLI) | MoritzLaurer/DeBERTa-v3-base-mnli-fever-anli, revision `6f5cf0a2b59cabb106aca4c287eed12e357e90eb`; `model.safetensors`, 368,877,646 bytes, SHA-256 `06d6fd89edd4f97816831626daafbdb0b029cf63bae8edc0bccab1d64e2e7707` |
| Interface draft check model | sentence-transformers/all-MiniLM-L6-v2, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; `model.safetensors`, 90,868,376 bytes, SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db` |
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
python -m vidya.translate <code> --force   # lesson sentences; <code> is the model's language code, e.g. guj_Gujr
python -m vidya.ui_translate <lang>        # interface strings; <lang> is the three-letter code, e.g. guj
```
Reviewed and audited texts are stored in `vidya/mt_review/`, so a re-run gives the same output. The 16 codes are in the `command` line of each `runs/translate/manifests/*-pass44.json`. Without `--force` the first command only reads the stored result; with a code it does not know, it runs every language the model has.

This step needs more than `requirements.txt`: `pip install ctranslate2 transformers sentence-transformers sentencepiece torch nltk` (used here: ctranslate2 4.9.1, transformers 5.24.1, sentence-transformers 6.3.0, sentencepiece 0.2.3, torch 2.15.0, nltk 3.10.4). The program does not fetch the translation model or the WordNet data. Prepare them once, for example:
```
ct2-transformers-converter --model facebook/nllb-200-distilled-600M --quantization int8 --output_dir data/_cache/mt/nllb600-int8 --copy_files tokenizer.json sentencepiece.bpe.model special_tokens_map.json tokenizer_config.json
python -m nltk.downloader -d data/_cache/nltk_data wordnet omw-1.4
```
The other three models are downloaded on first use. No model is checked automatically: compare the SHA-256 of each with the table in section 2 yourself.

## 5. Optional: online steps
- `python run_all.py --fetch` downloads public sources once. It sends an honest User-Agent and respects robots.txt.
- `python run_all.py --model ollama:smollm2:1.7b` runs the studies that need a free local model.

## 6. What you will not be able to reproduce exactly
- The AI grader verdicts (🟡 AI grading): the graders are hosted AI models. Their saved grade files and the sha256 of each file are kept in `runs/*/audit/`, so the recorded verdicts can still be checked.
- Release signatures: only the author holds the signing key.

## 7. How to cite
See `CITATION.cff`.
