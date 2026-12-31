#!/bin/sh
# No HHI software, picture input, stream I/O or server jobs.
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
sh lab/check.sh >lean-test.log
if grep 'sorryAx\|error:\|nativeDecide' lean-test.log;then exit 1;fi
test "$(grep -Ec 'depends on axioms|does not depend' lean-test.log)" -eq 58
sh lab/build.sh
for f in base prices report rivals provenance p8 budget cross guards gscore wide free aggregate independently validate;do
 echo "$f"
 python3 "lab/$f.py"
done
if [ "${1:-}" = all ]; then
 for f in discover zones expand term route end design screen;do echo "$f";python3 "lab/$f.py"; done
fi
