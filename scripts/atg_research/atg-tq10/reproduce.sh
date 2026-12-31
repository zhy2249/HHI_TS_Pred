#!/bin/sh
# Standalone analysis. No encoder, decoder, video, reference software or stream input.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
sh lab/check.sh > lean-test.log
if grep -E 'sorryAx|error:|nativeDecide|warning:' lean-test.log; then exit 1;fi
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 62
sh lab/build.sh
run_studies(){
 for name in "$@";do echo "+ $name";python3 "lab/$name.py";done
}
if [ "${1:-}" = all ];then
 run_studies packets longpack price pilot bound branch paid family pool atoms
fi
run_studies design choose exits validate pathcheck decide
if [ "${1:-}" = all ];then
 run_studies limits dual certificate primal verifybound more metrics tests
fi
