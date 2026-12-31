from data import *
from zipfile import ZipFile,ZIP_DEFLATED
import tempfile
project=here.parents[1];output=project.parent
docs=project/'docs/experiments/atg_tq6_pd'
t=here/'materials'
def build():
 for sub in ['data','math','report']:(t/sub).mkdir(exist_ok=True)
 for p in docs.glob('[0-9]*.md'):shutil.copy(p,t/'report')
 for name in ('dq.cpp',):shutil.copy(here/name,t/'math')
 for name in ['plan.md','proxy.md','angle_plan.md','refinement.md','sign_plan.md','first_plan.md','charge_plan.md','implicit_plan.md','dqplan.md','gate_plan.md']:shutil.copy(here/name,t/'math')
 for name in ('catalog scope ra_scope population audit grid basis sign_cv sign_group sign_frame cost ra_cost circle circle_fit circle_frame packet bounds prior prior_tables implicit direction_cv dq dq_frames matched_summary matched_frame readout syndrome gate_frames unit_costs examples stability detail_frames quant qweights').split():shutil.copy(here/(name+'.csv'),t/'data')
 shutil.copy(here/'witness.json',t/'data')
 files=sorted(f for f in t.glob('**/*')if f.is_file() and f.name!='SHA256SUMS')
 for f in files:assert not any(w in f.read_text()for w in ['/home/zhy','/mnt/','/tmp/'])
 (t/'SHA256SUMS').write_text(''.join(sha(p)+'  '+str(p.relative_to(t))+'\n' for p in files))
 dest=output/'TQ6-PD-materials.zip'
 with ZipFile(dest,'w',ZIP_DEFLATED,compresslevel=9)as z:
    for p in files+[t/'SHA256SUMS']:z.write(p,'TQ6-PD/'+str(p.relative_to(t)))
 with tempfile.TemporaryDirectory(dir=here)as d:
    with ZipFile(dest)as z:
        assert z.testzip()==None;z.extractall(d)
    subprocess.run([sys.executable,'-I','verify.py'],cwd=P(d)/'TQ6-PD',check=True)
 print(dest.name,sha(dest),dest.stat().st_size)
if __name__=='__main__':build()
