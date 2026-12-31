#!/bin/sh
# Harness only: one Esperanto translation pass with a run manifest. Usage: epo_pass.sh PASS
cd /home/user/vidya-open
P="$1"
export NLTK_ALLOW_PROXIED_URLOPEN=1 HF_HOME=/home/user/vidya-open/data/_cache/hf
python3 -m vidya.engine.run_manifest start epo "$P" "python3 scripts/languages/translate_starter.py epo_Latn" "runs/logs/translate_epo_pass$P.log" >> /home/user/work/gapnotes/epo_passes.log 2>&1
nice -n 5 python3 scripts/languages/translate_starter.py epo_Latn > "runs/logs/translate_epo_pass$P.log" 2>&1
echo "exit $?" >> "runs/logs/translate_epo_pass$P.log"
python3 -m vidya.engine.run_manifest end epo "$P" >> /home/user/work/gapnotes/epo_passes.log 2>&1
echo "epo pass $P done $(date -u +%H:%M:%S)" >> /home/user/work/gapnotes/epo_passes.log
