set -eu
while ! test -s freeze.json; do sleep 1;done
python3 recode.py build A-1 B-1 A-2 B-2 A-3 B-3 AB-1 AB-2 AB-3 Z-1 Z-2 Z-3 > trained-build.log 2>&1 || { tail -14 trained-build.log;exit 1; }
python3 recode.py test A-1 B-1 A-2 B-2 A-3 B-3 AB-1 AB-2 AB-3 Z-1 Z-2 Z-3 > trained-test.log 2>&1 || { tail -14 trained-test.log;exit 1; }
tail -2 trained-test.log
