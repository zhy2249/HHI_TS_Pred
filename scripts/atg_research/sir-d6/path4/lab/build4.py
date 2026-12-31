from four import *
import shlex
prev=root/'path2'
def stamp(f):
 x=0
 for u in f.read_bytes():x=(x*65599+u)&((1<<64)-1)
 return str(x)+'ULL'
def gen():
 v=(prev/'work/StageVLC.cpp').read_text()
 for a,b in [('D6-02','D6-04'),('0xD638','0xD684'),('0xD634','0xD644'),('"Flux8"','"P128"'),('"Mix4"','"L128"')]:
  assert a in v;v=v.replace(a,b)
 put(wk/'Stage4VLC.cpp',v)
def build(host):
 a=json.loads((dist/'scheme.json').read_text())['files']
 for file,d in a.items():assert sha(root/file)==d,file
 gen()
 hh=Path(host).resolve()
 cpp=hh/'source/Lib/DecoderLib';cfg=hh/'build/vscode-r/source'
 flags=(cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
 common=['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(root/'path3/lab'),'-I'+str(prev/'lab')]
 if os.getenv('D6_BUILD_PATH'):common+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 out=wk/'obj';out.mkdir(exist_ok=True)
 subprocess.run(common+['-O3','-std=c++17','-march=native']+['-DP'+k+'_CHECK='+stamp(root/'path3/work'/('Profile'+k+'.param'))for k in ('4','8')]+['-c',srcdir/'decoder4.cpp','-o',out/'core.o'],check=True)
 objs=[out/'core.o']
 for f in [prev/'work/TagReader.cpp',wk/'Stage4VLC.cpp',prev/'work/StageBin.cpp']:
  o=out/(f.stem+'.o')
  subprocess.run(common+['-I'+str(cpp),*args,'-c',f,'-o',o],check=True)
  objs.append(o)
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=wk/'Read04';cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 print('Read04',sha(wk/'Read04'))
if __name__=='__main__':build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')

