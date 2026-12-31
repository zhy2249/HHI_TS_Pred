set -eu
cd "$(dirname "$0")"
D="$PWD";U7="$(dirname "$(dirname "$D")")";B="$(dirname "$(dirname "$U7")")"
P6=$B/atg-tq6/HHI_TS_pred;A7=$P6/runs/atg_tq6_pd;A6=$P6/runs/atg_tq6;V=$B/atg-tq5/HHI_TS_pred/runs/atg_tq5
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=$A7:$A6:$V
export D U7 B P6 A7 A6 V
exec "$@"
