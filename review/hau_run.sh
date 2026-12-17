#!/bin/bash
# run batch N (twice if loanwords get added); print result lines; print next batch only if applied
N=$1; cd /home/user/work/review
bash hau_go.sh $N > /tmp/claude-0/hau_g$N.txt 2>&1
if grep -q "CHECK FAIL" /tmp/claude-0/hau_u$N.txt; then bash hau_go.sh $N > /tmp/claude-0/hau_g$N.txt 2>&1; fi
cat /tmp/claude-0/hau_g$N.txt | cut -c1-400
if grep -q "batch $N: " /tmp/claude-0/hau_u$N.txt; then cat /tmp/claude-0/hau_next.txt; else echo NOT APPLIED; fi
