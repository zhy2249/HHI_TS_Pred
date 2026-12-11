// Research-only arithmetic mirror. No second quantization or reconstruction.
#pragma once
#include "EncoderLib/BinEncoder.h"
#include "CommonLib/BitStream.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <string>
#ifdef TS_R78_RATE
#include "ts_r78_account.h"
#endif

namespace TsWire
{
#if defined(TS_WIRE_R76)
inline constexpr std::array<unsigned,2> policies={0,28};
#elif defined(TS_WIRE_R66)
inline constexpr std::array<unsigned,8> policies={0,4,8,12,16,20,24,28};
#elif defined(TS_WIRE_R42) || defined(TS_WIRE_R44) || defined(TS_WIRE_R45) || defined(TS_WIRE_R48) || defined(TS_WIRE_R61) || defined(TS_WIRE_R62)
inline constexpr std::array<unsigned,4> policies={0,4,8,12};
#elif defined(TS_WIRE_R27) || defined(TS_WIRE_R28)
inline constexpr std::array<unsigned,6> policies={0,3,4,8,12,15};
#elif defined(TS_WIRE_R26) || defined(TS_WIRE_R30) || defined(TS_WIRE_R40)
inline constexpr std::array<unsigned,4> policies={0,3,4,7};
#else
inline constexpr std::array<unsigned,4> policies={0,1,2,3};
#endif
inline unsigned signScope(bool luma)
{
#ifdef TS_WIRE_R66
  (void)luma;return 4;
#else
  return luma?4:8;
#endif
}
struct Arm
{
  OutputBitstream bits;
#ifdef TS_R78_RATE
  TsR78::Coder coder;TsR78::Audit audit;
#else
  BinEncoder_Std coder;
#endif
  void start()
  {
    bits.clear();coder.init(&bits);coder.reset(26,I_SLICE);
#ifdef TS_R78_RATE
    audit.reset();
#endif
    static_cast<CtxStore<BinProbModel_Std>&>(static_cast<Ctx&>(coder))[0].setAdaptRateWeight(18);
  }
  void regular(unsigned p,unsigned value,unsigned family=0)
  {
    auto &m=static_cast<CtxStore<BinProbModel_Std>&>(static_cast<Ctx&>(coder))[0];
    m.setStateUsed({uint16_t(p),uint16_t(p)});
#ifdef TS_R78_RATE
    auto old=audit.before(coder);unsigned lps=m.getLPS(old.range),width=value==m.mps()?old.range-lps:lps;
    unsigned fractional=m.estFracBits(value);
#else
    (void)family;
#endif
    coder.encodeBin(value,0);
#ifdef TS_R78_RATE
    audit.actual(coder,old,family,width,value,fractional);
#endif
  }
};
struct Trace
{
  std::array<Arm,policies.size()> arms;
  bool active=false,withheld=false;
  unsigned offset=0,count=0,expectedId=0,expectedState=0,nextState=0,scope=0;
  uint64_t regs=0,eps=0,terms=0,changed=0;
  std::string root;
  void start(InputBitstream &input)
  {
    CHECK(active && (regs || eps || terms),"Arithmetic mirror restarted before termination");
    const char *dir=std::getenv("TS_WIRE_DIR");
    CHECK(!dir,"Missing private entropy output directory");
    root=dir;active=true;offset=input.getByteLocation();scope=0;withheld=false;
    regs=eps=terms=changed=0;
    for(auto &a:arms) { a.start(); }
  }
  void offer(unsigned mask,unsigned id,unsigned base,unsigned replacement)
  {
    CHECK(scope || !active || mask==0,"Overlapping arithmetic override");
    scope=mask;expectedId=id;expectedState=base;nextState=replacement;
  }
  void defer(unsigned mask,unsigned id,unsigned base)
  {
    offer(mask,id,base,base);withheld=true;
  }
  void insert(unsigned mask,unsigned state,unsigned bit)
  {
    CHECK(!active || scope,"Delayed sign outside CTU arithmetic interval");
    for(unsigned i=0;i<arms.size();++i)if(policies[i]&mask)arms[i].regular(state,bit
#ifdef TS_R78_RATE
      ,TsR78::signs
#endif
    );
  }
  void regular(unsigned id,unsigned p,unsigned value)
  {
    CHECK(!active || (scope && (id!=expectedId || p!=expectedState)),"Mirror context did not match the real decoder");
    ++regs;changed+=scope!=0;
    for(unsigned mask=0;mask<arms.size();++mask)
      if(!withheld || !(policies[mask]&scope))arms[mask].regular((policies[mask]&scope)?nextState:p,value
#ifdef TS_R78_RATE
        ,TsR78::family(id)
#endif
      );
    scope=0;withheld=false;
  }
  void ep(unsigned value,unsigned n)
  {
    CHECK(scope || !active,"Unexpected EP in an offered regular bin");
    eps+=n;
    if(n)for(auto &a:arms){
#ifdef TS_R78_RATE
      auto old=a.audit.before(a.coder);
#endif
      a.coder.encodeBinsEP(value,n);
#ifdef TS_R78_RATE
      a.audit.actual(a.coder,old,TsR78::ep,old.range,value,n*32768,n,true);
#endif
    }
  }
  void term(unsigned bit)
  {
    CHECK(scope || !active,"Unexpected termination");
    ++terms;for(auto &a:arms){
#ifdef TS_R78_RATE
      auto old=a.audit.before(a.coder);
#endif
      a.coder.encodeBinTrm(bit);
#ifdef TS_R78_RATE
      a.audit.actual(a.coder,old,TsR78::term,bit?2:old.range-2,bit,BinProbModel_Std::estFracBitsTrm(bit));
#endif
    }
  }
  void align()
  { CHECK(!active,"Alignment outside entropy segment");for(auto &a:arms){
#ifdef TS_R78_RATE
      auto old=a.audit.before(a.coder);
#endif
      a.coder.align();
#ifdef TS_R78_RATE
      a.audit.actual(a.coder,old,TsR78::align,256,0,0);
#endif
    } }
  void finish(InputBitstream &input)
  {
    CHECK(!active || scope || !terms,"Missing entropy termination");
    for(unsigned i=0;i<arms.size();++i){auto &a=arms[i];
#ifdef TS_R78_RATE
      auto old=a.audit.before(a.coder);
#endif
      a.coder.finish();a.bits.writeByteAlignment();
#ifdef TS_R78_RATE
      a.audit.finish(count,policies[i],old.bits,old.range,unsigned(a.bits.getFifo().size()));
#endif
    }
    const auto &native=arms[0].bits.getFifo();
    const auto &fifo=input.getFifo();
    CHECK(offset>input.getByteLocation() || input.getByteLocation()>fifo.size() ||
          native.size()!=input.getByteLocation()-offset ||
          !std::equal(native.begin(),native.end(),fifo.begin()+offset),"Native CABAC mirror bytes differ");
    std::fprintf(stderr,"WIRE_SEG %u %u %zu %llu %llu %llu",count,offset,native.size(),
            (unsigned long long)regs,(unsigned long long)eps,(unsigned long long)changed);
    for(unsigned mask=0;mask<arms.size();++mask)
    {
      const auto &bytes=arms[mask].bits.getFifo();
      char name[64];std::snprintf(name,sizeof(name),"/segment_%06u_m%u.bin",count,policies[mask]);
      std::ofstream f(root+name,std::ios::binary);f.write(reinterpret_cast<const char*>(bytes.data()),bytes.size());
      CHECK(!f,"Cannot write bounded entropy segment");
      std::fprintf(stderr," %zu",bytes.size());
    }
    std::fputc('\n',stderr);++count;active=false;
  }
};
inline thread_local Trace trace;
} // namespace TsWire
