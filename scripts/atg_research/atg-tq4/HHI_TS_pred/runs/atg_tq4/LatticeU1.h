#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <string>

// A map is a prefix-coded partition of CTUs. The selector at a leaf may
// depend on the candidate itself; it is evaluated only after recovering magnitudes.
namespace tq4u {
inline bool enabled(const CodingStructure& cs) {
  return cs.sps->m_tq4U1 && cs.slice->isIntra() && cs.slice->m_depQuantEnabledIdc==1 &&
    !cs.slice->m_explicitScalingListUsed && !cs.slice->m_signDataHidingEnabledFlag &&
    cs.sps->m_bitDepths[ChannelType::LUMA]==10 && cs.sps->getMaxLog2TrDynamicRange(ChannelType::LUMA)==15 &&
    cs.pps->getNumTiles()==1 && cs.pps->m_numSlicesInPic<=1;
}
template<class Read>
inline void parse(CodingStructure&cs,Read read) {
  const int w=cs.pcv->widthInCtus,h=cs.pcv->heightInCtus;
  auto&map=cs.picture->m_tq4Flags;
  CHECK(w<=0||h<=0||map.size()!=size_t(w)*h,"TQ4-U1 invalid picture dimensions");
  auto node=[&](auto&self,int x,int y,int a,int b)->void{
    int id=0;
    if(read(1)){
      if(!read(1)){
        CHECK(a<=1&&b<=1,"TQ4-U1 impossible split");
        if(a>=b){self(self,x,y,a/2,b);self(self,x+a/2,y,a-a/2,b);}
        else {self(self,x,y,a,b/2);self(self,x,y+b/2,a,b-b/2);}
        return;
      }
      int kind=read(3);
      CHECK(kind==4,"TQ4-U1 reserved projection");
      id=kind<6?1+kind:7+16*(kind-6)+read(4);
    }
    for(int j=y;j<y+b;j++)for(int i=x;i<x+a;i++)map[j*w+i]=uint8_t(id);
  };
  node(node,0,0,w,h);
}
inline void prepare(CodingStructure&cs) {
  auto &bits=cs.picture->m_tq4Plan;
  bits.clear();
  std::ifstream f("tq4-u1.plan");
  if(f){
    char v;
    while(f>>v){
      CHECK((v!='0'&&v!='1')||bits.size()>=11*cs.picture->m_tq4Flags.size(),"TQ4-U1 invalid plan");
      bits.push_back(v);
    }
    CHECK(!f.eof(),"TQ4-U1 plan read failure");
  }else bits="111100001"; // root, participation split: identity / entry
  size_t i=0;
  parse(cs,[&](int n){int x=0;while(n--){CHECK(i>=bits.size(),"TQ4-U1 truncated plan");x=2*x+bits[i++]-'0';}return x;});
  CHECK(i!=bits.size(),"TQ4-U1 unused plan bits");
  fprintf(stderr,"TQ4-U1 plan %s (%zu bits) POC %d\n",f.is_open()?"supplied":"default",bits.size(),cs.slice->m_poc);
}
inline int profile(const TransformUnit&tu,CompID c,const QpParam&qp) {
  if(c!=COMP_Y || !enabled(*tu.cs) || tu.mtsIdx[c]==MtsType::SKIP)return 0;
  const auto&b=tu.blocks[c];
  if(b.width<4||b.width>32||b.height<4||b.height>32||qp.Qp(false)<0||qp.Qp(false)>75)return 0;
  return tu.cs->picture->m_tq4Flags[CU::getCtuAddr(*tu.cu)];
}
inline int step(const TransformUnit&tu,const QpParam&qp) {
  int q=qp.Qp(false)+1,m=TU::needsSqrt2Scale(tu,COMP_Y);
  int a=g_invQuantScales[m][q%6],s=7+m-getTransformShift(10,tu.blocks[COMP_Y].size(),15)-q/6;
  return s>0?(a+(1<<(s-1)))>>s:a*(1<<(-s));
}
struct Moment {
  int64_t energy=0,L1=0,L2=0;
  int count=0,lead=0,span=0;
  void put(int level,int y,int j){
    L1+=level; L2+=int64_t(level)*level; energy+=int64_t(y)*y;
    ++count;
    if(j>=span){span=j+1;lead=y;}
  }
  int route(int id) const {
    if(id<7)return id;
    const bool upper=id<23?L1*L1>=4*L2:span>=8;
    int val=(id-7)%16;
    int tag=upper?val%4:val/4;
    return tag==3?6:tag;
  }
  int point(int code,int g,int x,bool first)const{
    if(!code||!energy)return x;
    const int d=(g+4)>>3;
    int y=x-(first?d:0);
    if(code==2||code==6)y+=int((int64_t(d)*lead*x+energy/2)/energy);
    if(code==3)y+=(d+count/2)/count;
    if(code==4&&!first)y+=(g+8)>>4;
    if(code==6&&!first)y+=(g+16)>>5;
    return std::clamp(y,1,32767);
  }
};
inline void restore(const TransformUnit&tu,CompID c,const QpParam&qp,TCoeff*v,const ScanElement*scan,int last) {
  int id=profile(tu,c,qp);
  if(!id||last<0)return;
  const TCoeff* q=tu.getCoeffs(c).buf;
  Moment m;
  for(int j=0;j<=last;j++){const int p=scan[j].idx;if(q[p])m.put(std::abs(q[p]),std::abs(v[p]),j);}
  const int route=m.route(id),g=step(tu,qp);
  if(!route)return;
  for(int j=0;j<=last;j++){
    const int p=scan[j].idx;
    if(v[p]) v[p]=(v[p]<0?-1:1)*m.point(route,g,std::abs(v[p]),j==last);
  }
}
}
