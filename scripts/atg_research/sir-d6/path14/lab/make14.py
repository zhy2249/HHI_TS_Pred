from fourteen import *
from make13 import stamp
import shlex
def source():
 z=(lab13/'decoder13.cpp').read_text().replace('prism13.hpp','shape14.hpp').replace('prism13::Compact','prism13::Engine<false,24576+(X14<<16)>').replace('Y8_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,L13_CHECK','X14_CHECK,P8_CHECK,Q4_CHECK,S8_CHECK,L13_CHECK')
 put(lab14/'decoder14.cpp',z)
def build(host):
 a=json.loads((pub13/'frozen.json').read_text())['files']
 for file,d in a.items():assert sha(root/file)==d,file
 h=Path(host).resolve();d=h/'build/vscode-r/source/App/DecoderApp'
 cmd=shlex.split((d/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 objs=[work13/'obj'/s for s in ['TagNode.o','Stage13VLC.o','StageBin.o']]
 assert all(t.is_file()for t in objs)
 inc=[lab14,lab13,lab,lab12,lab11,lab10,lab9]+[root/f'path{i}/lab'for i in range(8,1,-1)]
 args=['g++',*['-I'+str(x)for x in inc],'-O3','-std=c++17','-march=native']
 if os.getenv('D6_BUILD_PATH'):args+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 for k,path in dict(P8=w7/'Edge4.int',Q4=work8/'Proj4.dat',L13=work13/'atom3.dat',Y8=work10/'V8.dat',S8=work11/'S00_8.dat',H13=work13/'atom13.dat').items():
  args+=['-D'+k+'_CHECK='+stamp(path)]
 for enc,name in [(1,'Rank'),(2,'Index')]:
  obj=work14/(name+'.o');app=work14/('Read14'+name)
  subprocess.run(args+[f'-DX14={enc}','-DX14_CHECK='+stamp(work14/f'exact{enc}.dat'),'-c',lab14/'decoder14.cpp','-o',obj],check=True)
  base=cmd.copy();j=base.index('-o');base[j+1]=app;base[j:j]=[obj,*objs]
  subprocess.run(base,cwd=d,check=True)
  for path in [obj,app]:
   with path.open('rb')as f:os.fsync(f.fileno())
  print(name,sha(app),flush=True)
if __name__=='__main__':
 if not (lab14/'decoder14.cpp').is_file():source()
 build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')
