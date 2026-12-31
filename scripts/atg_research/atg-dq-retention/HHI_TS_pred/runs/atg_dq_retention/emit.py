from amounts import *
import shutil,zipfile
root=R/'materials';dc=W/'docs/experiments/atg_dq_retention';d=W/'docs/experiments/results/atg_dq_retention'
def add(source,dest):
 target=root/dest;target.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(source,target)
for file in 'attribution groups means structure topology budget volume practical control origin bridge shift polarity terminal_mapping'.split():shutil.copy2(R/(file+'.csv'),d)
inp=[]
for k in keys+hold:
 f=R/('m1'if k in keys else'validation')/k
 for q in ['prices.npz','audit.csv','winner.csv']:add(f/q,'detail/'+k+'/'+q)
 if k in hold:
    q=R/'control2'/k
    for s in ['pol.npz','pol.csv','cube.npz']:add(q/s,'detail/'+k+'/'+s)
    assert sha(q/'visits.csv')==sha(f/'visits.csv') and sha(q/'paths.csv')==sha(f/'paths.csv')
    assert sha(q/'trial.bin')==sha(f/'trial.bin')==cat[k]['sha256']and sha(q/'rec.yuv')==sha(f/'rec.yuv')
    p,rec=info(k);c=rec['title'];raw=rec['source'];start=rec['start']
 else:
    c=cat[k]['title'];start=cat[k]['start'];raw=jsonfile(E/'local'/k/'record.json')['raw']
 rec=jsonfile(f/'receipt.json')
 assert rec['hash']==cat[k]['sha256']
 inp.append(dict(case=k,title=c,start=start,frames=3,qp=k[-2:],totalBits=cat[k]['bits'],sourceTree='6d0082bf83a83b4e286d80cffacb7cd1a6adaa93',cfg=sha(W/'cfg/encoder_lowdelay_nx2High.cfg'),sequence=sha(W/'cfg/per-sequence'/(c+'.cfg')),raw=raw,stream=rec['hash'],reconstruction=rec['recon']))
save(d/'inputs.csv',inp)
for p in d.glob('*.csv'):add(p,'results/'+p.name)
for p in ['Merge.lean','verify.py']:add(R/p,p)
add(R/'notes.md','README.md')
for f in 'ref.py observe.py blocks.py price_run.py catalog.h anchors.py instrument.py object.py DQTrace.h ledger.inc Measure.h charge.py hold.py Twin.h MeasureTwin.h pair.inc exchange.py Exchange.h MeasureExchange.h digest.py assess.py amounts.py summary.py practical.py certificate.py bridge.py shift.py polarity.py mapping.py'.split():add(R/f,'lab/'+f)
for p in [*dc.glob('*.md'),d/'README.md']:
    out=root/('results' if p.parent==d else 'report')/p.name;out.parent.mkdir(parents=True,exist_ok=True)
    content=p.read_text().replace('../results/atg_dq_retention/','../results/').replace('../../atg_dq_retention/','../report/').replace('[TQ4 第十节](../atg_tq4/10_value.md)','TQ4 第十节（前期报告）')
    out.write_text(content)
(root/'SHA256SUMS').write_text(''.join(sha(q)+'  '+q.relative_to(root).as_posix()+'\n'for q in sorted(root.rglob('*'))if q.is_file()and q.name!='SHA256SUMS'))
zfile=W.parent/'DQ-retention-materials.zip'
with zipfile.ZipFile(zfile,'w',zipfile.ZIP_DEFLATED,compresslevel=4)as z:
 for p in sorted(root.rglob('*')):
    if p.is_file():z.write(p,'DQ/'+p.relative_to(root).as_posix())
with zipfile.ZipFile(zfile) as z:
 assert z.testzip()is None
 p=R/'verify'/sha(zfile)[:12];z.extractall(p)
 subprocess.run(['python3','verify.py'],cwd=p/'DQ',check=True)
 subprocess.run(['lean','+leanprover/lean4:v4.36.0','Merge.lean'],cwd=p/'DQ',check=True)
print(sha(zfile))
