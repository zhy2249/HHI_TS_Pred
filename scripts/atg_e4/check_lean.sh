#!/usr/bin/env bash
set -euo pipefail
src=$(cd "$(dirname "$0")" && pwd)
cd "${E4_LEAN_PROJECT:-$src/lean}"
lake env lean --version
log=$(mktemp)
trap 'rm -f "$log"' EXIT
lake env lean -DwarningAsError=true "$src/Projection.lean" | tee "$log"
if grep -q 'sorryAx' "$log"; then exit 1; fi
python3 - "$src/Projection.lean" "$log" <<'PYTHON'
import re,sys
from pathlib import Path
terms=re.findall(r"^theorem (\w+)",Path(sys.argv[1]).read_text(),re.M)
report=Path(sys.argv[2]).read_text()
for name in terms:
    line=next((x for x in report.splitlines() if x.startswith("'E4."+name+"' ")),None)
    if not line:raise ValueError('missing theorem report '+name)
    if 'does not depend on any axioms' not in line:
        axioms=set(line.split('[')[-1].split(']')[0].split(', '))
        if axioms-{'propext','Classical.choice','Quot.sound'}:raise ValueError(line)
print(len(terms),'kernel declarations checked')
PYTHON
