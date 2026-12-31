from seventeen import *
from make13 import stamp
from port12 import sub
import shlex
def gen():
 s=(lab16/'decoder16.cpp').read_text()
 s=sub(s,('sum16.hpp','small17.hpp'),('fold16::Arc<LITE16>','pack17::MODEL17'),('CODE16','CODE17'),('D6-16','D6-17'),('BASE16','BASE17'),('S8_CHECK','FEEDBACK17'))
 put(lab17/'decoder17.cpp',s)
def build(host):
 host=Path(host).resolve()
 cfg=host/'build/vscode-r/source';dec=host/'source/Lib/DecoderLib'
 opts=sum([shlex.split(l.split(' = ')[1])for l in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if l.startswith('CXX_')],[])
 dr=cfg/'App/DecoderApp'
 base=['g++','-I'+str(lab17),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(16,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):base+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 for m0 in tab17('cards'):
  name=m0['name'];key=m0['signal'];target=work17/name;target.mkdir(exist_ok=True)
  assert sha(work17/(name+'.bin'))==m0['hash']
  opts0=['-DMODEL17='+name[:-2],'-DCODE17='+key,'-DBASE17='+stamp(work15/'Arc384.dat'),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DFEEDBACK17='+stamp(work17/(name+'.bin'))]
  obj=target/'core.o'
  subprocess.run(base+['-std=c++17','-march=native','-O3',*opts0,'-c',lab17/'decoder17.cpp','-o',obj],check=True)
  f=target/'Stage17VLC.cpp';stage=f.with_suffix('.o')
  s=(work16/'Sum384/Stage16VLC.cpp').read_text()
  s=sub(s,('D6-16','D6-17'),('0xD670','0x'+key[2:].upper()),('"Sum384"','"'+name+'"'))
  put(f,s)
  subprocess.run(base+['-I'+str(dec),*opts,'-c',f,'-o',stage],check=True)
  objs=[work16/'Sum384/Ctx.o',obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o']
  cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
  exe=work17/('Read17'+name)
  cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
  for dst in [stage,obj,exe]:
   with dst.open('rb')as f:os.fsync(f.fileno())
  print(name,sha(exe),flush=True)
if __name__=='__main__':
 if not (lab17/'decoder17.cpp').exists():gen()
 build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')

