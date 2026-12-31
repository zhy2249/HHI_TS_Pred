from params import *
from export import export
import observer
def variant():
 path=root/'bin/high';path.mkdir(parents=True,exist_ok=True)
 f=proj/'source/Lib/EncoderLib/EncLib.cpp'
 txt=replace(f.read_text(),'sps.nxMode=JVET_BJUT_ATG_N4;','sps.nxMode=31;')
 put(path/'EncLib.cpp',txt)
 flags=observer.build/'Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make'
 opts=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
 run(['g++',*opts,'-c',path/'EncLib.cpp','-o',path/'EncLib.o'],path,'compile')
 observer.link('EncoderApp',[path/'EncLib.o'],path/'EncoderApp')
def release():
 export()
 for f in ('NXEngine.inl','NXScore.h','NXCollect.h'):assert sha(cm/f)==sha(lab/f)
 log('building all')
 price=subprocess.Popen(['g++','-std=c++17','-O3','-I'+str(cm),lab/'replay.cpp','-o',root/'bin/replay'])
 cm.joinpath('ContextModelling.cpp').touch()
 with cf.ThreadPoolExecutor(2)as pool:
  build=pool.submit(run,['make','-j'],proj,'full',None,{'HHI_JOBS':'3'})
  assert price.wait()==0
  put(meta/'replay.json',dict(replay=sha(root/'bin/replay'),bank=sha(cm/'N4Models.inl')))
  log('replay ready')
  res=build.result()
 log('build OK',res)
 for nm in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(proj/'bin/release'/nm,root/'bin'/nm)
 variant()
 put(meta/'release.json',{f:sha(root/'bin'/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp','high/EncoderApp','Observer','replay']})
 log('release ready')
if __name__=='__main__':release()
