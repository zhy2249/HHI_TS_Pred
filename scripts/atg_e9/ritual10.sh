#!/bin/bash
set -euo pipefail
source runs/atg_e9_20261217/env.sh
exec 7>"$r/ritual.lock"
flock -n 7
for q in 22 27 32 37;do test -s "$r/fresh/lowdelay_RitualDance_s256_f8_q$q/ok.json";done
python3 - <<'PY'
from foundation import *
for i in [22,27,32,37]:
    key=f'lowdelay_RitualDance_s256_f8_q{i}'
    p=r/'fresh'/key
    proof=json.loads((p/'ok.json').read_text())
    assert proof['rec']==sha(p/'rec.yuv')==sha(p/'verify.yuv')
    assert proof['sha']==sha(p/'stream.bin')and proof['log']==sha(p/'encode.log')
    assert len(proof['md5'])==8
    assert proof['job']['encoder']==sha(src/'EncoderApp')and proof['job']['decoder']==sha(src/'DecoderApp')
    assert proof['job']['cfg']==sha(w/'cfg/encoder_lowdelay_nx2High.cfg')and proof['job']['seq']==sha(w/'cfg/per-sequence/RitualDance.cfg')
    print('verified input',key,proof['sha'])
PY
if ! test -s "$r/actual_freshB/S2-lite_validation.csv";then python3 -u "$t/fresh_read.py" freshB;sync -f "$r";fi
if ! test -s "$r/report1/freshB_means.csv";then python3 -u "$t/stage_data.py" freshB;sync -f "$r";fi
if ! test -s "$r/btest3/means.csv";then python3 -u "$t/actual3.py" prepare btest3;fi
if ! test -s "$r/btest3/s3_rich_verified.csv";then python3 -u "$t/actual3.py" validate btest3;fi
python3 -u "$t/data3.py" b8
if ! test -s "$r/btest8/means.csv";then python3 -u "$t/actual8.py" prepare btest8;fi
if ! test -s "$r/btest8/s8_leaf_verified.csv";then python3 -u "$t/actual8.py" decode btest8;fi
python3 -u "$t/data8.py" b8
if ! test -s "$r/btest9/means.csv";then python3 -u "$t/actual9b.py" prepare btest9;fi
if ! test -s "$r/btest9/s9_node64_verified.csv";then python3 -u "$t/actual9b.py" decode btest9;fi
python3 -u "$t/data9.py" b8
sync -f "$r"
if ! test -s "$r/btest10/means.csv";then python3 -u "$t/actual10.py" prepare btest10;fi
if ! test -s "$r/btest10/s10_metadata_verified.csv";then python3 -u "$t/actual10.py" decode btest10;fi
python3 -u "$t/data10.py" b8
sync -f "$r"
echo "complete independent B8 S10"
