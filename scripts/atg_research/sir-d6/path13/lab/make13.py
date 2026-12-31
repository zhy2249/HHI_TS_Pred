from thirteen import *
wk=work13;dist=pub13;srcdir=lab13;take=tab13;export=save13;tb=tb13
import shlex
prev=root/'path2'
def stamp(f):
 x=0
 for u in f.read_bytes():x=(x*65599+u)&((1<<64)-1)
 return str(x)+'ULL'
def gen():
 v=(prev/'work/StageVLC.cpp').read_text()
 for a,b in [('D6-02','D6-13'),('uiCode!=0xD638&&uiCode!=0xD634','uiCode!=0xD68D&&uiCode!=0xD65D'),('stage2::current==0xD638?"Flux8":"Mix4"','stage2::current==0xD68D?"PrismH":"PrismS"')]:
  assert a in v;v=v.replace(a,b)
 put(wk/'Stage13VLC.cpp',v)
 tag=(prev/'work/TagReader.cpp').read_text()
 needle='e10::enterNode(m_binDecoder.path, cs, partitioner, canSpl, cuRestrictedLeft[ch], cuRestrictedAbove[ch]);'
 assert tag.count(needle)==1
 tag=tag.replace(needle,needle+'\n    node5::Position z;node5::read(z,0,m_binDecoder.path,partitioner);stage2::supply(z);')
 tag=tag.replace('origin6::fence|=1;', 'stage2::supply(node5::Position{});origin6::fence|=1;')
 from insert12 import insert12
 tag=insert12(tag)
 put(wk/'TagNode.cpp' ,'#include "site5.hpp"\nnamespace stage2 {void supply(const node5::Position&); }\n'+tag)
def build(host):
 a=json.loads((dist/'frozen.json').read_text())['files']
 for file,d in a.items():assert sha(root/file)==d,file
 gen()
 hh=Path(host).resolve()
 cpp=hh/'source/Lib/DecoderLib';cfg=hh/'build/vscode-r/source'
 flags=(cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
 common=['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(lab12),'-I'+str(lab11),'-I'+str(lab10),'-I'+str(lab9),'-I'+str(root/'path8/lab'),'-I'+str(root/'path7/lab'),'-I'+str(root/'path6/lab'),'-I'+str(root/'path5/lab'),'-I'+str(root/'path4/lab'),'-I'+str(root/'path3/lab'),'-I'+str(prev/'lab')]
 if os.getenv('D6_BUILD_PATH'):common+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 out=wk/'obj';out.mkdir(exist_ok=True)
 subprocess.run(common+['-O3','-std=c++17','-march=native']+['-DP8_CHECK='+stamp(root/'path7/work/Edge4.int'),'-DQ4_CHECK='+stamp(root/'path8/work/Proj4.dat'),'-DL13_CHECK='+stamp(wk/'atom3.dat'),'-DY8_CHECK='+stamp(work10/'V8.dat'),'-DS8_CHECK='+stamp(work11/'S00_8.dat'),'-DH13_CHECK='+stamp(wk/'atom13.dat')]+['-c',srcdir/'decoder13.cpp','-o',out/'core.o'],check=True)
 objs=[out/'core.o']
 for f in [wk/'TagNode.cpp',wk/'Stage13VLC.cpp',prev/'work/StageBin.cpp']:
  o=out/(f.stem+'.o')
  subprocess.run(common+['-I'+str(cpp),*args,'-c',f,'-o',o],check=True)
  objs.append(o)
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=wk/'Read13';cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for dest in [wk/'Read13',*objs]:
  with dest.open('rb')as fh:os.fsync(fh.fileno())
 print('Read13',sha(wk/'Read13'))
if __name__=='__main__':build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')

