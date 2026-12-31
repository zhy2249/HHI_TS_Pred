#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p tables cache
sh lab/check.sh > lean-test.log
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 82
if grep -E 'warning:|error:|sorryAx|nativeDecide' lean-test.log;then exit 1;fi
(cd lab;sha256sum -c ../release.sha)
sh lab/build.sh
step(){
 file="$1";shift
 echo "+ $file $*"
 python3 "lab/$file.py" "$@"
}
step endpoints final
step orbit
step wide
step selector
step menu
step ledger
step exhaustive
step grade
step small
step reprice
step risk
step verify
step summary
if [ "${1:-}" = all ];then
 step phase
 step testlift
 step hide
 step bound
 step split
 step fields
 step relay
 step stream
 step grade mini
 sha256sum --check tables.sha
fi
