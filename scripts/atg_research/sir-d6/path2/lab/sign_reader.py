from common import *
import shlex
src=p/'e10-q2/HHI';cm=src/'build/vscode-r/source';lib=src/'source/Lib';reader=wk/'Signs'
hdr=r'''
#include <cstdio>
#include <cstdint>
#include <cstdlib>
namespace MarkD6 {
template<class T,class C>
inline void header(FILE*f,const T&tu,C id,int n,int g,int nz,const uint8_t*b){
 const auto&area=tu.blocks[id];uint32_t flags=0;
 if(!f||n>8||n<=0||g<0||g>n||nz<n)std::abort();
 for(int j=0;j<n;j++)flags=2*flags+unsigned(b[j]);
 uint32_t record[]={uint32_t(tu.cs->slice->m_poc),uint32_t(area.x),uint32_t(area.y),uint32_t(area.width),uint32_t(area.height),uint32_t(id),unsigned(n),unsigned(g),unsigned(nz),flags,unsigned(int(tu.cu->qp)+64),unsigned(tu.cu->predMode)};
 if(std::fwrite(record,sizeof(record),1,f)!=1)std::abort();
}
}
'''
tr=r'''
  if (numPredSigns>0){
    static FILE* dest6=std::fopen("choice.raw","wb");
    unsigned n6=tu.numPredAreaSigns[compID];
    MarkD6::header(dest6,tu,compID,numPredSigns,std::min<unsigned>(n6>>16,numPredSigns),n6&65535,tu.getSignsPredArea(compID));
    uint32_t general[]={uint32_t(numel),uint32_t(reshapeChroma),uint32_t(tu.jointCbCr),uint32_t(tu.mtsIdx[compID])};
    if(std::fwrite(general,sizeof(general),1,dest6)!=1)std::abort();
    for(int j=0;j<numPredSigns;j++){
      auto pos6=sprdPos[j];
      const auto* vec6=scaledSignPredTemplate+j*borderSize;
      unsigned scale6=0,mx6=0;
      for(int k=first;k<last;k++){unsigned v=unsigned(std::abs(int(vec6[k])));scale6+=v;mx6=std::max(mx6,v);}
      uint32_t aux6[]={uint32_t(pos6.x),uint32_t(pos6.y),uint32_t(std::abs(tu.getCoeffs(compID).at(pos6))),uint32_t(recCoeff.at(pos6)),scale6,mx6};
      if(std::fwrite(aux6,sizeof(aux6),1,dest6)!=1)std::abort();
    }
    for(unsigned j=0;j<numSignPredCombs;j++){
      uint32_t r6=prdCosts[j];if((r6&((1<<SIGN_PRED_MAX_NUM)-1))!=j)std::abort();
      r6>>=SIGN_PRED_MAX_NUM;
      if(std::fwrite(&r6,sizeof r6,1,dest6)!=1)std::abort();
    }
  }
'''
cr=r'''
  if(numPredSigns>0){
    static FILE* dest6=std::fopen("keys.raw","wb");
    MarkD6::header(dest6,tu,compID,numPredSigns,numPredSignsGt1,numSignsPredArea,signsPredArea);
  }'''
def build():
 objects=[]
 for sub,n,marker,ins in [('CommonLib','TrQuant','  return prdCosts;',tr),('DecoderLib','CABACReader','\n}\n\nvoid CABACReader::ts_flag',cr)]:
  t=(lib/sub/(n+'.cpp')).read_text();assert t.count(marker)==1
  f=wk/(n+'.cpp');o=f.with_suffix('.o')
  put(f,hdr+t.replace(marker,ins+marker))
  flags=(cm/'Lib'/sub/'CMakeFiles'/(sub+'.dir')/'flags.make').read_text()
  opts=sum([shlex.split(t.split(' = ')[1])for t in flags.splitlines()if t.startswith('CXX_')],[])
  subprocess.run(['g++','-I'+str(lib/sub),*opts,'-c',f,'-o',o],check=True);objects.append(str(o))
 dr=cm/'App/DecoderApp';args=shlex.split((dr/'CMakeFiles/DecoderApp.dir/link.txt').read_text());i=args.index('-o');args[i+1]=str(reader);args[i:i]=objects
 subprocess.run(args,cwd=dr,check=True)
 with reader.open('rb')as h:os.fsync(h.fileno())
 print(sha(reader))
if __name__=='__main__':build()
