set -eu
for i in {1..200};do
 if test -s pilot/fullRA/prod1/ok.json && test -s pilot/fullLB/prod3/ok.json;then break; fi
 sleep 5
done
python3 acceptance.py fullcheck
sleep 10
python3 measure.py run >clock.log 2>&1
tail -9 clock.log
