#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p cache tables
sh lab/check.sh >lean-test.log
if grep -E 'sorryAx|error:|warning:|nativeDecide' lean-test.log;then exit 1;fi
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 89
sh lab/build.sh
step(){
 name="$1";shift
 echo "+ $name"
 python3 "lab/$name.py" "$@"
}
step cells
step axes
step joint generate
step marks generate
if [ "${1:-}" = all ];then
 step pilot
 step layers
 step risk
 step selection
 step policy
 step controls
fi
step evaluate
step verify_model
step packets
step cost
if [ "${1:-}" = all ];then
 step sidefit
 step visible
 step transfer
fi
step report
if [ "${2:-}" = kernel ];then step kernel;fi
