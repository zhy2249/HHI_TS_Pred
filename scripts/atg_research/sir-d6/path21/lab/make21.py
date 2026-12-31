from twentyone import *
from make13 import stamp
import shlex
def make(host):
 app='Line21';model=work21/(app+'.bin')
 assert sha(model)=='b5db784dcfcd1fbe194f110ebe96c8264463194712ca6591e316779de10cd628'
 src=(lab18/'decoder18.cpp').read_text().replace('run18.hpp','run21.hpp').replace('direct18::MODEL18','line21::Exact')
 put(lab21/'decoder21.cpp',src)
 opts=['-DCODE18=0xD694','-DBASE18='+stamp(model),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin')]
 obj=work21/'code21.o'
 base=['g++','-I'+str(lab21),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(20,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):base+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 subprocess.run(base+['-std=c++17','-march=native','-O3',*opts,'-c',lab21/'decoder21.cpp','-o',obj],check=True)
 objs=[work16/'Sum384/Ctx.o',obj,work18/'Wave18/Stage18VLC.o',work15/'obj/TagNode.o',work15/'obj/StageBin.o']
 dr=Path(host).resolve()/'build/vscode-r/source/App/DecoderApp'
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=work21/('Read'+app);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 with exe.open('rb')as h:os.fsync(h.fileno())
 print(app,sha(exe),flush=True)
if __name__=='__main__':make(sys.argv[1]if len(sys.argv)>1 else p/'e10-q2/HHI')
