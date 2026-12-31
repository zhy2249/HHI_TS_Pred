set -eu
ulimit -c 0
cd "$(dirname "$0")"/..
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
fit_model(){
 src=$1; mix=$2; tier=$3
 /usr/bin/time -v work/fit "${src}${tier}" "$src" "$tier" 6 "$mix" 205000 5 0 0 20 14417 >"logs/${src}${tier}" 2>&1
}
for a in 1 2 0;do
 fit_model pure 0 "$a" & y=$!
 fit_model soft 0.2 "$a" & x=$!
 fit_model hard 1 "$a" & z=$!
 wait "$x";wait "$y";wait "$z";date
done
