#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p tables cache
sh lab/compile.sh
sh prototype/check.sh
step(){
 f="$1"
 shift
 echo "+ $f $*"
 python3 "lab/$f.py" "$@"
}
for k in identity census short upper partial engine front objective coupled partition reader;do step "$k";done
(cd lab && sha256sum -c ../freeze.sha)
step engine test
for k in score envelope repair adaptive gated limit verify account;do step "$k";done
sha256sum -c tables.sha
if [ "${1:-}" != numeric ];then
 sh lab/check.sh >lean-test.log
 if grep -Eq 'warning:|error:|sorryAx|nativeDecide' lean-test.log;then exit 1;fi
 diff -u lean.log lean-test.log
fi
