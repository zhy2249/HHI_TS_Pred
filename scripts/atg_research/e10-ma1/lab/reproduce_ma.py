"""Recreate the MA1 source overlay or replay a registered original bitstream. No solver or trace dependency for export."""
from core import *
import argparse
import io
def args():
 a=argparse.ArgumentParser()
 a.add_argument('job',choices=['export','fit','replay'])
 a.add_argument('dst',type=Path,help='new output directory outside the package')
 a.add_argument('--group',type=int,choices=[1,2,3]);a.add_argument('--case')
 a.add_argument('--traces',type=Path,help='directory with <group>/<case>.cmt')
 a.add_argument('--events',type=Path,help='directory with <case>/events.dat')
 a.add_argument('--input-dir',type=Path,help='directory with <case>.bin')
 return a.parse_args()
def export(dst):
 from make_ma import edits
 from config import label
 m=io.BytesIO()
 with zipfile.ZipFile(m,'w') as z:
  for item in rows(meta/'source_index.csv'):
   f=(root/'M1_original' if item['changed']=='1'else proj)/item['file']
   assert sha(f)==item['input_sha']
   z.writestr(item['file'],f.read_bytes())
 m.seek(0)
 overlay=edits(m)
 for item in rows(meta/'source_index.csv'):
  f=item['file'];x=dst/f;x.parent.mkdir(exist_ok=True,parents=True)
  if f in overlay:x.write_bytes(overlay[f])
  else:shutil.copyfile(proj/f,x)
  assert sha(x)==item['output_sha']==sha(proj/f)
 print('Matched all 324 MA1 source files.')
def main():
 if not __debug__:raise ValueError('assertions required')
 opt=args();dst=opt.dst.resolve()
 if root in dst.parents or dst.exists():raise ValueError('select a fresh workspace')
 if opt.job=='export':export(dst);return
 if not opt.traces or not opt.group:raise ValueError('missing --group or --traces')
 g=opt.group
 for s in ['lab','models','metadata','tables','bin','traces/'+str(g),'observations/traces']:(dst/s).mkdir(exist_ok=True,parents=True)
 for f in lab.iterdir():
  if f.is_file()and f.suffix in ('.cpp','.py','.inc','.h','.inl','.cmd'):shutil.copyfile(f,dst/'lab'/f.name)
 shutil.copytree(meta,dst/'metadata',dirs_exist_ok=True)
 for f in tables.glob('trace_*.csv'):shutil.copyfile(f,dst/'tables'/f.name)
 sample=rd(meta/'inputs.json')
 def call(*cmd):subprocess.run([str(t)for t in cmd],cwd=dst/'lab',check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
 def include(k,phase):
  expected=next(q for q in rows(tables/('trace_'+phase+'.csv'))if q['case']==k and int(q['group'])==g)
  path=opt.traces.resolve()/str(g)/(k+'.cmt')
  assert sha(path)==expected['hash']
  z=dst/'traces'/str(g)/(k+'.cmt');z.symlink_to(path);put(z.with_suffix('.json'),expected)
 cc=(lab/'gcc.cmd').read_text().split()
 if opt.job=='fit':
  for k,t in sample.items():
   if t['role']=='fit':include(k,'fit')
  call(sys.executable,'-B','train_edits.py')
  call(*cc,'fit_ma.cpp','Trace.cpp','Model.cpp','-o','../bin/fit_ma')
  call('../bin/fit_ma',g)
  for f,digest in rd(meta/f'G{g}.frozen.json').items():assert sha(dst/'models'/f)==digest
  if g==2:
   call(sys.executable,'-B','mix.py')
   assert sha(dst/'models/2_70.inl')==rd(meta/'C0.json')['sha']
  print('All fitted group weights match.',g)
 else:
  if not opt.input_dir or not opt.events or not opt.case:raise ValueError('missing --case, --events or --input-dir')
  k=opt.case;t=sample[k];assert t['role']=='test'
  include(k,'test')
  evt=opt.events.resolve()/k/'events.dat';t0=next(z for z in rows(tables/'observed.csv')if int(z['group'])==g and z['key']==k)
  assert sha(evt)==t0['trace_digest']
  parent=dst/'observations/traces'/k;parent.mkdir(exist_ok=True)
  (parent/'events.dat').symlink_to(evt);put(parent/'ok.json',dict(digest=sha(evt)))
  input0=opt.input_dir.resolve()/(k+'.bin');assert sha(input0)==t['sha256']
  t['file']=str(input0);put(dst/'metadata/inputs.json',sample)
  shutil.copytree(root/'models',dst/'models',dirs_exist_ok=True)
  call(*cc,'-fno-math-errno','replay_ma.cpp','Model.cpp','-o','../bin/replay_ma')
  code=('import prices as z;z.s2=z.root/"observations";'+f'z.single({g},{k!r},"A");z.single({g},{k!r},"B")')
  call(sys.executable,'-B','-c',code)
  test=[u for u in rows(tables/'points.csv')if u['case']==k and int(u['group'])==g]
  for row in test:assert sha(dst/'replay'/str(g)/k/(row['id']+'.bin'))==row['stream']
  print('Matched',len(test),'candidate bitstreams',g,k)
if __name__=='__main__':main()
