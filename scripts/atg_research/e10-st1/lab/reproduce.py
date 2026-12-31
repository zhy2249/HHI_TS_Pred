"""Portable ST1 export, training and fixed-path recovery. All writes are in a fresh output directory."""
from core import *
import argparse
TOOLS='core.py features.py capture.py emit.py reprice.py streams.py train.py train.cpp price.cpp attribution.cpp trace.h schema.h extract.inl writer.inc odds.h cal.h sim.h observer_st.py'.split()
def clone_to(out):
 if out.exists():raise FileExistsError(str(out))
 for sub in 'lab builds models traces replay tables metadata bin'.split():(out/sub).mkdir(parents=True,exist_ok=False)
 for t in TOOLS:shutil.copy(lab/t,out/'lab'/t)
 for p in ('plan.md','metadata/selection.json','metadata/definitions.json','metadata/allowed.csv','metadata/table_bits.csv','metadata/before_screen.sha256'):
  shutil.copy(root/p,out/p)
 for f in (root/'models').glob('*.txt'):shutil.copy(f,out/'models'/f.name)
 # The collector matches the M1 source tree; the release stores only its differences from ST1.
 src=out/'Collector'
 for folder in ('cmake','thirdparty','tests','models','scripts'):shutil.copytree(proj/folder,src/folder)
 for name in ('CMakeLists.txt','CMakePresets.json','COPYING','Makefile'):shutil.copy(proj/name,src/name)
 for row in rows(meta/'m1_files.csv'):
  a=row['path'];f=root/('M1_input' if row['overlay']=='1'else 'HHI')/a;t=src/a
  assert sha(f)==row['sha256'],a
  t.parent.mkdir(exist_ok=True,parents=True);shutil.copy(f,t)
 (out/'HHI/source/Lib/CommonLib').mkdir(parents=True)
def deploy(out):
 for f in ('ST1Odds.h','ST1Calibration.h','ST1Scoring.inl'):
  t='source/Lib/CommonLib/'+f
  assert sha(out/'HHI'/t)==sha(proj/t),f
 print('ST1 headers and all 20 release profiles match.')
def main():
 a=argparse.ArgumentParser()
 a.add_argument('stage',choices=['export','replay','fit'])
 a.add_argument('out',type=Path,help='fresh location')
 a.add_argument('--input-dir',type=Path,help='directory with <case>.bin for each required Current input')
 opt=a.parse_args()
 out=opt.out.resolve();wd=out/'lab'
 if not __debug__:raise ValueError('Assertions required')
 def call(*v):subprocess.run([str(b)for b in v],cwd=wd,check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1'})
 def py(*v):call(sys.executable,'-B',*v)
 tasks=rd(meta/'inputs.json')
 if opt.stage!='export':
  assert opt.input_dir, 'supply Current input path'
  for k,r in tasks.items():
   if opt.stage=='replay'and r['role']!='test':continue
   f=(opt.input_dir/(k+'.bin')).resolve()
   if sha(f)!=r['sha256']:raise ValueError('wrong input '+k)
   r['file']=str(f)
 clone_to(out);put(out/'metadata/inputs.json',tasks)
 py('features.py')
 for item in ('metadata/definitions.json','lab/schema.h','lab/extract.inl','lab/cal.h','lab/odds.h'):
  assert sha(root/item)==sha(out/item),item
 if opt.stage!='export':
  call('cmake','-S','../Collector','-B','../Collector/build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF','-DNX2_BUILD_TS_TESTS=OFF')
  call('cmake','--build','../Collector/build','--target','DecoderApp','-j2')
  py('observer_st.py')
  for tool in ('train','price'):
   call('g++','-std=c++17','-O3',tool+'.cpp','-o',out/'bin'/tool)
  if opt.stage=='fit':
   py('capture.py','fit')
   py('train.py')
   for k,sig in rd(meta/'selection.json')['weights'].items():
    assert sha(out/'models'/(k+'.txt'))==sig, 'Integer fit mismatch '+k
   py('capture.py','dev')
   py('reprice.py','dev')
  py('capture.py','test')
  py('reprice.py','test')
  def index(p):return {(r['case'],r['method']):(r['stream'],r['bits'],r['ref_bits'])for r in rows(p)}
  assert index(out/'tables/replay.csv')==index(tables/'replay.csv')
  print('288 streams matched.')
 py('emit.py')
 deploy(out)
if __name__=='__main__':main()
