from nineteen import *
from make13 import stamp
import shlex
def replace(v,s,t):
 assert v.count(s)==1,s
 return v.replace(s,t)
def build_sources():
 src=(lab18/'decoder18.cpp').read_text().replace('#include "frontend.hpp"','#include "frontend.hpp"\n#include "packet19.h"')
 i=src.index('int regular(');j=src.index('int bypass()',i)
 src=src[:i]+'''int regular19(unsigned key,unsigned r,Packet19 p){
 auto&t=curr;auto&x=t.extra;
 t.c=key&2047;t.u=key>>17;t.role=(key>>11)&63;
 model->amount=r>=4096?int(r)-32768:0;
 t.r=e10::oddsRow(t.u,(model->amount+194)>>2);
 t.phase=p.phase;t.plane=p.plane;t.lw=p.lw;t.lh=p.lh;t.depth=p.depth;t.mode=p.mode;t.skip=p.skip;t.merge=p.merge;
 if(t.role!=last)run=0;
 x.quality=p.quality;x.recency=8*smallLen(run)+smallLen(min(255,count));
 Side data{};
 if(which(t)>=0){
  memcpy(data.val,origin6::pos,20);
  data.val[12]=p.kind;data.val[14]=p.sp;data.val[15]=p.fr;
 }else{
  x.sp=p.sp;x.fr=p.fr;x.shape=p.shape;
  x.occupied=p.occupied;x.route=p.route;x.legal=p.legal;
 }
 return next(data);
}
'''+src[j:]
 put(lab19/'decode19.cpp',src)
 stage=(root/'path2/work/StageBin.cpp').read_text().replace('#include "frontend.hpp"','#include "frontend.hpp"\n#include "packet19.h"')
 i=stage.index('  st2::Snapshot snap;');j=stage.index('  uint32_t lpsRange',i)
 stage=stage[:i]+'''  const unsigned row=stage2::regular19(ctxId+(unsigned(id)<<11)+(raw<<17),orig,stage2::packet19(path,id));
'''+stage[j:]
 put(work19/'FrontBin.cpp',stage)
def compile19(host,model='Wave18',dest='Shared19',vlc=None,slot=None,code=None,driver=None):
 host=Path(host).resolve();cfg=host/'build/vscode-r/source';dec=host/'source/Lib/DecoderLib'
 opts=sum([shlex.split(l.split(' = ')[1])for l in (cfg/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text().splitlines()if l.startswith('CXX_')],[])
 dr=cfg/'App/DecoderApp'
 base=['g++','-I'+str(lab19),'-I'+str(lab),*['-I'+str(root/f'path{i}/lab')for i in range(18,1,-1)]]
 if os.getenv('D6_BUILD_PATH'):base+=['-ffile-prefix-map='+str(root)+'='+os.getenv('D6_BUILD_PATH')]
 m,=[u for u in tab18('cards') if u['name']==model]
 target=work19/dest;target.mkdir(exist_ok=True)
 assert sha(work18/(model+'.bin'))==m['hash']
 ident=code or m['signal']
 opts0=['-DMODEL18='+model[:-2],'-DCODE18='+ident,'-DBASE18='+stamp(work18/(model+'.bin')),'-DP8_CHECK='+stamp(w7/'Edge4.int'),'-DQ4_CHECK='+stamp(work8/'Proj4.dat'),'-DGATE18='+stamp(work18/'Gate18.bin')]
 obj=target/'core.o';bridge=target/'bin.o'
 subprocess.run(base+['-std=c++17','-march=native','-O3',*opts0,'-c',driver or lab19/'decode19.cpp','-o',obj],check=True)
 subprocess.run(base+['-I'+str(dec),*opts,'-c',slot or work19/'FrontBin.cpp','-o',bridge],check=True)
 stage=work18/model/'Stage18VLC.o'
 if vlc is not None:
  stage=target/'vlc.o';subprocess.run(base+['-I'+str(dec),*opts,'-c',vlc,'-o',stage],check=True)
 objs=[work16/'Sum384/Ctx.o',obj,stage,work15/'obj/TagNode.o',bridge]
 cmd=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=cmd.index('-o')
 exe=work19/('Read'+dest);cmd[i+1]=exe;cmd[i:i]=objs;subprocess.run(cmd,cwd=dr,check=True)
 for f in [bridge,obj,exe]:
  with f.open('rb')as h:os.fsync(h.fileno())
 print(dest,sha(exe),flush=True)
if __name__=='__main__':
 build_sources()
 compile19(sys.argv[1] if len(sys.argv)>1 else p/'e10-q2/HHI')
