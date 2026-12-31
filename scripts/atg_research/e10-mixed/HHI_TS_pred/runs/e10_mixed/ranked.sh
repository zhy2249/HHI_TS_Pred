set -eu
while :;do
 python3 ranked.py >> ranked.log 2>&1
 if test "$(tail -1 ranked.log)" = 42;then break;fi
 sleep 30
done
