#!/bin/sh
# Harness only: one Occitan translation pass with a run manifest. Usage: oci_pass.sh PASS
cd /home/user/vidya-open
P="$1"
export NLTK_ALLOW_PROXIED_URLOPEN=1 HF_HOME=/home/user/vidya-open/data/_cache/hf HF_HUB_OFFLINE=1
python3 -m vidya.engine.run_manifest start oci "$P" "python3 scripts/languages/translate_starter.py oci_Latn" "runs/logs/translate_oci_pass$P.log" >> /home/user/work/gapnotes/oci_passes.log 2>&1
nice -n 5 python3 scripts/languages/translate_starter.py oci_Latn > "runs/logs/translate_oci_pass$P.log" 2>&1
echo "exit $?" >> "runs/logs/translate_oci_pass$P.log"
python3 -m vidya.engine.run_manifest end oci "$P" >> /home/user/work/gapnotes/oci_passes.log 2>&1
echo "oci pass $P done $(date -u +%H:%M:%S)" >> /home/user/work/gapnotes/oci_passes.log
