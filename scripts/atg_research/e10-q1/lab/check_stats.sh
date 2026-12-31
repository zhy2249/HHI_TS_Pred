set -eu
until grep -q ' 2 310 ' logs/bench;do
 if grep -q Traceback logs/bench;then exit 1;fi
 sleep 2
done
sha256sum tables/access.csv tables/family_by_case.csv tables/totals.csv tables/detail.csv > work/stats.SHA256
nice -n 19 taskset -c 2 python3 -B lab/counts.py
sha256sum -c work/stats.SHA256
nice -n 19 taskset -c 2 python3 -B lab/metrics.py > logs/metrics_full
