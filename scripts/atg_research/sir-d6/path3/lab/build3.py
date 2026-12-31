from proj import *
import shlex
prev=root/'path2'
def stamp(f):
 x=0
 for u in f.read_bytes():x=(x*65599+u)&((1<<64)-1)
 return str(x)+'ULL'
def gen():
 s=(prev/'lab/decoder.cpp').read_text().replace('contrast.hpp','runtime.hpp')
 a=s.index('static unique_ptr');b=s.index('static Event')
 s=s[:a]+'static unique_ptr<Online<true>> m4;\nstatic unique_ptr<Online<false>> m8;\n'+s[b:]
 s=s.replace('static Atom word{};\n','')
 s=s[:s.index('template<bool B>')]+s[s.index('void select'):]
 for is4,tag in ((True,'4'),(False,'8')):
  a=s.index('m'+tag+'=make_unique');b=s.index('light=',a)
  s=s[:a]+'m%s=make_unique<Online<%s>>();m%s->load("path3/work",P%s_CHECK);'%(tag,str(is4).lower(),tag,tag)+s[b:]
 s=s.replace('state.reset();curr=','if(light)m4->reset();else m8->reset();curr=')
 s=s[:s.index(' word.set(')]+' return light?m4->query(curr,s):m8->query(curr,s);\n'+s[s.index('}\nint regular'):]
 s=s.replace('commit(state,word,feedback,y)','commit(y)').replace('0xd638','0xd683').replace('0xd634','0xd643').replace('D6-02','D6-03B')
 put(srcdir/'decoder3.cpp',s)
 v=(prev/'work/StageVLC.cpp').read_text()
 for a,b in [('D6-02','D6-03B'),('0xD638','0xD683'),('0xD634','0xD643'),('"Flux8"','"R38"'),('"Mix4"','"R10"')]:
  assert a in v;v=v.replace(a,b)
 put(wk/'Stage3VLC.cpp',v)
def build(host):
 a=json.loads((dist/'pair.json').read_text())['files']
 for file,d in a.items():assert sha(root/file)==d,file
 gen()
 hh=Path(host).resolve()
 cpp=hh/'source/Lib/DecoderLib';cfg=hh/'build/vscode-r/source'
 flags=(cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 args=sum([shlex.split(v.split(' = ')[1])for v in flags.splitlines()if v.startswith('CXX_')],[])
 common=['g++','-I'+str(srcdir),'-I'+str(lab),'-I'+str(prev/'lab')]
 if os.getenv('D6_BUILD_PATH'):common+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 out=wk/'obj';out.mkdir(exist_ok=True)
 subprocess.run(common+['-O3','-std=c++17','-march=native']+['-DP'+k+'_CHECK='+stamp(wk/('Profile'+k+'.param'))for k in ('4','8')]+['-c',srcdir/'decoder3.cpp','-o',out/'core.o'],check=True)
 objs=[out/'core.o']
 for f in [prev/'work/TagReader.cpp',wk/'Stage3VLC.cpp',prev/'work/StageBin.cpp']:
  o=out/(f.stem+'.o')
  subprocess.run(common+['-I'+str(cpp),*args,'-c',f,'-o',o],check=True)
  objs.append(o)
 dr=cfg/'App/DecoderApp';cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text())
 i=cmd.index('-o');cmd[i+1]=wk/'Read03';cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 print('Read03',sha(wk/'Read03'))
if __name__=='__main__':build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')

