#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
mkdir -p cache tables
(cd lab && sha256sum --check ../fixed.sha)
sh lab/check.sh >lean-test.log
if grep -E 'sorryAx|error:|warning:|nativeDecide' lean-test.log; then exit 1;fi
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 83
sh lab/build.sh
step(){
  name="$1"
  shift
  echo "+ $name"
  python3 "lab/$name.py" "$@"
}
step exposure
step tails frozen
step parity frozen
step long
step core
step design all
if [ "${1:-}" = all ];then
  step pilot
  step flow screen
  step bench
  step dev
  step gates
  step proxy
  step hybrid
fi
step frozen
step crosscheck
step certify
step report
step bridge
step fallback
if [ -f tables.sha ] && [ "${1:-}" = all ]; then sha256sum --check tables.sha; fi
