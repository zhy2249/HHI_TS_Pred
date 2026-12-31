set -eu
while :; do
  python3 collect_all.py >>fitcollect.log 2>&1
  if test "$(tail -1 fitcollect.log)" = "35";then break;fi
  sleep 35
done
python3 listsets.py strict
