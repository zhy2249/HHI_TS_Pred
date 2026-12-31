set -eu
for n in 3 1 2 0;do
 while ! test -s "prod$n/pass.json";do sleep 4;done
 echo "$(date -u) prod$n"
 if test "$n" != 0;then python3 observer.py "prod$n";fi
 python3 native.py "prod$n" RA,LB 1
done
