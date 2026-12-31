set -eu
ulimit -c 0
cd "$(dirname "$0")"/..
export PYTHONDONTWRITEBYTECODE=1 GIT_OPTIONAL_LOCKS=0 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python3 -B lab/checkpoint.py
sync -f .
if ! test -s tables/native.csv; then
 python3 -B lab/native.py >logs/native3 2>&1||{ tail -c 716 logs/native3;exit 1; }
fi
sync -f .
python3 -B lab/bench.py >logs/bench 2>&1||{ tail -c 724 logs/bench;exit 1; }
sync -f .
tail -3 logs/bench
