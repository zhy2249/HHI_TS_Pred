from four import *
import shlex,concurrent.futures as cf,time
src=p/'e10-q2/HHI';cm=src/'build/vscode-r/source';lib=src/'source/Lib/DecoderLib';reader=wk/'ReadPhase'
archives={v['sha256']:v for v in json.loads((p/'e10-r0123/metadata/bvi.json').read_text()).values()}
header=r'''
#include "CommonLib/Quant.h"
#include <cstdio>
#include <cstdint>
#include <cstdlib>
namespace Phase4{
inline uint32_t pos=0;
inline void record(int which,int x,int y,int w,int h,int a,int sign,int rank,int size,int plane,int inter,int qp){
 static FILE*fp=std::fopen("phase.bin","wb");
 if(!fp||x<0||y<0||x>=w||y>=h||w>128||h>128||a<1||sign<0||sign>1)std::abort();
 uint32_t line[4]={pos,uint32_t(which|(x<<1)|(y<<8)|((w-1)<<15)|((h-1)<<22)|(plane<<29)|(inter<<31)),
 uint32_t(std::min(a,65535)|(sign<<16)|((qp+64)<<17)),uint32_t(rank|(size<<16))};
 if(std::fwrite(line,sizeof(line),1,fp)!=1)std::abort();
}
static int planeId,flagInter,qvalue;
}
'''.replace('(inter<<31)','(uint32_t(inter)<<31)')
before=r'''
 Phase4::pos++;
 Phase4::flagInter=!CU::isIntra(*tu.cu);Phase4::planeId=int(compID);Phase4::qvalue=int(tu.cu->qp);
'''
outside=r'''
  if(!signPred){
   int w=cctx.width();
   for(unsigned b4=0;b4<numSigns;b4++){
    const int k=sigBlkPos[b4];
    Phase4::record(0,k%w,k/w,w,cctx.height(),std::abs(int(coeff[k])),(signPattern>>(31-b4))&1,b4,numSigns,Phase4::planeId,Phase4::flagInter,Phase4::qvalue);
   }
  }
'''
inside=r'''
 if(numSignsPredArea>numPredSigns){
  static Quant positionGetter(nullptr);
  std::vector<Position> ord;
  positionGetter.getSignPosPredArea(tu,compID,ord);
  if(ord.size()!=size_t(numSignsPredArea))std::abort();
  Phase4::pos++;
  auto block=tu.getCoeffs(compID);
  for(int s4=numPredSigns;s4<numSignsPredArea;s4++){
    auto pos4=ord[s4];
    Phase4::record(1,pos4.x,pos4.y,block.width,block.height,std::abs(int(block.at(pos4))),signsPredArea[s4],s4-numPredSigns,numSignsPredArea-numPredSigns,int(compID),!CU::isIntra(*tu.cu),int(tu.cu->qp));
  }
 }
'''
def build():
 f=wk/'PhaseReader.cpp';o=wk/'PhaseReader.o';raw=(lib/'CABACReader.cpp').read_text()
 i=raw.index('\n{',raw.index('void CABACReader::residual_coding_coef('))+2
 raw=raw[:i]+before+raw[i:]
 a=raw.index('  //===== set final coefficents =====',raw.index('unsigned       signPattern'))
 raw=raw[:a]+outside+raw[a:];b=raw.index('\n}\n\nvoid CABACReader::ts_flag')
 put(f,header+raw[:b]+inside+raw[b:])
 flags=(cm/'Lib/DecoderLib/CMakeFiles/DecoderLib.dir/flags.make').read_text()
 opts=sum([shlex.split(t.split(' = ')[1])for t in flags.splitlines()if t.startswith('CXX_')],[])
 subprocess.run(['g++','-I'+str(lib),*opts,'-c',f,'-o',o],check=True)
 dr=cm/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=str(reader);args[i:i]=[str(o)]
 subprocess.run(args,cwd=dr,check=True)
 print(sha(reader))
def one(m):
 u=archives[m['source']];s=Path(u['file'])
 assert m['part']in ['train','select'] and u['seq']==m['seq'] and u['role']=='bvi'and 'BVI-DVC'in s.parts and 'Bitstreams'in s.parts and s.suffix=='.bin' and u['config']==m['cfg']
 assert sha(s)==m['source']
 d=wk/'signs'/m['i'].zfill(3);d.mkdir(parents=True,exist_ok=True)
 st=d/'done.json';bits=d/'phase.bin';log=d/'trace.log'
 if st.exists():
  v=json.loads(st.read_text())
  assert v['app']==sha(reader)and v['raw']==sha(bits) and v['src']==m['source']and v['log']==sha(log)
  return v
 with log.open('w')as h:
  subprocess.run([reader,'-b',s,'--SEIDecodedPictureHash=1'],cwd=d,stdout=h,stderr=h,check=True)
  h.flush();os.fsync(h.fileno())
 assert sha(s)==m['source']
 md=re.findall(r'\[MD5:([\w,]+),\(OK\)\]',log.read_text())
 assert md==u['md5'] and len(md)==int(m['frames'])
 if not bits.exists():bits.write_bytes(b'')
 with bits.open('rb')as h:os.fsync(h.fileno())
 assert bits.stat().st_size%16==0
 out=dict(i=m['i'],part=m['part'],src=m['source'],log=sha(log),raw=sha(bits),app=sha(reader),n=bits.stat().st_size//16,frames=len(md))
 put(st,json.dumps(out))
 return out
if __name__=='__main__':
 if sys.argv[1]=='build':build()
 elif sys.argv[1]=='run':
  for part in ('train','select'):
   rows=[m for m in co.values() if m['part']==part]
   out=[]
   with cf.ThreadPoolExecutor(2)as pool:
    for v in pool.map(one,rows):
     out.append(v);print(part,len(out),v['i'],v['n'],flush=True)
   export('sources_'+part,out)
 else:print(one(co[sys.argv[1]]))

