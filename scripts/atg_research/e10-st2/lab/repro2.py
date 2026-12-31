"""ST2 portable entry. Never write into a supplied source, reference or frozen model directory."""
from core import *
import argparse
units=['core.py','features.h','snapshot.h','odds.h','family.h','trace.h','data.h','read.inc','writer.inc','streams.py','fit.cpp','replay.cpp','engine.py','patch.py','capture.py','train.py','ledger.py']
def setup(out):
 if out.exists()or root in out.parents:raise ValueError('Use a new work directory outside the distribution.')
 for f in ['lab','models','traces','tables','metadata','builds','HHI/source/Lib/CommonLib','bin','logs']:(out/f).mkdir(exist_ok=False,parents=True)
 for nm in units:shutil.copyfile(lab/nm,out/'lab'/nm)
 for nm in ['plan.md','metadata/train.lst','metadata/freeze.json','tables/cases.csv','tables/banks.csv']:
  shutil.copyfile(root/nm,out/nm)
def observer(out,call):
 src=out/'Collector'
 for folder in ('cmake','scripts','models','tests','thirdparty'):shutil.copytree(proj/folder,src/folder)
 for name in ('CMakeLists.txt','CMakePresets.json','COPYING','Makefile'):shutil.copy(proj/name,src/name)
 for a in rows(meta/'observer_sources.csv'):
  p=a['path'];f=(root/'ST1_input' if a['different']=='1' else proj)/p
  assert sha(f)==a['sha256']
  (src/p).parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(f,src/p)
 call('cmake','-S','../Collector','-B','../Collector/build','-DCMAKE_BUILD_TYPE=Release','-DNX2_ENABLE_LINK_TIME_OPT=OFF','-DNX2_BUILD_TS_TESTS=OFF')
 call('cmake','--build','../Collector/build','--target','DecoderApp','-j2')
 call(sys.executable,'-B','patch.py')
def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('stage',choices=['export','fit','replay'])
 ap.add_argument('work',type=Path)
 ap.add_argument('--input-dir',type=Path,help='Current bin files, named <case>.bin')
 ap.add_argument('--events-dir',type=Path,help='Optional previously captured directory with <case>/events.dat')
 ap.add_argument('--case',help='one held-out key for the replay stage')
 opt=ap.parse_args()
 if not __debug__:raise RuntimeError('assertions required')
 output=opt.work.resolve()
 cfg=rd(meta/'inputs.json')
 if opt.stage=='fit':cfg={k:v for k,v in cfg.items()if v['role']=='fit'};assert len(cfg)==32 and not opt.case
 if opt.stage=='replay':
  cfg={k:v for k,v in cfg.items()if v['role']=='test' and (not opt.case or opt.case==k)}
  assert len(cfg)==(1 if opt.case else 16)
 if opt.stage!='export':
  if not opt.input_dir:raise ValueError('Use --input-dir')
  for k,r in cfg.items():
   fn=(opt.input_dir/(k+'.bin')).resolve()
   if sha(fn)!=r['sha256']:raise ValueError('wrong Current '+k)
   r['file']=str(fn)
 setup(output)
 def call(*cmd):
  subprocess.run(list(map(str,cmd)),cwd=output/'lab',check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'})
 def py(*cmd):call(sys.executable,'-B',*cmd)
 put(output/'metadata/inputs.json',cfg)
 if opt.stage!='export':
  if not opt.events_dir:
   observer(output,call)
   py('capture.py','fit' if opt.stage=='fit' else'test')
  else:
   raw={v['case']:v for v in rows(meta/'observations.csv')}
   for k,t in cfg.items():
    path=(opt.events_dir/k/'events.dat').resolve()
    assert sha(path)==raw[k]['events_sha']
    target=output/'traces'/k;target.mkdir();(target/'events.dat').symlink_to(path)
    put(target/'ok.json',dict(digest=raw[k]['events_sha'],trial=dict(role=t['role'],src=t['sha256'])))
 if opt.stage=='fit':
  py('train.py')
  for src in (root/'models').glob('*.txt'):assert sha(src)==sha(output/'models'/src.name),src.name
  print('300 trained banks match')
 else:
  for src in (root/'models').glob('*.txt'):shutil.copy(src,output/'models'/src.name)
 py('engine.py','model')
 assert sha(proj/'source/Lib/CommonLib/ST2Model.inl')==sha(output/'HHI/source/Lib/CommonLib/ST2Model.inl')
 print('Embedded model matches')
 if opt.stage=='replay':
  call('g++','-O3','-std=c++17','-fno-math-errno','replay.cpp','-o','../bin/replay')
  py('-c',"from ledger import *;seal();[one(k,t)for k,t in cases.items()]")
  test=rows(tables/'test_bits.csv')
  for k in cfg:
   ids=lambda rows0: {r['method']:(r['bits'],r['stream'])for r in rows0 if r['case']==k}
   v=ids(rows(output/'replay'/k/'points.csv'))
   assert len(v)==316 and v==ids(test)
  print('Current and all 315 profiles match on',len(cfg),'input(s)')
if __name__=='__main__':main()
