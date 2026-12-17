#!/bin/bash
# usage: prs_ux.sh A|B N  -> runs prs_u.py, auto-adds translit-flagged words as loanwords, reruns; output /tmp/claude-0/next.txt
cp /home/user/work/vidya-open/vidya/mt_terms/prs.json /home/user/work/review/prs_terms_backup.json
cd /home/user/work/review
python3 prs_u.py $1 $2 > /tmp/claude-0/next.txt
for r in 1 2 3; do if grep -q "CHECK FAIL" /tmp/claude-0/next.txt; then
  W=$(python3 -c "import re,sys;print(' '.join(sorted({w.strip('۔،.,') for w in re.findall(r'translit (\S+?)~', open('/tmp/claude-0/next.txt',encoding='utf-8').read())})))")
  if [ -n "$W" ] && ! grep "^\['" /tmp/claude-0/next.txt | grep -qv "^\['translit"; then
    echo "adding loanwords: $W"; (cd ../vidya-open && python3 ../review/addlw_gen.py prs $W >/dev/null)
    python3 prs_u.py $1 $2 > /tmp/claude-0/next.txt
  fi
fi; done
grep -v "^[0-9]* |" /tmp/claude-0/next.txt | head -12
