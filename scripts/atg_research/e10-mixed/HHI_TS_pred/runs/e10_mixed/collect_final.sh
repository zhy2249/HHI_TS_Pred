set -eu
python3 ranked.py > ranked_final.log 2>&1
test "$(tail -1 ranked_final.log)" = 39
python3 - <<'PY'
from variants import *
for m in (1,3):
 run(m,'smooth','full',24,24)
 run(m,'base','full',-1,24)
 run(m,'dist','full',6,16)
PY
