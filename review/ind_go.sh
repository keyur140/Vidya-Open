#!/bin/bash
# run batch N; auto-add translit-flagged words as loanwords (reviewed in decisions), then rerun
N=$1; O=/tmp/claude-0/ind_u$N.txt
python3 ind_do.py $N > $O 2>&1
W=$(grep -o "translit [^~']*~" $O | sed 's/translit //;s/~//' | sort -u | tr '\n' ' ')
if [ -n "$W" ]; then echo "addlw: $W"; (cd ../vidya-open && python3 /home/user/work/review/addlw_gen.py ind $W >/dev/null); python3 ind_do.py $N > $O 2>&1; fi
grep -o "^[0-9]* \['[^]]*\]\|.*rewrites.*\|CHECK FAIL\|batch $N:.*" $O | head
L=$(grep -n "# batch $((N+1))" $O | cut -d: -f1); [ -n "$L" ] && tail -n +$((L)) $O > /tmp/claude-0/ind_next.txt
