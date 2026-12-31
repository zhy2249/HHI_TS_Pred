from ref import *
old=E
import shutil
W=R.parents[1];P0=R/'U1/HHI'
def edit(path,key,value):
    s=(W/path).read_text()
    assert s.count(key)==1
    f=P0/path
    s=s.replace(key,value)
    if f.read_text()!=s:f.write_text(s)
def main():
    if not (P0/'source').exists():
        P0.mkdir(exist_ok=True,parents=True)
        for q in ['cfg','source','thirdparty','cmake','models','tests']:shutil.copytree(W/q,P0/q)
        for q in ['CMakeLists.txt','CMakePresets.json','README.md','COPYING']:shutil.copyfile(W/q,P0/q)
        shutil.copyfile(old.parents[1]/'Makefile',P0/'Makefile')
        (P0/'scripts').mkdir(exist_ok=True)
        for q in (W/'scripts').glob('ts_*test.cpp'):shutil.copyfile(q,P0/'scripts'/q.name)
    edit('source/Lib/CommonLib/TypeDef.h','#define CABAC_RETRAINED_INIT 1','''#define CABAC_RETRAINED_INIT 1

// Independent TQ4-U1 joint reconstruction cells and picture map.
#ifndef JVET_BJUT_TQ4_U1
#define JVET_BJUT_TQ4_U1 1
#endif
#if JVET_BJUT_TQ4_U1 != 0 && JVET_BJUT_TQ4_U1 != 1
#error "JVET_BJUT_TQ4_U1 must be 0 or 1"
#endif''')
    edit('source/Lib/CommonLib/SequenceParameterSet.h','struct SPS\n{','struct SPS\n{\n#if JVET_BJUT_TQ4_U1\n  bool m_tq4U1 { false };\n#endif')
    edit('source/Lib/EncoderLib/EncLib.cpp','  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;','''  sps.m_depQuantEnabledFlag = m_encCfg.m_DepQuantEnabledIdc > 0;
#if JVET_BJUT_TQ4_U1
  sps.m_tq4U1 = sps.m_depQuantEnabledFlag;
#endif''')
    def change(file,pairs):
        t=(W/file).read_text()
        for u,v in pairs:
            assert t.count(u)==1,u
            t=t.replace(u,v)
        if (P0/file).read_text()!=t:(P0/file).write_text(t)
    a='  // Other SPS extension flags checked here.'
    b='        switch (SPSExtensionFlagIndex(i))'
    change('source/Lib/EncoderLib/VLCWriter.cpp',[(a,a+'''
#if JVET_BJUT_TQ4_U1
  sps_extension_flags[7]=pcSPS->m_tq4U1;
#endif'''),(b,'''#if JVET_BJUT_TQ4_U1
        if(i==7){
          xWriteCode(0xD4B1,16,"tq4_u1");
          fprintf(stderr,"TQ4-U1 encoder SPS D4B1\\n");
          continue;
        }
#endif
'''+b)])
    f='  xReadFlag(uiCode, "sps_extension_present_flag");'
    change('source/Lib/DecoderLib/VLCReader.cpp',[(f,'''#if JVET_BJUT_TQ4_U1
  pcSPS->m_tq4U1=false;
#endif
'''+f),(b,'''        if(i==7){
#if JVET_BJUT_TQ4_U1
          CHECK(bSkipTrailingExtensionBits, "ambiguous TQ4-U1 profile");
          xReadCode(16,uiCode,"tq4_u1");
          CHECK(uiCode!=0xD4B1,"unknown TQ4-U1 profile");
          pcSPS->m_tq4U1=true;
          fprintf(stderr,"TQ4-U1 decoder SPS D4B1\\n");
          continue;
#else
          THROW("unavailable experimental profile");
#endif
        }
'''+b)])
    macro='#if JVET_BJUT_TQ4_U1\n'
    def after(file,a,b):edit('source/Lib/'+file,a,a+'\n'+macro+b+'\n#endif')
    after('CommonLib/Picture.h','  int               m_ctuNums;', '  std::vector<uint8_t> m_tq4Flags;\n  std::string m_tq4Plan;')
    after('CommonLib/Picture.cpp','  m_cs->pcv                 = pps.pcv;', '  m_tq4Flags.assign(m_cs->pcv->sizeInCtus, 0);\n  m_tq4Plan.clear();')
    for n in ('EncoderLib/EncCu','EncoderLib/CABACWriter','DecoderLib/CABACReader'):
        f='source/Lib/'+n+'.cpp'
        a='  CUCtx           cuCtx(qps[ChannelType::LUMA]);'
        if 'EncCu'in n:
            a='  R13SearchDiagnostic::CtuScope r13CtuTrace(cs,area,ctuRsAddr,m_CABACEstimator->getCtx());'
            op='tq4u::prepare(cs);'
        elif 'Writer'in n:
            op='''{
    CHECK(cs.picture->m_tq4Plan.empty(),"TQ4-U1 plan not ready");
    for(char bit:cs.picture->m_tq4Plan)m_binEncoder.encodeBinEP(bit-'0');
  }'''
        else:
            op='''tq4u::parse(cs,[&](int n){int x=0;while(n--)x=2*x+int(m_binDecoder.decodeBinEP());return x;});'''
        key='#include "'+n.split('/')[1]+'.h"'
        change(f,[(key,key+'\n'+macro+'#include "CommonLib/LatticeU1.h"\n#endif'),(a,macro+'  if(ctuRsAddr==0 && tq4u::enabled(cs)) '+op+'\n#endif\n'+a)])
    file='source/Lib/CommonLib/DepQuant.cpp'
    t=(W/file).read_text()
    def once(k,v):
        nonlocal t
        assert t.count(k)==1,k
        t=t.replace(k,v)
    once('namespace DQIntern\n{',macro+'#include "LatticeU1.h"\n#endif\n\nnamespace DQIntern\n{')
    k='    state = int((stateTransTab >> ((state << 3) + ((level & 1) << 2))) & 15);\n  }'
    once(k,k+'''
#if JVET_BJUT_TQ4_U1
  tq4u::restore(tu,compID,cQP,tCoeff,scan,lastScanIdx);
#endif''')
    k='  //===== find best path ====='
    once(k,k+'''
#if JVET_BJUT_TQ4_U1
  // Each terminal keeps its own payload. Reprice that payload in its own
  // synthesis geometry, retaining the zero path at cost zero.
  const int cellId=tq4u::profile(tu,compID,cQP);
  auto adjust=[&](int end)->int64_t{
    int levels[1024],magnitudes[1024];
    int count=0,id=end;
    while(id>=0 && count<=firstTestPos){
      if(id>=8)return 0;
      auto d=m_trellis[count*8+id];
      if(d.absLevel<0)return 0;
      levels[count++]=d.absLevel;
      id=d.prevId;
    }
    if(id!=-1||!count)return 0;
    const int q=cQP.Qp(false)+1,norm=TU::needsSqrt2Scale(tu,COMP_Y);
    const int tr=getTransformShift(10,area.size(),15),sh=7+norm-tr-q/6;
    auto scale=[&](int k)->int64_t{
      int64_t a=int64_t(k)*g_invQuantScales[norm][q%6];
      return sh>0?(a+(1LL<<(sh-1)))>>sh:a*(1LL<<(-sh));
    };
    tq4u::Moment m;
    int state=0;
    for(int j=count-1;j>=0;j--){
      int a=levels[j];
      if(a){
        int k=2*a-(state&1),z=k<64?coeffShiftArray[k]:0;
        auto y=((1024-z)*scale(k)+z*scale(k+1))>>10;
        int v=int(std::min<int64_t>(32767,y));
        magnitudes[j]=v;
        m.put(a,v,j);
      }
      state=((state&1)<<1)^((state>>1)^(a&1));
    }
    const int mode=m.route(cellId),g=int(scale(1));
    if(!mode)return 0;
    int64_t diff=0;
    for(int j=0;j<count;j++)if(levels[j]){
      const int pos=tuPars.m_scanId2BlkPos[j].idx;
      const int a=magnitudes[j],b=m.point(mode,g,a,j==m.span-1);
      diff+=int64_t(b-a)*(b+a-2LL*std::abs(tCoeff[pos]));
    }
    return std::llround(diff*std::ldexp(1.,SCALE_BITS+norm-2*tr)/lambda);
  };
#endif''')
    k='    int64_t pathCost = m_trellis[stateId].rdCost;'
    once(k,k+'''
#if JVET_BJUT_TQ4_U1
    if(cellId&&numStates==4&&pathCost<(int64_t(1)<<50))pathCost+=adjust(stateId);
#endif''')
    dst=P0/file
    if dst.read_text()!=t:dst.write_text(t)
    dst=P0/'source/Lib/CommonLib/LatticeU1.h'
    if not dst.exists() or sha(dst)!=sha(R/'LatticeU1.h'):shutil.copyfile(R/'LatticeU1.h',dst)
if __name__=='__main__':main()
