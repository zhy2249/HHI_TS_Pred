set -eu
ulimit -c 0
sync -f .
until test -s tables/points.csv && test -s tables/activity.csv;do
 if grep -q Traceback logs/price2;then exit 1;fi
 sleep 2
done
python3 -B lab/native.py >logs/native2 2>&1 || { tail -c 578 logs/native2;exit 1; }
sync -f .
python3 -B lab/bench.py >logs/bench 2>&1 || { tail -c 570 logs/bench;exit 1; }
sync -f .
tail -2 logs/bench
