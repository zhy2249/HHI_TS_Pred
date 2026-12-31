#pragma once
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include <array>
#include <cstdint>
#include <algorithm>
namespace orbit {
using Cell=std::array<uint8_t,24>;
using Geo=std::array<uint8_t,80>;
inline unsigned bits0(unsigned x){return x?32-__builtin_clz(x):0;}
inline void contact(uint8_t *x,const CodingUnit *p,const Partitioner &part){
 if(!p)return;
 auto& u=*p;
 auto ch=part.chType;
 const auto &a=u.block(ch);
 const bool intra=CU::isIntra(u),ibc=CU::isIBC(u),inter=CU::isInter(u);
 const auto type=!inter?(ibc?2:(intra?1:3)):4;
 x[0]=type;x[1]=u.skip;x[2]=(inter||ibc)?u.mergeFlag:0;
 x[3]=inter?int(u.affine)+2*int(u.geoFlag):0;
 x[4]=u.qtDepth;x[5]=u.btDepth;x[6]=u.mtDepth;x[7]=u.depth;
 x[8]=1+unsigned(CU::getSplitAtDepth(u,part.currDepth));
 x[9]=1+unsigned(CU::getSplitAtDepth(u,u.depth?u.depth-1:0));
 x[10]=intra?int(u.mipFlag)+2*int(u.dimdFlag)+4*int(u.timdFlag):0;
 x[11]=int(intra?1:ibc?2:u.skip?3:u.mergeFlag?4:5);
 if(u.skip||!u.firstTU)return;
 const auto &t=*u.firstTU;const CompID comp=ch==ChannelType::LUMA?COMP_Y:COMP_Cb;
 if(!t.blocks[comp].valid()||!TU::getCbf(t,comp))return;
 const auto &b=t.blocks[comp];auto data=t.getCoeffs(comp);
 unsigned count=0,peak=0,ac=0,total=0,mask=0;
 for(int j=0;j<std::min<int>(4,b.height);j++)for(int i=0;i<std::min<int>(4,b.width);i++){
    const unsigned m=std::abs(data.at(i,j));
    if(m){++count;peak=std::max(peak,m);total+=m;ac+=(i+j>0);mask|=1u<<(i+j);}
 }
 x[12]=1+bits0(std::abs(data.at(0,0)));x[13]=count+1;x[14]=ac+1;x[15]=bits0(total)+1;
 x[16]=bits0(peak)+1;x[17]=mask;x[18]=bits0(b.area());x[19]=int(t.mtsIdx[comp]==MtsType::SKIP)+1;
 x[20]=total?1+64*peak/total:0;
 x[21]=bits0(a.area());x[22]=t.depth+1;x[23]=count?1+std::min(63u,total/count):0;
}
inline void observe(Geo&z,const CodingUnit*l,const CodingUnit*a,const Partitioner&part){
 z={};contact(z.data(),l,part);contact(z.data()+24,a,part);
 const int f[]={0,1,2,3,4,5,6,7,11,12,13,14,15,16,18,19};
 for(int j=0;j<16;j++){
    int u=z[f[j]],v=z[24+f[j]];
    z[48+j]=u+v;z[64+j]=std::abs(u-v);
 }
}
}
