#!/bin/bash
# run batch N (twice if loanwords get added); print result lines; print next batch only if applied
N=$1; cd /home/user/work/review
bash fra_go.sh $N > /tmp/claude-0/g$N.txt 2>&1
if grep -q "CHECK FAIL" /tmp/claude-0/u$N.txt; then bash fra_go.sh $N > /tmp/claude-0/g$N.txt 2>&1; fi
cat /tmp/claude-0/g$N.txt | cut -c1-400
if grep -q "batch $N: " /tmp/claude-0/u$N.txt; then cat /tmp/claude-0/next.txt; else echo NOT APPLIED; fi
