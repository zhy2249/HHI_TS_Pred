set -eu
for n in $(seq 1 100);do
  if test -s encode_summary.csv;then exec bash task7.sh python3 repeat7.py run;fi
  sleep 3
done
exit 2
