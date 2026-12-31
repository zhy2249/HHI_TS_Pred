set -eu
ulimit -c 0
while [ ! -s tables/rounds.csv ]; do
  if grep -Eq "Traceback|Killed|Aborted" log/clock;then exit 1;fi
  sleep 4
done
date -u
python3 lab/merge.py build test pack >log/eq 2>&1 || { tail -c 500 log/eq;exit 2; }
date -u
python3 lab/packages.py capture >log/col 2>&1||{ tail -c 500 log/col;exit 3; }
date -u
