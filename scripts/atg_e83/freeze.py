"""Freeze before opening the disjoint C/E validation streams."""
from pathlib import Path
import sys,json,hashlib
t=Path(__file__).resolve().parent
r=Path(sys.argv[1])
f=r/'frozen.json'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
s=json.loads((t/'cohort.json').read_text())
m=dict(matrix=s,profiles={'5':['2_plainwide',0xe831],'6':['2_sparse83',0xe832]},
     formulas={x.name:sha(x) for x in [t/'plainwide.tbl',t/'sparse83.tbl',t/'extra.txt',t/'cal.hpp',t/'develop.txt',t/'extra-dev.txt',t/'deploy.py',Path('source/Lib/CommonLib/Atg83.h')]},
     stages=['fit','dev','extra-dev','new','transfer'])
if f.exists():assert m==json.loads(f.read_text())
else:f.write_text(json.dumps(m,indent=2)+'\n')
(r/'main.txt').write_text(''.join(f'new lowdelay_{name}_s{start}_f3_q{q} 3\n' for name,start in s['main'] for q in s['qp']))
(r/'history.txt').write_text(''.join(f'archive LB_{name}_s{start}_f32_q{q} 32\n' for name,start in [('FourPeople',96),('RaceHorsesC',32)] for q in (22,27,32,37)))
print(sha(f))
