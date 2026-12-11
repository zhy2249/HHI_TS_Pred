#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/TsTerminalSign.h"
#include <array>
#include <cstdio>
#include <map>
namespace TsR52Final
{
struct Data
{
  struct Sum{int64_t n=0,valid=0,eligible=0,aligned=0,changed=0,hides=0,trellis=0,paid=0,alignedPaid=0,edits=0;};
  std::map<std::array<int,4>,Sum> rows;
  void commit(const TransformUnit &tu,CompID c,const Ctx &ctx,unsigned n,unsigned gt)
  {
    if(!TsTerminalSign::observing() || !tu.cu->slice->m_depQuantEnabledIdc || tu.jointCbCr ||
       tu.cu->slice->m_signDataHidingEnabledFlag || !TU::getDelayedSignCoding(tu,c) || !n)return;
    const auto &t=tu.terminalTrial[c];const auto q=tu.getCoeffs(c);const int last=tu.lastPos[c],amp=std::abs(int(q.at(0,0)));
    const bool eligible=amp>0 && last>0;
    auto &v=rows[{tu.cu->slice->m_poc,int(c),int(tu.cu->slice->m_depQuantEnabledIdc),int(eligible)}];++v.n;
    if(!t.valid)return;
    CoeffCodingContext g(tu,c,false,tu.cu->getBdpcmMode(c));
    uint64_t hash=14695981039346656037ULL;int st=0;
    for(int i=0;i<=last;++i)hash=TsTerminalSign::mix(hash,q.buf[g.blockPos(i)]);
    for(int i=last;i>=0;--i){int a=std::abs(int(q.buf[g.blockPos(i)]));st=(g_stateTransTab[t.mode]>>((st<<3)+((a&1)<<2)))&15;}
    CHECK(t.last!=last || t.signature!=hash || t.anchor!=st || bool(t.anchorHidden)!=eligible ||
          (amp>0 && t.sourceNegative!=(q.at(0,0)<0)),"R52 selected TU lost its DQ path identity");
    ++v.valid;v.eligible+=eligible;v.hides+=t.testHidden;v.changed+=t.test!=t.anchor;v.trellis+=t.testCost-t.anchorCost;
    v.edits+=t.edits.size();
#if JVET_BJUT_TS_R53_AUDIT
    uint32_t actualPrice=0;bool originalBypass=false;
#endif
    if(eligible)
    {
      const auto a=TU::getSignPredArea(tu,c);unsigned rank=0;
      for(unsigned y=0;y<a.height;++y)for(unsigned x=0;x<a.width;++x)
        rank+=(x||y) && std::abs(int(q.at(x,y)))>=amp;
      const uint8_t *flags=tu.getSignsPredArea(c);
      uint32_t price=32768;
      if(rank<n)
      {
        const auto &set=Ctx::SignPredFlag[to_underlying(toChannelType(c))];
        unsigned id=set((CU::isIntra(*tu.cu)?0:2)+unsigned(rank<gt));
        auto m=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
        for(unsigned i=rank<gt?0:gt;i<rank;++i)m.update(flags[i]);
        price=m.estFracBits(flags[rank]);
      }
#if JVET_BJUT_TS_R53_AUDIT
      actualPrice=price;originalBypass=rank>=n;
#endif
      const bool aligned=TsTerminalSign::signBit(t.mode,st)==t.sourceNegative;
      v.aligned+=aligned;v.paid+=price;v.alignedPaid+=aligned?price:0;
    }
#if JVET_BJUT_TS_R53_AUDIT
    CHECK(bool((t.maskAll>>st)&1)!=eligible || bool((t.maskBypass>>st)&1)!=originalBypass || t.relative[st]!=0,
          "terminal masks do not reproduce the committed native sign");
    const auto &block=tu.blocks[c];
    std::fprintf(stderr,"R53_Q %d %d %d %d %u %u %d %d %d %d %u %u %u %u %d",tu.cu->slice->m_poc,int(c),int(t.mode),
      int(CU::isIntra(*tu.cu)),block.width,block.height,int(st),int(t.sourceNegative),int(t.silence),n,
      unsigned(t.maskAll),unsigned(t.maskBypass),actualPrice,unsigned(t.last),int(t.anchorDC));
    for(int k=0;k<(t.mode==1?4:8);++k)std::fprintf(stderr," %d",t.relative[k]);
    std::fputc('\n',stderr);
#endif
    if(t.test!=t.anchor)
    {
      const auto &a=tu.blocks[c];
      std::fprintf(stderr,"R52_EDIT %d %d %d %d %u %u %d %d %d %llu %zu",tu.cu->slice->m_poc,int(c),a.x,a.y,a.width,a.height,
        int(t.anchor),int(t.test),int(t.testHidden),(unsigned long long)t.signature,t.edits.size());
      for(const auto &e:t.edits)std::fprintf(stderr," %d %d",e.first,e.second);
      std::fputc('\n',stderr);
    }
  }
  ~Data(){for(const auto &kv:rows){const auto &k=kv.first;const auto &v=kv.second;
    std::fprintf(stderr,"R52_FINAL %d %d %d %d %lld %lld %lld %lld %lld %lld %lld %lld %lld %lld\n",
      k[0],k[1],k[2],k[3],(long long)v.n,(long long)v.valid,(long long)v.eligible,(long long)v.aligned,(long long)v.changed,
      (long long)v.hides,(long long)v.trellis,(long long)v.paid,(long long)v.alignedPaid,(long long)v.edits);}}
};
inline thread_local Data data;
}
