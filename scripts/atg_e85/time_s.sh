#!/bin/bash
# Isolate S in its own CP2 executable. Use the same executable for H as a control.
set -euo pipefail
t=$(cd "$(dirname "$0")" && pwd)
s=$1
out=$2
python3 - "$s" "$out/selected" <<'PY'
from pathlib import Path
import json,sys,os
s,d=map(lambda x:Path(x).resolve(),sys.argv[1:])
d.mkdir(exist_ok=False,parents=True)
cases=[]
for x in json.loads((s/'cases.json').read_text()):
    if x['scope']=='main':
        cases.append(x)
    elif x['case'] in ('LB_RaceHorsesC_s32_f32_q22','LB_FourPeople_s96_f32_q27'):
        x['scope']='complex'
        cases.append(x)
    else:continue
    os.symlink(s/x['case'],d/x['case'])
(d/'cases.json').write_text(json.dumps(cases,indent=2)+'\n')
PY
for scope in main complex;do
  taskset -c "$6" python3 "$t/time85.py" run "$out/selected" "$out/$scope" "$scope" 4 \
    "Current:0:$3" "F2:5:$4" "H_in_CP2:8:$5" "E85-S:9:$5"
  python3 "$t/summary.py" "$out/$scope" "$out/$scope"
  sync -f "$out/$scope"
done
