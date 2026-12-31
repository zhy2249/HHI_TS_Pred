#!/bin/bash
set -eu
python3 - <<'PY'
from pathlib import Path as P
for v in ['g0','g1','g2']:
 bad=[]
 for f in P(v,'build').rglob('*.o'):
  b=f.read_bytes()
  if len(b)<64 or not b.startswith(b'\x7fELF') or b[-64:]==b'\0'*64 or int.from_bytes(b[40:48],'little')+int.from_bytes(b[60:62],'little')*64!=len(b):bad.append(f)
 for f in bad:
  assert 'AnalyserLib.dir' in str(f)
  dest=P('interrupted')/f
  dest.parent.mkdir(parents=True,exist_ok=True)
  f.rename(dest)
 print(v,len(bad),'partial objects isolated')
PY
for v in g0 g1 g2;do cmake --build "$v/build" -j1 > "$v"/all2.log 2>&1 &done
wait
for v in g0 g1 g2;do tail -1 "$v"/all2.log;test -x "$v/bin/release/DecoderAnalyserApp";done
sha256sum -c ids-resume.sha
sync -f .
