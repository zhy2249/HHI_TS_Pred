from twentyseven import *
from make13 import stamp
import shlex
def build(host,name):
 q,=[r for r in tab27('cards')if r['name']==name]
 host=Path(host).resolve();dec=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 out=work27/name;out.mkdir(exist_ok=True)
 src=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-27').replace('0xD694','0x%04X'%int(q['code'],16)).replace('"Wave18"','"'+name+'"')
 put(out/'Stage27VLC.cpp',src)
 inc=['g++','-I'+str(lab27),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(26,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 f=work27/q['model'];pulse=f.with_suffix('.bin.pulse');assert sha(f)==q['digest']and sha(pulse)==q['feedback']
 opts=['-DCODE27='+q['code'],'-DBASE27='+stamp(f),'-DVALUE27="'+f.name+'"','-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DPULSE27='+stamp(pulse),'-DBANKS27='+q['K'],'-DBITS27='+q['bits']]
 args=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 obj=out/'compute.o';stage=out/'Stage27VLC.o'
 subprocess.run(inc+['-O3','-std=c++17','-march=native',*opts,'-c',lab27/'readout27.cpp','-o',obj],check=True)
 subprocess.run(inc+['-I'+str(dec),*args,'-c',out/'Stage27VLC.cpp','-o',stage],check=True)
 dr=cfg/'App/DecoderApp';objs=[work21/'Split21/Ctx.o',obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o']
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=out/('Read'+name);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for a in [exe,obj,stage]:
  with a.open('rb')as h:os.fsync(h.fileno())
 print(name,sha(exe),flush=True)
if __name__=='__main__':
 for name in (sys.argv[2:]or [v['name']for v in tab27('cards')]):build(sys.argv[1],name)
