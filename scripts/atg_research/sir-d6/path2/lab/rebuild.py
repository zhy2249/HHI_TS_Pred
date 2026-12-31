from common import *
import shlex
def stamp(f):
 x=0
 for u in f.read_bytes():x=(x*65599+u)&((1<<64)-1)
 return str(x)+'ULL'
def rebuild(hh):
 hh=Path(hh).resolve()
 cpp=hh/'source/Lib/DecoderLib'
 cfg=hh/'build/vscode-r/source'
 flags=(cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
 maparg=[]
 if os.getenv('D6_BUILD_PATH'):
  dest0=os.getenv('D6_BUILD_PATH')
  maparg=['-ffile-prefix-map='+str(root)+'='+dest0]
 dest=wk/'rebuild';dest.mkdir(exist_ok=True)
 manifest=json.loads((dist/'frozen.json').read_text())['basis']
 for k in ['Mix_4.dat','Flux_8.dat']:assert sha(wk/k)==manifest['path2/work/'+k]
 opt=['g++',*maparg,'-O3','-std=c++17','-march=native','-I'+str(lab),'-I'+str(srcdir),'-DF8_CHECK='+stamp(wk/'Flux_8.dat'),'-DM4_CHECK='+stamp(wk/'Mix_4.dat')]
 subprocess.run(opt+['-c',srcdir/'decoder.cpp','-o',dest/'kernel.o'],check=True)
 objs=[dest/'kernel.o']
 for k in ('TagReader','StageVLC','StageBin'):
  f=wk/(k+'.cpp');o=dest/(k+'.o')
  subprocess.run(['g++',*maparg,'-I'+str(srcdir),'-I'+str(lab),'-I'+str(cpp),*args,'-c',f,'-o',o],check=True)
  objs.append(o)
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=dest/'ReadD6';cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 print('ReadD6',sha(dest/'ReadD6'))
if __name__=='__main__':rebuild(sys.argv[1])

