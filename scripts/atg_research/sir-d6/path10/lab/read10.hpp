#pragma once
#include "context10.hpp"
namespace context10{
inline void start10(const CodingUnit& c){
 blank();auto&u=now;u.step=1;u.qp=16+c.slice->m_iSliceQp;u.dq=c.slice->m_depQuantEnabledIdc;u.layer=c.slice->m_uiTLayer;
 if(CU::isIntra(c)){
  if(c.Y().valid()&&isLuma(c.chType)){
   if(c.bdpcmMode[0]!=BdpcmMode::NONE)u.pred=1;
   else if(c.mipFlag){u.pred=2;u.sub=c.mipTransposedFlag;u.idx=c.intraDir[ChannelType::LUMA];}
   else if(c.dimdFlag)u.pred=3;
   else if(c.timdFlag){u.pred=4;u.sub=c.timdSadFlag;}
   else if(c.eipFlag)u.pred=5;
   else if(c.sgpm)u.pred=6;
   else{
    u.pred=c.multiRefIdx?7:c.mpmFlag?(!c.lumaModeIdx?8:9):c.secondMpmFlag?10:11;u.sub=c.multiRefIdx;
    u.idx=c.lumaModeIdx;if(u.pred==8)u.detail=unsigned(c.plDir);
   }
  }else u.pred=12;
  if(c.blocks[COMP_Cb].valid()){
   u.chroma=c.intraDir[ChannelType::CHROMA];
   u.aux=c.dimdChromaFlag?1:c.idxNonLocalCCP?2:c.decDerivedCcpMode?3:0;
  }
 }else if(CU::isIBC(c)){u.pred=13;u.sub=c.mergeFlag;}
 else if(c.mergeFlag){
  u.pred=c.geoFlag?14:c.ciipFlag?15:c.mmvdMergeFlag?16:c.affine?17:c.bmMergeFlag?18:19;
  if(u.pred>=17)u.idx=c.mergeIdx;
  u.sub=c.regularMergeFlag;u.extra=c.oppositeLicFlag;u.aff=c.affine;
 }else{
  u.pred=19+c.interDir;u.sub=c.imv;u.aff=c.affine;u.extra=c.licFlag;u.detail=c.bcwIdx;
  unsigned h=0,v=0;
  for(int k=0;k<2;k++)if(c.interDir&(1<<k)){
   auto d=c.affine?c.mvdAffi[k][0]:c.mvd[k];
   h+=unsigned(std::abs(d.getHor()));v+=unsigned(std::abs(d.getVer()));
   u.idx=uint8_t(u.idx+1+c.refIdx[k]);u.aux|=(int(c.mvpIdx[k])&1)<<k;
  }
  u.dh=lg(h);u.dv=lg(v);
 }
}
inline void entry10(const TransformUnit&t){
 auto&u=now;u.step=2;u.sbt=t.cu->sbtInfo;u.mask=u.joint=u.plane=u.skip=0;
 for(int k=0;k<3;k++){u.end[k]=0;u.nst[k]=0;}
 dirty=true;
}
inline void pos10(const TransformUnit&t,CompID comp){
 auto&u=now;u.step=3;u.plane=1+int(comp);u.joint=t.jointCbCr;
 for(int k=0;k<3;k++)if(t.blocks[k].valid()&&t.cbf[k])u.mask|=1<<k;
 u.qp=16+t.cu->qp;dirty=true;
}
inline void ready10(const TransformUnit&t){
 auto&u=now;u.step=4;u.plane=u.mask=u.skip=0;u.joint=t.jointCbCr;
 for(int k=0;k<3;k++){
  if(!t.blocks[k].valid()||!t.cbf[k]||(k==COMP_Cr&&t.jointCbCr==3))continue;
  u.mask|=1<<k;u.nst[k]=int(t.mtsIdx[k]);
  if(t.mtsIdx[k]==MtsType::SKIP)u.skip|=1<<k;
  if(t.mtsIdx[k]!=MtsType::SKIP||t.cs->slice->m_tsResidualCodingDisabledFlag)u.end[k]=t.lastPos[k]+1;
 }
 u.qp=16+t.cu->qp;dirty=true;
}
inline void plane10(CompID c){now.step=5;now.plane=1+int(c);dirty=true;}
inline void sign10(const TransformUnit&t){now.step=6;now.plane=0;if(now.mask&1)now.nst[0]=int(t.mtsIdx[0]);dirty=true;}
}
