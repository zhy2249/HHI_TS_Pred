"""Encoder-only propagation of the same occupied support and terminal direction into DQ."""
from deploy11 import *
def dep(src):
    def once(a,b):
        nonlocal src
        assert src.count(a)==1,a
        src=src.replace(a,b)
    once('namespace DQIntern\n{',"""#if JVET_BJUT_ATG_E11 && JVET_BJUT_ATG_E11_SEARCH
#include "E11/Mode.h"
#include "E11/Aperture.h"
#include "E11/chord.h"
#endif

namespace DQIntern
{
#if JVET_BJUT_ATG_E11 && JVET_BJUT_ATG_E11_SEARCH
struct Response : protected ProbModelTables {
  static unsigned row(const BinFracBits& v) {
    auto start=reinterpret_cast<uintptr_t>(m_binFracBits);
    auto addr=reinterpret_cast<uintptr_t>(&v);
    if(addr>=start && addr-start<sizeof(m_binFracBits))
      return unsigned((addr-start)/sizeof(BinFracBits));
    // Equivalent copied fractional bit records can be identified with a monotone lookup.
    unsigned l=0,r=512;
    while(l<r){
      unsigned m=(l+r)/2;
      if(m_binFracBits[m].intBits[0]<v.intBits[0])l=m+1;
      else r=m;
    }
    CHECK(l>=512||m_binFracBits[l].intBits[0]!=v.intBits[0]||m_binFracBits[l].intBits[1]!=v.intBits[1],"Unrecognized DQ price");
    return l;
  }
  static int delta(unsigned r,int d,unsigned y) {
     if(!d)return 0;
     return int(m_binFracBits[e11::emit<2>(r,d)].intBits[y])-int(m_binFracBits[r].intBits[y]);
  }
};
#endif""")
    def gate(x):return '#if JVET_BJUT_ATG_E11 && JVET_BJUT_ATG_E11_SEARCH\n'+x+'\n#endif\n'
    once('  int32_t bits[GTN + 3];','  int32_t bits[GTN + 3];\n'+gate('  uint16_t row[4]{};'))
    once('  int         rasterPos;','  int         rasterPos;\n'+gate('  int h1x,h1y;'))
    once('    const int nextScanIdx = scanIdx - 1;','    const int nextScanIdx = scanIdx - 1;\n'+gate('    scanInfo.h1x=m_scanId2BlkPos[nextScanIdx].x+1;\n    scanInfo.h1y=m_scanId2BlkPos[nextScanIdx].y+1;'))
    once('    cb.bits[0]           = 0;',gate('''    if(e11::activeDQ()){
      cb.row[0]=uint16_t(Response::row(fracBitsAccess.getFracBitsArray(ctxSetGt1(ctxId))));
      cb.row[1]=uint16_t(Response::row(fracBitsAccess.getFracBitsArray(ctxSetGt2(ctxId))));
      cb.row[2]=uint16_t(Response::row(fracBitsAccess.getFracBitsArray(ctxSetGt3(ctxId))));
      cb.row[3]=uint16_t(Response::row(fracBitsAccess.getFracBitsArray(ctxSetGt4(ctxId))));
    }''')+'    cb.bits[0]           = 0;')
    once('  int64_t m_rdCost;',gate('''  bool adaptive=false;
  uint16_t lastX=0,lastY=0;
  int angular=0,events=0,excess=0;
  inline void remember(const ScanInfo& scanInfo,const State*source){
     if(!e11::activeDQ())return;
     lastX=source?source->lastX:scanInfo.posX+1;
     lastY=source?source->lastY:scanInfo.posY+1;
  }
  inline void quote(const ScanInfo&scanInfo,int n,int m){
     adaptive=e11::activeDQ()&&lastX&&lastY;
     if(!adaptive)return;
     events=n;excess=m-n;
     angular=aperture::spectral<8>(13,scanInfo.h1x,scanInfo.h1y,lastX,lastY,0,0,1,0);
     const int d=aperture::spectral<8>(12,scanInfo.h1x,scanInfo.h1y,lastX,lastY,0,0,1,0);
     if(d){
        unsigned r=Response::row(m_sigFracBits);
        for(unsigned y=0;y<2;y++)m_sigFracBits.intBits[y]=int(m_sigFracBits.intBits[y])+Response::delta(r,d,y);
     }
  }
  inline int support(int level)const{
     int sum=0;
     for(int k=1;k<=GTN&&k<=level;k++){
        int d=angular;
        if(unsigned(excess)<=6&&unsigned(events)<6)
          d+=(int(aperture::growth[excess+k-1])*events+aperture::balance[7*excess+k-1]+8)>>4;
        sum+=Response::delta(m_coeffFracBits.row[std::min(k,4)-1],d,level>k);
     }
     return sum;
  }''')+'  int64_t m_rdCost;')
    once('    m_rdCost        = rdCostInit;',gate('    adaptive=false;lastX=lastY=0;')+'    m_rdCost        = rdCostInit;')
    for method,term in [('checkRdCosts(',True),('checkRdCostsOdd1(',False)]:
        a=src.index('  void '+method);key='      if (spt == SCAN_ISCSBB)';i=src.index(key,a)
        text='''      if(adaptive&&(spt!=SCAN_EOCSBB||m_numSigSbb)){
        rdCostA+=support(pqDataA.absLevel);'''+('\n        rdCostB+=support(pqDataB.absLevel);'if term else '')+'''
      }'''
        src=src[:i]+gate(text)+src[i:]
    a=src.index('template<bool cpy> inline void State::updateState(')
    key='    if (decision.prevId >= 0)'
    i=src.index(key,a)
    src=src[:i]+gate('    remember(scanInfo,decision.prevId>=0?prevStates+decision.prevId:nullptr);')+src[i:]
    key='    m_commonCtx.update<cpy>(scanInfo, prvState, *this);'
    once(key,gate('    remember(scanInfo,prvState);')+key)
    key='        m_gtxFracBitsArray[scanInfo.gtxCtxOffsetNext + (sumGt1 < (NGTXCTX - 1) ? sumGt1 : (NGTXCTX - 1))];'
    assert src.count(key)==2
    src=src.replace(key,key+'\n'+gate('      quote(scanInfo,sumNum,sumAbs1);'))
    return src
def install():
    old=R/'versions/H1/HHI';place=R/'active/HHI';lib=P('source/Lib/CommonLib')
    edited={str(lib/'E11Engine.cpp'),str(lib/'TypeDef.h'),str(lib/'E11/Mode.h'),str(lib/'DepQuant.cpp'),'source/App/EncoderApp/encmain.cpp'}
    for line in (old/'E11-SHA256SUMS').read_text().splitlines():
        h,s=line.split('  ',1);assert sha(old/s)==h
        dest=place/s;dest.parent.mkdir(exist_ok=True,parents=True)
        if s not in edited:
            if not dest.exists():shutil.copy2(old/s,dest)
            assert sha(dest)==h
            continue
        text=(old/s).read_text()
        if s.endswith('TypeDef.h'):
            text=text.replace('#ifndef JVET_BJUT_ATG_E11\n','''// H2. Search and emission are independently testable, no decoder feedback.
#ifndef JVET_BJUT_ATG_E11_SEARCH
#define JVET_BJUT_ATG_E11_SEARCH 1
#endif
#if JVET_BJUT_ATG_E11_SEARCH != 0 && JVET_BJUT_ATG_E11_SEARCH != 1
#error "SEARCH must be 0 or 1"
#endif
#ifndef JVET_BJUT_ATG_E11
''')
        elif s.endswith('/Mode.h'):
            text=text.replace('int encoderMode()', 'int requestedMode()').replace('!std::strcmp(x,"1")?1:-1;','!std::strcmp(x,"1")?1:limit&&JVET_BJUT_ATG_E11_SEARCH&&!std::strcmp(x,"3")?3:-1;')
            text=text.rstrip()[:-1]+'''inline int encoderMode(){int v=requestedMode();return v==3?0:v;}
inline bool activeDQ(){
  static const bool on=limit&&JVET_BJUT_ATG_E11_SEARCH&&requestedMode()>0;
  return on;
}
}
'''
        elif s.endswith('encmain.cpp'):
            text=text.replace('int e11profile=e11::encoderMode()','int e11profile=e11::requestedMode()')
            text=text.replace('  if(e11profile<0){',r'''  fprintf(stdout,"H2 DQ=%d syntax=%d\n",int(e11::activeDQ()),e11::encoderMode());
  if(e11profile<0){''')
        elif s.endswith('DepQuant.cpp'):text=dep(text)
        else:text=text.replace('revision[]="H1"','revision[]="H2"')
        if not dest.exists()or dest.read_text()!=text:write(dest,text)
    with (R/'build-H2.log').open('w')as fp:subprocess.run(['make','-j'],cwd=place,stdout=fp,stderr=fp,env=dict(clean(),HHI_JOBS='5'),check=True)
    inventory('H2',place)
def run():
    while not (R/'versions/H1/identity.json').is_file():time.sleep(3)
    if not(R/'versions/H2/identity.json').is_file():install()
if __name__=='__main__':run()
