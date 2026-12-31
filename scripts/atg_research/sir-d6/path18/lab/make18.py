from eighteen import *
from make13 import stamp
from port12 import sub
import shlex
def build(host):
 host=Path(host).resolve()
 cfg=host/'build/vscode-r/source';dec=host/'source/Lib/DecoderLib'
 opts=sum([shlex.split(l.split(' = ')[1])for l in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if l.startswith('CXX_')],[])
 dr=cfg/'App/DecoderApp'
 base=['g++','-I'+str(lab18),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(17,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):base+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 for m0 in tab18('cards'):
  name=m0['name'];key=m0['signal'];target=work18/name;target.mkdir(exist_ok=True)
  assert sha(work18/(name+'.bin'))==m0['hash']
  opts0=['-DMODEL18='+name[:-2],'-DCODE18='+key,'-DBASE18='+stamp(work18/(name+'.bin')),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin')]
  obj=target/'core.o'
  subprocess.run(base+['-std=c++17','-march=native','-O3',*opts0,'-c',lab18/'decoder18.cpp','-o',obj],check=True)
  f=target/'Stage18VLC.cpp';stage=f.with_suffix('.o')
  s=(work16/'Sum384/Stage16VLC.cpp').read_text()
  s=sub(s,('D6-16','D6-18'),('0xD670','0x'+key[2:].upper()),('"Sum384"','"'+name+'"'))
  put(f,s)
  subprocess.run(base+['-I'+str(dec),*opts,'-c',f,'-o',stage],check=True)
  objs=[work16/'Sum384/Ctx.o',obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o']
  cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
  exe=work18/('Read18'+name)
  cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
  for dst in [stage,obj,exe]:
   with dst.open('rb')as f:os.fsync(f.fileno())
  print(name,sha(exe),flush=True)
if __name__=='__main__':
 build(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')

