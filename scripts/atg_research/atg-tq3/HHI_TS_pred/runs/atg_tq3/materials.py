from measured import *
import shutil,zipfile
base=R/'materials'
code=base/'experiment'
for f in [base,code,base/'math']:f.mkdir(exist_ok=True)
def copy(p,dest):
 dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(p,dest)
for k in ['NOTES.md','recheck.py']:copy(R/k,base/k)
copy(W/'docs/external_inputs/TQ3.md',base/'TQ3.md')
for src,dst in [(W/'docs/experiments/atg_tq3','docs'),(W/'docs/experiments/results/atg_tq3','results')]:
 for f in src.glob('*'):
    s=f.read_text().replace('../../external_inputs/TQ3.md','../TQ3.md').replace('../results/atg_tq3/','../results/').replace('../../atg_tq3/','../docs/')
    s=re.sub(r'\[([^]]+)\]\(\.\./atg_tq[^)]*\)',r'\1（历史档案）',s)
    out=base/dst/f.name;out.parent.mkdir(exist_ok=True)
    out.write_text(s)
for k in keys:
 p=base/'detail'/k
 for src,dst in [(R/'price'/k/'ctus.csv','current.csv'),(R/'inter'/k/'ctus.csv','candidate.csv'),(R/'shadow'/k/'shadow.csv','shadow.csv'),(R/'search'/k/'costs.csv','pool.csv'),(R/'paths'/k/'costs.csv','directions.csv'),(R/'price'/k/'prices.csv','prices.csv')]:copy(src,p/dst)
for a in read(R/'cross.csv'):
 k=a['case'];copy(R/'cross'/k/'dual.csv',base/'detail'/k/'dual.csv')
for f in ['Margin.lean','grids.csv','proof.log','bounds.csv']:copy(R/f,base/'math'/f)
s=(R/'separation.py').read_text()
from separation import weights
s='''import csv
from pathlib import Path
R=Path(__file__).resolve().parent
def save(p,a):
 with p.open('w',newline='')as f:
    wr=csv.DictWriter(f,a[0].keys(),lineterminator='\\n');wr.writeheader();wr.writerows(a)
import numpy as np,math,itertools
weights='''+repr(weights)+'\n'+s[s.index('assert len(weights)'):]
(base/'math/separation.py').write_text(s)
for f in 'ref.py observe.py price_run.py tariff.h blocks.py region.h measured.py rays.py offers.py paths.py probe.py sample.h collect.h basis_table.h trig.py shadow.py CostShadow.h CellRecovery.h impact.py decision.py r2.py inter.py verify_build.py verify_cross.py selection.py balance.py runtime.py audit.py field.py atoms.py shell.py release.py finish.py render.py'.split():copy(R/f,code/f)
(base/'provenance.txt').write_text('anchor source tree 6d0082bf83a83b4e286d80cffacb7cd1a6adaa93\narchive SHA-256 e2fdb49ae52aca75b1f9973ef2ff2758db78ad2bc65959243887a55dd9986f36\nworkspace '+str(W)+'\nE11 '+str(E)+'\nTQ2 '+str(D1.parent)+'\nTQ3 '+str(R)+'\n'+''.join(sha(x)+'  '+x.name+'\n'for x in sorted(W.parent.glob('TQ3-R2-*zip'))if 'materials'not in x.name))
(base/'SHA256SUMS').write_text(''.join(sha(p)+'  '+p.relative_to(base).as_posix()+'\n'for p in sorted(base.rglob('*'))if p.is_file()and p.name!='SHA256SUMS'))
dest=W.parent/'TQ3-R2-materials.zip'
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED)as z:
 for p in sorted(base.rglob('*')):
    if p.is_file():z.write(p,'TQ3/'+p.relative_to(base).as_posix())
with zipfile.ZipFile(dest)as z:
 assert z.testzip()==None
 d=R/'materials-test'/sha(dest)[:12];z.extractall(d)
subprocess.run(['python3','recheck.py'],cwd=d/'TQ3',check=True)
out=subprocess.run(['python3','separation.py'],cwd=d/'TQ3/math',stdout=subprocess.PIPE,check=True)
assert out.stdout==(R/'proof.log').read_bytes()
print(sha(dest))
