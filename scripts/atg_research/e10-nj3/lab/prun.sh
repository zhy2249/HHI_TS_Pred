set -euo pipefail
ulimit -c 0
for i in $(seq 1 60);do
 if grep -q 'all checked' log/native;then
   date -u;python3 lab/clock.py;date -u
   exit 0
 fi
 if grep -q 'Traceback' log/native;then exit 1;fi
 sleep 3
done
exit 2
