#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/lock16"
flock -n 7
test -s "$r/freeze16.json"
python3 "$t/freeze.py" S16
if [ -d build/vscode-r ];then
 d="$r/incomplete16/$(cut -c1-8 /proc/sys/kernel/random/boot_id)"
 find build/vscode-r -name '*.o' -type f | while read -r g;do
   if ! readelf -WS "$g" 2>/dev/null|grep -E 'SYMTAB' >/dev/null;then
     mkdir -p "$d/$(dirname "$g")";mv "$g" "$d/$g"
   fi
 done
fi
sync -f "$r"
make -j
python3 "$t/freeze.py" S16 bins
sync -f "$r"
date -u
