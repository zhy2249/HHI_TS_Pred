#pragma once
// Observation only.  Coordinates and signal classes available before split and residual.
#include "CommonLib/Picture.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Atg83Observe.h"
#include <cstdlib>
#include <cstdio>
namespace Land {
struct Packet {uint32_t frame, tick, kind, x, y, w, h, channel; uint16_t f[112];};
static_assert(sizeof(Packet)==256);
inline thread_local unsigned events=0,frame=0;
inline void record(const Packet&v){
    static FILE* f=std::fopen(std::getenv("E9_LAND"),"wb");
    std::fwrite(&v,sizeof(v),1,f);
}
inline void ref(const CodingStructure &cs,const Partitioner &part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra() || !sl.m_numRefIdx[RPL0])return;
  auto *p=sl.getRefPic(RPL0,0);
  if(!p||p->isRefScaled(cs.pps))return;
  const auto v=p->getRecoBuf(COMP_Y);
  const auto &rect=part.currArea().Y();
  int x=rect.x,y=rect.y,w=rect.width,h=rect.height;
  if(x<0||y<0||x+w>int(v.width)||y+h>int(v.height))return;
  const auto *other=sl.m_numRefIdx[RPL0]>1 ? sl.getRefPic(RPL0,1):nullptr;
  if(other && other->isRefScaled(cs.pps))other=nullptr;
  auto b1=other?other->getRecoBuf(COMP_Y):CPelBuf(v);
  if (v.width!=b1.width||v.height!=b1.height)return;
  unsigned sum=0,lo=65535,hi=0,dx=0,dy=0,dmax=0,peak=0,delta=0,curv=0;
  unsigned grad[4]{},step[4]{},splits[4]{};
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
    const int xx=x+((w*(2*i+1))>>3),yy=y+((h*(2*j+1))>>3);
    const auto *q=v.buf+yy*v.stride+xx;
    unsigned value=unsigned(q[0]);
    sum+=value;lo=std::min(lo,value);hi=std::max(hi,value);
    unsigned d=unsigned(std::abs(int(value)-b1.buf[yy*b1.stride+xx]));
    unsigned sx=std::abs(int(q[0])-q[xx?-1:1]),sy=std::abs(int(q[0])-q[yy?-v.stride:v.stride]);
    dx+=sx;dy+=sy;delta+=d;dmax=std::max(dmax,d);peak=std::max(peak,sx+sy);
    unsigned group=(i>>1)+2*(j>>1);grad[group]+=sx+sy;step[group]+=d;
    if(i&&j)curv+=std::abs(int(q[0])-q[-1]-q[-v.stride]+q[-1-v.stride]);
    if((i&1)&&(j&1)&&isLuma(part.chType)&&sl.m_sps->m_tempPartPredEnabledFlag&&p->m_cs&&p->m_cs->slice&&p->m_cs->area.Y().contains(Position(xx,yy)))
      splits[group]=p->m_cs->getQtDepthInfo(Position(xx,yy)).qtDepth+1;
  }
  t[0]=sum/16;t[1]=hi-lo;t[2]=dx;t[3]=dy;t[4]=dmax;t[5]=peak;t[6]=delta;t[7]=curv;
  t[8]=dx+dy;t[9]=std::max(dx,dy);t[10]=std::min(dx,dy);
  t[11]=64*dx/(dx+dy+1);t[12]=Atg83::bits(std::abs(sl.m_poc-p->m_poc));
  for(int j=0;j<3;j++){
    unsigned *z=j==0?grad:j==1?step:splits;
    unsigned high=*std::max_element(z,z+4),low=*std::min_element(z,z+4);
    unsigned i=13+j*6;
    t[i]=high;t[i+1]=low;t[i+2]=high-low;t[i+3]=std::abs(int(z[0]+z[1])-int(z[2]+z[3]));
    t[i+4]=std::abs(int(z[0]+z[2])-int(z[1]+z[3]));t[i+5]=(t[i+4]>t[i+3]);
  }
  t[31]=1;
}
inline void mode(uint16_t *t,const CodingUnit &u){
    t[0]=Atg83::typeOf(u);
    if(CU::isIntra(u)){
      t[1]=u.mipFlag;t[2]=u.multiRefIdx;t[3]=u.mpmFlag;t[4]=u.secondMpmFlag;
      t[5]=std::min(255u,unsigned(u.lumaModeIdx));t[6]=u.eipFlag;t[7]=u.timdFlag;
      t[8]=u.dimdFlag;t[9]=u.sgpm;t[10]=u.obicFlag;
      t[11]=unsigned(u.bdpcmMode[0]);t[12]=u.mipTransposedFlag;
      t[13]=std::min(255u,unsigned(u.intraDir[ChannelType::CHROMA]));
      t[14]=u.cccmFlag;t[15]=u.dimdChromaFlag;
    }else{
      t[1]=u.mergeFlag;t[2]=u.affine;t[3]=u.geoFlag;t[4]=u.regularMergeFlag;
      t[5]=u.mergeFlag?unsigned(u.mergeIdx):0;
      t[6]=u.mmvdMergeFlag;t[7]=u.ciipFlag;t[8]=u.bmMergeFlag;
      if(!u.mergeFlag&&!u.affine){
        t[9]=u.interDir;t[10]=u.imv;t[11]=u.bcwIdx;
        for(int i=0;i<2;i++)if(u.interDir&(1<<i)){
           const auto &x=u.mvd[i];t[12+2*i]=u.refIdx[i]+1;
           t[13+2*i]=Atg83::bits(unsigned(std::abs(x.getHor())+std::abs(x.getVer())));
        }
      }
    }
}
inline void edge(uint16_t *p,const CodingUnit *u,const CompArea &rect,ChannelType ch,unsigned ax){
    if(!u)return;
    const auto &a=u->block(ch);
    mode(p,*u);
    p[16]=1+u->qtDepth;p[17]=1+u->mtDepth;p[18]=1+u->depth;p[19]=u->btDepth+1;
    p[20]=u->qp+64;p[21]=1+u->skip;p[22]=1+u->rootCbf;
    p[23]=64+(ax?rect.x-a.x:rect.y-a.y);
    p[24]=std::min(255u,unsigned(u->splitSeries));
    const auto *tu=u->firstTU;
    if(u->skip||!tu||CU::isPLT(*u))return;
    for(int i=0;i<3;i++){
       auto comp=CompID(i);
       if(tu->blocks[comp].valid()&&TU::getCbf(*tu,comp)){
          p[25+i]=tu->mtsIdx[comp]==MtsType::SKIP?1:2+Atg83::bits(tu->lastPos[comp]+1);
       }
    }
    p[28]=1+unsigned(tu->mtsIdx[COMP_Y]);p[29]=tu->jointCbCr+1;
    p[30]=0;p[31]=u->sbtInfo;
}
inline void enter(CodingStructure&cs,Partitioner&part,const CodingUnit*l,const CodingUnit*u){
    const auto&rect=part.currArea().block(part.chType);
    Packet v{frame,events,1,unsigned(rect.x),unsigned(rect.y),rect.width,rect.height,unsigned(part.chType),{}};
    ref(cs,part,v.f);edge(v.f+32,l,rect,part.chType,0);edge(v.f+64,u,rect,part.chType,1);
    record(v);
}
inline void current(CodingUnit&u){
    Packet v{frame,events,2,0,0,0,0,0,{}};
    mode(v.f+96,u);record(v);
}
}
