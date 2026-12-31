#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p cache tables
sh lab/check.sh >lean-test.log
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 102
if grep -Eq 'warning:|error:|sorryAx|nativeDecide' lean-test.log;then exit 1;fi
sh lab/build.sh
step(){
 file="$1"
 shift
 echo "+ $file $*"
 python3 "lab/$file.py" "$@"
}
step ledger all
step rerank
step pairs all
step packet all
step limit all
step anchor
step after
if [ "${1:-}" = all ];then
 step discover
 step tail
 step initial
 step fit
 step robust
fi
step verify
step bench
step example
step envelope
step suffix all
step arc all
step cross
step project
step collect
if [ "${1:-}" = all ];then sha256sum -c tables.sha;fi
