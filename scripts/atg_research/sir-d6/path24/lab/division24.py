from twentyfour import *
from make13 import stamp
import shlex
def exact():
 s=(lab23/'link23.hpp').read_text().replace('namespace link23{','#include "mapped24.hpp"\nnamespace exact24{')
 s=s[:s.index(' static inline int mergeRow(')]+s[s.index(' inline const Atom18& slot()'):]
 s=s.replace('mergeRow(e.u,nearest)','mapped24::row(e.u,nearest)').replace('code3(word.r,delta)','mapped24::row(word.r,delta)')
 put(lab24/'exact24.hpp',s)
 v=(lab23/'readout23.cpp').read_text().replace('link23.hpp','exact24.hpp').replace('link23::','exact24::')
 v=v.replace('e10::oddsRow(u,(model->amount+194)>>2)','mapped24::row(u,((model->amount+194)>>2)-48)')
 put(lab24/'exact24.cpp',v)
def build(host):
 host=Path(host).resolve();driver=host/'build/vscode-r/source/App/DecoderApp'
 ctx=work21/'Split21/Ctx.o';stage=work23/'Pulse23/Stage23VLC.o'
 v=tab23('cards')[0];assert v['name']=='Pulse23'
 f=work23/v['params']
 opts=['-DCODE23='+v['code'],'-DBASE23='+stamp(f),'-DVALUE23="'+f.name+'"','-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DPULSE23='+stamp(f.with_suffix('.bin.pulse')),'-DWIDTH23=16','-DREPS23=1','-DVAR23=1','-DPACK23=1']
 inc=['g++','-I'+str(lab24),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(23,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):inc+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 obj=work24/'divide.o';subprocess.run(inc+['-O3','-std=c++17','-march=native',*opts,'-c',lab24/'exact24.cpp','-o',obj],check=True)
 objs=[ctx,obj,stage,work15/'obj/TagNode.o',work15/'obj/StageBin.o'];cmd=shlex.split((driver/'CMakeFiles/DecoderApp.dir/link.txt').read_text());j=cmd.index('-o')
 exe=work24/'ReadExact24';cmd[j+1]=exe;cmd[j:j]=objs;subprocess.run(cmd,cwd=driver,check=True)
 for k in (obj,exe):
  with k.open('rb')as h:os.fsync(h.fileno())
 print('ReadExact24',sha(exe))
if __name__=='__main__':exact();build(sys.argv[1])
