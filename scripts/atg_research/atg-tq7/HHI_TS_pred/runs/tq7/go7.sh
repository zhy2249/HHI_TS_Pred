set -eu
cd "$(dirname "$0")"
. ./ck7.sh
python3 upkeep.py
log=continued-$(date -u +%H%M%S).log
printf '%s\n' "$log" > active7
exec bash task7.sh python3 stable7.py "$@" >"$log" 2>&1
