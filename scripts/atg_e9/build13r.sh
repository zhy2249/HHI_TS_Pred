#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/lock13"
flock -n 7
test -s "$r/freeze13.json"
python3 "$t/freeze.py" S13R1
if [ -d build/vscode-r ];then
 d="$r/incomplete13/$(cut -c1-8 /proc/sys/kernel/random/boot_id)"
 find build/vscode-r -name '*.o' -type f | while read -r g;do
   if ! readelf -WS "$g" 2>/dev/null|grep -E 'SYMTAB' >/dev/null;then
     mkdir -p "$d/$(dirname "$g")";mv "$g" "$d/$g"
   fi
 done
fi
make -j
python3 "$t/freeze.py" S13R1 bins
sync -f "$r"
date -u
