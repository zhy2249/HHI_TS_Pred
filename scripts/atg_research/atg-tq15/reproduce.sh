#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
mkdir -p cache tables
sh lab/check.sh >lean-test.log
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 55
if grep -Eq 'warning:|error:|sorryAx|nativeDecide' lean-test.log;then exit 1;fi
(cd lab && sha256sum -c ../freeze.sha)
sh lab/build.sh
step(){
 file="$1"
 shift
 echo "+ $file $*"
 python3 "lab/$file.py" "$@"
}
step near all
step balance
step grade
step paired
if [ "${1:-}" = all ];then
 step direction all
 step square
 step harmonics
 step rectangles
 step carrier
 step screening
 step gram
fi
step plane
step paid
step integer
step nominal
step flip
step limits
step verify
if [ "${1:-}" = all ];then sha256sum -c tables.sha;fi
