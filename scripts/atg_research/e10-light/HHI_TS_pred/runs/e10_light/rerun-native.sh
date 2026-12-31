#!/bin/bash
set -euo pipefail
function test_window(){
 local variant=$1
 local window=$2
 local dd=tests/${variant}_$window
 if test -f "$dd/sha256.txt" && (cd "$dd" && sha256sum -c --quiet sha256.txt);then
  echo "retained $dd"
 else
  bash native.sh "$variant" "$window" > "$variant"/"$window".log 2>&1 || { tail -3 "$variant"/"$window".log |cut -c1-119;return 1; }
 fi
 if test "$window" = ra;then python3 seek.py "$variant" > "$variant"/seek.log;fi
 sync -f "$dd"
 echo "$dd verified $(date -u)"
}
pids=()
for v in g0 g1 g2 g3;do test_window "$v" lb & pids+=($!);done
for v in g0 g1 g2 g3;do test_window "$v" ra & pids+=($!);done
for v in g1 g2 g3;do test_window "$v" probe & pids+=($!);done
err=0
for num in "${pids[@]}";do wait "$num" || err=1;done
exit "$err"
