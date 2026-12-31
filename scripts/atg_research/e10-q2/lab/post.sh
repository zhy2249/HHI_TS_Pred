set -eu
ulimit -c 0
cd "$(dirname "$0")"/..
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
until test -s tables/cpu.csv;do
 if grep -q Traceback logs/bench;then exit 1;fi
 sleep 4
done
date -Is
python3 -B lab/timing.py >logs/timing 2>&1|| { tail -c 640 logs/timing;exit 1; }
sync -f .
python3 -B lab/kit.py package
sync -f .
python3 -B lab/kit.py build macro
sync -f .
date -Is
