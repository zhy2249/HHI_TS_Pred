#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
export CMAKE_BUILD_PARALLEL_LEVEL=3
bash lab/bld.sh off 0 3
for name in off D0 B0;do
 make -C compile/"$name"/build -j3 >"logs/$name.full" 2>&1 || { grep -E 'error:|Error ' "logs/$name.full"|head -9;exit 1; }
 ls compile/"$name"/bin/release/
done
cd lab
python3 smoke.py off AI 27 a >../logs/off.smo 2>&1
python3 - <<'PY'
from runner import *
for name in ['stream.bin']:
 assert sha(root/'smoke/Current/AI27_a'/name)==sha(root/'smoke/off/AI27_a'/name)
assert load(root/'smoke/Current/AI27_a/ok.json')['recon']==load(root/'smoke/off/AI27_a/ok.json')['recon']
print('OFF equals Current')
PY
python3 check.py off >../logs/off.check 2>&1
