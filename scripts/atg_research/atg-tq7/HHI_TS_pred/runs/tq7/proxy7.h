#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/BilateralFilter.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/TrQuant.h"
#include "pass7.h"
#include <cstdio>
namespace bill {
struct Holder{
  BilateralFilter bif;
  FILE *fp=nullptr;
  Holder(){bif.create();fp=std::fopen("rdo.bin","wb");if(!fp)std::abort();}
  ~Holder(){if(fp)std::fclose(fp);bif.destroy();}
};
inline void tap(TransformUnit&tu,const CPelBuf &pred,const CPelBuf &res,std::vector<Pel>&fw,std::vector<Pel>&inv,bool intra,bool act){
  if(!tq7::ok(tu))return;
  static Holder h;
  const auto &b=tu.blocks[COMP_Y];auto&cs=*tu.cs;
  int w=b.width,d=b.height,n=w*d;Pel p[1024],r[1024],z[1024];PelBuf pr(p,b),rr(r,b),zz(z,b);
  auto ref=cs.slice->m_pic->getRecoBuf(b);
  auto aux=cs.getRecoBuf(tu.cu->blocks[COMP_Y]);
  const bool B=cs.pps->m_BIF&&h.bif.getApplyBIF(tu,COMP_Y);
  pr.copyFrom(pred);rr.copyFrom(res);
  auto cl=cs.slice->clpRng(COMP_Y);
  if(intra){
     zz.reconstruct(pr,rr,cs.slice->setNewClipRange(true,&fw,COMP_Y));
     if(act)zz.rspSignal(inv);
     if(B)h.bif.bilateralFilterRDOdiamond5x5(COMP_Y,zz,zz,zz,tu.cu->qp,ref,aux,cl,tu,true,act,act?&inv:nullptr);
     for(int i=0;i<n;i++)r[i]=(act?fw[std::clamp(int(z[i]),0,1023)]:z[i])-p[i];
  }else if(B){
     // Match inter search, which passes the picture-domain prediction before any luma lookup.
     h.bif.bilateralFilterRDOdiamond5x5(COMP_Y,rr,pr,rr,tu.cu->qp,ref,aux,cl,tu,false);
  }
  int hdr[]={cs.slice->m_poc,b.x,b.y,w,d,int(intra),int(B),int(act)};
  std::fwrite(hdr,4,8,h.fp);std::fwrite(r,2,n,h.fp);
}
}
