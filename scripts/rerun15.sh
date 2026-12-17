#!/usr/bin/env bash
# Vidya Open: re-run the 15 non-Gujarati lesson languages, one pass each, with D61 run manifests.
# Author: KEYUR SHAILESHKUMAR PATEL, ORCID https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science,
#   Brunel University London, UK; 2) KP26 Research Lab, London, UK
# Note: Conducted independently; not an official Brunel University London project.
# Rebuilt on 2026-11-28 from runs/logs/rerun15*.log and the guj-pass20 manifest (the original script was not in the handover zip).
# Usage: scripts/rerun15.sh <pass> [nllb codes...]      e.g. scripts/rerun15.sh 2
# Order follows the earlier logs (hin, ben, urd, arb first). Gujarati is excluded: it is finished (pass 20).
set -euo pipefail
cd "$(dirname "$0")/.."
PASS="${1:?pass number}"; shift || true
LANGS=("$@")
[ ${#LANGS[@]} -eq 0 ] && LANGS=(hin_Deva ben_Beng urd_Arab arb_Arab spa_Latn fra_Latn swh_Latn zho_Hans por_Latn rus_Cyrl ind_Latn hau_Latn amh_Ethi pbt_Arab prs_Arab)
LOG=runs/logs/rerun15-pass${PASS}.log
for code in "${LANGS[@]}"; do
  iso=$(python3 -c "import sys; from vidya.translate import LANGS; print(LANGS[sys.argv[1]][0])" "$code")
  cmd="python3 -m vidya.translate $code --force"
  tlog="runs/logs/translate_${iso}_pass${PASS}.log"
  python3 -m vidya.engine.run_manifest start "$iso" "$PASS" "$cmd" "$tlog" | tee -a "$LOG"
  $cmd > "$tlog" 2>&1
  python3 -m vidya.engine.run_manifest end "$iso" "$PASS" | tee -a "$LOG"
  echo "$iso done $(date -u +%H:%M:%S)" | tee -a "$LOG"
done
