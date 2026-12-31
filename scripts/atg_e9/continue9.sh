#!/bin/bash
if test -d runs/atg_e9_20261217/retired_411;then echo "Legacy checkpoint runner retired. Use direct9.py only for remaining points.";exit 2;fi
set -euo pipefail
source runs/atg_e9_20261217/env.sh
if systemctl --user list-units --state=active --no-legend 'atg-e9-*' | grep -q .;then
  echo "Other E9 jobs active. Review individually."
  exit 1
fi
source "$t/recover9.sh"
if ! test -s "$r/gates3.csv";then e9_job verify3 "$t/actual3.py" validate bound3;fi
if ! test -s "$r/smoke3/lowdelay_RaceHorsesC_s224_f3_q37/s3_rich/verified.json";then e9_job smoke3 "$t/smoke3.py";fi
sync -f "$r"
