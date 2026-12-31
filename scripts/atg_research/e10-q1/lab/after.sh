set -eu
ulimit -c 0
until test -s tables/cpu.csv;do
 if grep -qE 'Traceback|Killed|Aborted' logs/bench; then echo 'Review incomplete bench';exit 1;fi
 sleep 3
done
date
python3 -B lab/cost.py
python3 -B lab/kit.py package
python3 -B lab/kit.py build
python3 -B lab/kit.py macro
date
