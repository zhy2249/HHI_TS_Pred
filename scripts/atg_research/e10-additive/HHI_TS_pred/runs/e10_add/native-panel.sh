#!/usr/bin/env bash
set -euo pipefail
function encode_sample() {
 local prog=$1
 local cfg=$2
 local dest=tests/${prog}_$cfg
 if test -s "$dest/sha256.txt" && (cd "$dest" && sha256sum -c --quiet sha256.txt);then echo "Already valid $dest"
 else bash native.sh "$prog" "$cfg" > "$prog"/"$cfg".log 2>&1 || { tail -6 "$prog/$cfg.log"|cut -c1-140;return 1; }
 fi
 if test "$cfg" = ra;then python3 seek.py "$prog" > "$prog/seek.log";fi
 sync -f "$dest"
 echo "$dest verified $(date -u)"
}
pids=()
for v in "$@";do
 encode_sample "$v" lb & pids+=($!)
 encode_sample "$v" ra & pids+=($!)
done
err=0
for num in "${pids[@]}";do wait "$num" || err=1;done
exit "$err"
