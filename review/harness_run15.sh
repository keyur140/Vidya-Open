#!/usr/bin/env bash
# Harness only (not part of the study): run rerun15.sh one language at a time, skip finished ones, copy outputs after each.
# Usage: run15.sh <pass> [nllb codes ...]   (default: all 15)
set -uo pipefail
PASS="${1:-2}"; shift || true
CODES="${*:-hin_Deva ben_Beng urd_Arab arb_Arab spa_Latn fra_Latn swh_Latn zho_Hans por_Latn rus_Cyrl ind_Latn hau_Latn amh_Ethi pbt_Arab prs_Arab}"
cd /home/user/work/vidya-open
DEST=/mnt/project-files/vidya-open-changes/pass${PASS}-outputs
LOG=runs/logs/rerun15-pass${PASS}.log
for code in $CODES; do
  iso=$(python3 -c "import sys; from vidya.translate import LANGS; print(LANGS[sys.argv[1]][0])" "$code")
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); sys.exit(0 if d.get('ended') and d.get('inputs_before')==d.get('inputs_after') else 1)" runs/translate/manifests/${iso}-pass${PASS}.json 2>/dev/null && { echo "skip $iso (pass $PASS already ended)"; continue; }
  scripts/rerun15.sh "$PASS" "$code" || echo "FAILED $code" >> "$LOG"
  mkdir -p "$DEST"; tar -czf "$DEST/.tmp.tgz" runs packs vidya/mt_terms vidya/mt_review vidya/lexicon vidya/mt_drafts vidya/translate.py DECISIONS.md requirements.txt && mv "$DEST/.tmp.tgz" "$DEST/pass${PASS}-runs-packs.tgz"
  cp "$LOG" "$DEST/"
done
echo ALLDONE >> "$LOG"; cp "$LOG" "$DEST/"
