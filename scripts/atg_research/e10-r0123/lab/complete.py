from generate import *
import observer
u=root/'bin'
def object_for_cpp(dest,prog,lib,src,extra):
 opts=observer.build/'Lib'/lib/'CMakeFiles'/(lib+'.dir/flags.make')
 args=sum([shlex.split(t.split(' = ')[1])for t in opts.read_text().splitlines()if re.match(r'CXX_(DEFINES|INCLUDES|FLAGS) = ',t)],[])
 src=Path(src);dest.mkdir(exist_ok=True,parents=True);o=dest/(prog+'.o')
 run(['g++','-I'+str(src.parent),*args,*extra,'-c',src,'-o',o],dest,prog,2)
 return o
def configured():
 for v in (2,4):
  num=v*10+7;where=root/'enc'/str(num);where.mkdir(exist_ok=True,parents=True)
  exe=u/f'E{num}'
  if not (where/'controller.o').exists():
   file=where/'EncLib.cpp'
   put(file,replace((proj/'source/Lib/EncoderLib/EncLib.cpp').read_text(),'const int pathMode = e10::encoderMode();',f'const int pathMode = {num};'))
   object_for_cpp(where,'controller','EncoderLib',file,[])
  log('prepared',num)
def build():
 export()
 assert sha(cm/'ERScorer.inl')==sha(lab/'score.inc')
 r=run(['make','-j'],proj,'final',env={'HHI_JOBS':'1'})
 log('main release',r)
 for name0 in ('DecoderApp','DecoderAnalyserApp','EncoderApp'):shutil.copy2(proj/'bin/release'/name0,u/name0)
 shutil.copy2(u/'EncoderApp',u/'E37')
 for i in (27,47):observer.link('EncoderApp',[root/'enc'/str(i)/'controller.o'],u/f'E{i}')
 o=object_for_cpp(root/'overlay','audit','CommonLib',cm/'Contexts.cpp',['-DER_AUDIT=1'])
 observer.link('DecoderApp',[o,u/'BinDecoder.o',u/'VLCReader.o'],u/'Audit')
 log('audit ready',sha(u/'Audit'))
 put(meta/'release.json',{v:sha(u/v)for v in ['Audit','DecoderApp','DecoderAnalyserApp','E27','E37','E47']})
if __name__=='__main__':
 configured()
 if 'prepare'in sys.argv:sys.exit()
 while not (root/'log/build_ready').is_file()or not all((study/str(j)/'freeze.json').exists()for j in range(14)):time.sleep(6)
 build()
