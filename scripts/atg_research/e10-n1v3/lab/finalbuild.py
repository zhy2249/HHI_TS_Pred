from params import *
from export import export
import observer
def variant():
 path=root/'bin/high';path.mkdir(parents=True,exist_ok=True)
 f=proj/'source/Lib/EncoderLib/EncLib.cpp'
 txt=replace(f.read_text(),'sps.n1Mode=JVET_BJUT_ATG_N1;','sps.n1Mode=31;')
 put(path/'EncLib.cpp',txt)
 flags=observer.build/'Lib/EncoderLib/CMakeFiles/EncoderLib.dir/flags.make'
 opts=sum([shlex.split(t.split(' = ')[1])for t in flags.read_text().splitlines()if t.startswith('CXX_')],[])
 run(['g++',*opts,'-c',path/'EncLib.cpp','-o',path/'EncLib.o'],path,'compile')
 observer.link('EncoderApp',[path/'EncLib.o'],path/'EncoderApp')
def release():
 export()
 for f in ('N1Refs.inl','N1Score.h'):assert sha(cm/f)==sha(lab/f)
 assert (cm/'N1Engine.inl').read_text()==(lab/'N1Engine.inl').read_text().replace('v.active=v.mode&32;', 'v.active=0;')
 log('building all')
 price=subprocess.Popen(['g++','-std=c++17','-O3','-I'+str(cm),lab/'replay.cpp','-o',root/'bin/replay'])
 cm.joinpath('ContextModelling.cpp').touch()
 assert price.wait()==0
 put(meta/'replay.json',dict(replay=sha(root/'bin/replay'),bank=sha(cm/'N1Models.inl')))
 log('replay ready')
 if 'warm' in sys.argv:
  while not (meta/'objects.json').exists():
   if 'Traceback'in (root/'log/objects').read_text(errors='replace'):break
   time.sleep(3)
 log('starting make')
 res=run(['make','-j'],proj,'full',env={'HHI_JOBS':'2'})
 log('build OK',res)
 for nm in ('EncoderApp','DecoderApp','DecoderAnalyserApp'):shutil.copy2(proj/'bin/release'/nm,root/'bin'/nm)
 variant()
 put(meta/'release.json',{f:sha(root/'bin'/f)for f in ['EncoderApp','DecoderApp','DecoderAnalyserApp','high/EncoderApp','Observer','replay']})
 log('release ready')
if __name__=='__main__':release()
