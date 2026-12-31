from twentyfive import *
from make13 import stamp
import shlex
def build(host,name):
 q,=[r for r in tab25('cards')if r['name']==name]
 host=Path(host).resolve();dec=host/'source/Lib/DecoderLib';cfg=host/'build/vscode-r/source'
 out=work25/name;out.mkdir(exist_ok=True)
 src=(work18/'Wave18/Stage18VLC.cpp').read_text().replace('D6-18','D6-25').replace('0xD694','0x%04X'%int(q['code'],16)).replace('"Wave18"','"'+name+'"')
 put(out/'Stage25VLC.cpp',src)
 inc=['g++','-I'+str(lab25),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(24,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 f=work25/q['model'];assert sha(f)==q['digest']
 opts=['-DCODE25='+q['code'],'-DBASE25='+stamp(f),'-DVALUE25="'+f.name+'"','-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DWIDTH25='+q['width'],'-DGAIN25='+q['g']]
 args=sum([shlex.split(v.split(' = ')[1])for v in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if v.startswith('CXX_')],[])
 obj=out/'compute.o';stage=out/'Stage25VLC.o';front=out/'Stage25Bin.o'
 subprocess.run(inc+['-O3','-std=c++17','-march=native',*opts,'-c',lab25/'readout25.cpp','-o',obj],check=True)
 subprocess.run(inc+['-I'+str(dec),*args,'-c',out/'Stage25VLC.cpp','-o',stage],check=True)
 subprocess.run(inc+['-I'+str(dec),*args,'-c',work25/'Stage25Bin.cpp','-o',front],check=True)
 dr=cfg/'App/DecoderApp';objs=[work21/'Split21/Ctx.o',obj,stage,work15/'obj/TagNode.o',front]
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=out/('Read'+name);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for a in [exe,obj,stage,front]:
  with a.open('rb')as h:os.fsync(h.fileno())
 print(name,sha(exe),flush=True)
if __name__=='__main__':
 for name in (sys.argv[2:]or [v['name']for v in tab25('cards')]):build(sys.argv[1],name)
