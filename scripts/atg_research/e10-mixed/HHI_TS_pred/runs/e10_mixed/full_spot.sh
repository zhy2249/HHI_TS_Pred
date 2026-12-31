set -eu
v="$1"
while ! test -s "prod$v/pass.json";do sleep 4;done
while ! test -s "pilot/RA/prod$v/ok.json";do sleep 4;done
python3 native.py "prod$v" "$2" 1
