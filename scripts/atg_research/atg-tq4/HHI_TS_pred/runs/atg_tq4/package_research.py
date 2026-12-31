from results import *
from zipfile import ZipFile,ZIP_DEFLATED
import shutil
stage=R/'study'
def put(src,sub):
 dest=stage/sub;dest.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(src,dest)
for n in ('verify.py','verify_math.py','Envelope.lean','certificate.npz','proof.log','M_README.md'):
 put(R/n,n if n!='M_README.md'else'README.md')
put(W/'docs/external_inputs/TQ4.md','TQ4.md')
for folder,name in [('atg_tq4','docs'),('results/atg_tq4','results')]:
 for f in (W/'docs/experiments'/folder).iterdir():
    dest=stage/name/f.name;dest.parent.mkdir(exist_ok=True,parents=True)
    t=f.read_text().replace('../../external_inputs/TQ4.md','../TQ4.md').replace('../results/atg_tq4/','../results/').replace('../../atg_tq4/','../docs/')
    t=re.sub(r'\[([^]]+)\]\(\.\./atg_tq[^)]*\)',r'\1（前期研究档案）',t)
    dest.write_text(t)
for l,k in cases:
 old,now=paths(l,k)
 for q,z in [(old,'Current'),(now,l)]:put(q/'ctus.csv',f'detail/{k}/{z}.csv')
 put(now/'mode.csv',f'detail/{k}/{l}_mode.csv')
for k in keys:
 for f in ['selection.csv','tq4-u1.plan']:put(R/'plans'/k/f,'plans/'+k+'/'+f)
 put(R/'shadow2'/k/'local.csv','control/'+k+'/local.csv')
for f in '''ref.py blocks.py observe.py tariff.h price_run.py pilot.py probe.py collect.h pilot_collect.h lattice.h sample.h pilot_sample.h gate.py wide.py wide.h wide_sample.h values.py points.h pointlog.py profile.py screen.py pitch.py tilt.h tilt_sample.h replica.py pack.h arc.py orbit.h orbit_measure.h ShadowInput.h OrbitInput.h shadow.py orb_eval.py local.py angular.py menu.py partition.py forest.py program.py risk.py'''.split():
 put(R/f,'lab/'+f)
(stage/'DELIVERIES.sha256').write_text(''.join(sha(q)+'  '+q.name+'\n'for q in sorted(W.parent.glob('TQ4-*zip')) if 'materials'not in q.name)+sha(W.parent/'TQ4.pdf')+'  TQ4.pdf\n')
(stage/'SHA256SUMS').write_text(''.join(sha(q)+'  '+q.relative_to(stage).as_posix()+'\n' for q in sorted(stage.rglob('*'))if q.is_file()and q.name!='SHA256SUMS'))
dest=W.parent/'TQ4-materials.zip'
with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=5)as z:
 for q in sorted(stage.rglob('*')):
    if q.is_file():z.write(q,'TQ4/'+q.relative_to(stage).as_posix())
with ZipFile(dest)as z:
    assert z.testzip()is None
    a=R/'tested'/sha(dest)[:14]
    z.extractall(a)
    wd=a/'TQ4'
    subprocess.run(['python3','verify.py'],cwd=wd,check=True)
    t=subprocess.run(['python3','verify_math.py'],cwd=wd,stdout=subprocess.PIPE,check=True)
    assert t.stdout==(R/'proof.log').read_bytes()
    subprocess.run(['lean','+leanprover/lean4:v4.36.0','Envelope.lean'],cwd=wd,check=True)
print(dest.name,sha(dest),flush=True)
