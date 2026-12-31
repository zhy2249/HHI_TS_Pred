#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p model cache tables
if [ "${1:-}" != number ]; then
 sh lab/check.sh >lean-test.log
 if grep -Eq 'warning:|error:|sorryAx|nativeDecide' lean-test.log;then exit 1;fi
 diff -u lean.log lean-test.log
fi
sh lab/build.sh
for f in identity pricing decision train measures compare recover synthesis variants frame graph codebook capacity prune conditional joint finalize stress screen verify;do
 echo + "$f"
 python3 lab/"$f".py
done
(cd lab && sha256sum -c ../frozen.sha)
sha256sum -c tables.sha
