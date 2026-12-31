#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/InterpolationFilter.h"
#include <cstdio>
#include <algorithm>
#include <vector>
#include <array>
namespace pd {
struct Scratch {
 int x=0,y=0,w=0,h=0,active=0,calls=0,bio=0,oob=0,ok=0;
 int a[128*128],b[128*128],mark[128*128];
};
inline thread_local Scratch ss;
inline void reset(){ss.ok=ss.active=ss.bio=ss.oob=ss.calls=0;}
inline void enter(const CodingUnit&cu){
 ss.x=cu.Y().x;ss.y=cu.Y().y;ss.w=cu.Y().width;ss.h=cu.Y().height;
 ss.active=ss.w<=128 && ss.h<=128 && cu.interDir==3 && !CU::isIBC(cu);
 if(ss.active)std::fill_n(ss.mark,ss.w*ss.h,0);
}
inline void before(const CodingUnit&cu,const CPelUnitBuf&u,const CPelUnitBuf&v,bool bio,bool oob){
 if(!ss.active)return;
 int x=cu.Y().x-ss.x,y=cu.Y().y-ss.y,w=cu.Y().width,h=cu.Y().height;
 ++ss.calls;
 ss.bio|=bio;ss.oob|=oob;
 if(x<0||y<0||x+w>ss.w||y+h>ss.h||bio||oob){ss.active=0;return;}
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
   int k=(y+j)*ss.w+x+i;
   ss.mark[k]++;ss.a[k]=u.Y().at(i,j);ss.b[k]=v.Y().at(i,j);
 }
}
inline void finish(const CodingUnit&cu,const PelUnitBuf&out){
 int validated=0;
 if(ss.active && ss.calls && std::count(ss.mark,ss.mark+ss.w*ss.h,1)==ss.w*ss.h){
    const int dep=cu.cs->sps->m_bitDepths[ChannelType::LUMA],shift=IF_INTERNAL_FRAC_BITS(dep);
    const int w1=cu.ciipFlag ? 4 : getBcwWeight(cu.bcwIdx,RPL1);
    int bad=0;
    for(int j=0,k=0;j<ss.h;j++)for(int i=0;i<ss.w;i++,k++){
       int v=((8-w1)*ss.a[k]+w1*ss.b[k]+8*IF_INTERNAL_OFFS+(4<<shift))>>(shift+3);
       bad+=std::clamp(v,0,(1<<dep)-1)!=out.Y().at(i,j);
    }
    validated=bad?-1:1;
 }
 ss.active=0;ss.ok=validated;
 static FILE *f=std::fopen("inter.csv","w");if(!f)std::abort();
 std::fprintf(f,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n",cu.slice->m_poc,ss.x,ss.y,ss.w,ss.h,int(cu.interDir),int(cu.bcwIdx),ss.calls,ss.bio,ss.oob,validated,int(cu.bdmvrRefine),int(cu.affine),int(cu.ciipFlag));
}
inline bool eligible(const TransformUnit&tu){
 const auto &b=tu.blocks[COMP_Y];const auto&s=*tu.cs->slice;
 return b.width>=4&&b.height>=4&&b.width<=32&&b.height<=32&&s.m_depQuantEnabledIdc==1&&
  !s.m_explicitScalingListUsed&&!s.m_signDataHidingEnabledFlag&&s.m_sps->m_bitDepths[ChannelType::LUMA]==10&&tu.lastPos[COMP_Y]>=0&&tu.mtsIdx[COMP_Y]!=MtsType::SKIP&&TU::getDelayedSignCoding(tu,COMP_Y);
}
template<class A,class B> void costs(TransformUnit&tu,const A&pos,const B&cost){
 if(!eligible(tu))return;
 const auto&b=tu.blocks[COMP_Y];
 int j=int(pos.size()),hdr[]={tu.cs->slice->m_poc,b.x,b.y,int(b.width),int(b.height),j};
 static FILE*f=std::fopen("sign.bin","wb");if(!f||cost.size()!=(size_t(1)<<j))std::abort();
 std::fwrite(hdr,4,6,f);
 for(auto&p:pos){int z=p.y*b.width+p.x;std::fwrite(&z,4,1,f);}
 for(int l=0;l<(1<<j);l++){int v=cost[l]>>SIGN_PRED_MAX_NUM;std::fwrite(&v,4,1,f);}
}
struct Raw {
 int w,h,n,last=-1;FILE*fp,*out;std::vector<unsigned char> v;
 Raw(){
    FILE*s=std::fopen("size.txt","r");
    if(!s||std::fscanf(s,"%d%d%d",&w,&h,&n)!=3)std::abort();
    std::fclose(s);fp=std::fopen("Y.bin","rb");out=std::fopen("tu.bin","wb");if(!fp||!out)std::abort();v.resize(w*h);
 }
 void get(int p){if(p==last)return;if(p<0||p>=n||std::fseek(fp,long(w)*h*p,0)||std::fread(v.data(),1,w*h,fp)!=v.size())std::abort();last=p;}
};
inline void saveTU(TransformUnit &tu,const CPelBuf &pred,const CPelBuf&rec,const QpParam&qp,const std::vector<Pel>&lut,bool origLut,bool predLut,int intra){
 if(!eligible(tu))return;
 static Raw r;const auto&b=tu.blocks[COMP_Y];const auto&cu=*tu.cu;
 int poc=tu.cs->slice->m_poc,w=b.width,h=b.height;
 r.get(poc);
 int valid=intra||cu.geoFlag?0:ss.ok;
 if(valid==1 && (b.x<ss.x||b.y<ss.y||b.x+w>ss.x+ss.w||b.y+h>ss.y+ss.h))std::abort();
 int r0=-1,r1=-1;
 if(valid==1){r0=cu.slice->getRefPOC(RPL0,cu.refIdx[0]);r1=cu.slice->getRefPOC(RPL1,cu.refIdx[1]);}
 int t[]={poc,b.x,b.y,w,h,qp.Qp(false),tu.lastPos[COMP_Y],int(cu.qp),intra,origLut,predLut,int(cu.sbtInfo),int(CU::isIBC(cu)),int(cu.mergeFlag),int(cu.affine),int(tu.mtsIdx[COMP_Y]),int(TU::getNstIdx(tu,COMP_Y)),intra?0:int(cu.interDir),valid,r0,r1,int(cu.bcwIdx),int(cu.ciipFlag),int(cu.bdmvrRefine),int(cu.geoFlag),int(cu.licFlag)};
 std::fwrite(t,4,26,r.out);
 auto q=tu.getCoeffs(COMP_Y);
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){
    int org=4*r.v[(b.y+j)*r.w+b.x+i],p=pred.at(i,j);
    int a=0,c=0;
    if(valid==1){int k=(b.y-ss.y+j)*ss.w+b.x-ss.x+i;a=ss.a[k];c=ss.b[k];}
    int32_t u[]={origLut?lut[org]:org,predLut?lut[std::clamp(p,0,1023)]:p,rec.at(i,j),q.at(i,j),a,c};
    std::fwrite(u,4,6,r.out);
 }
}
}
