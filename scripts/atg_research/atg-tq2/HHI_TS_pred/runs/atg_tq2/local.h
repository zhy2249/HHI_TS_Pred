#pragma once
#include "CommonLib/TrQuant.h"
#include "CommonLib/UnitTools.h"
#include "CommonLib/CodingStructure.h"
#include "CommonLib/ContextModelling.h"
#include "CommonLib/Contexts.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <array>
#include <map>
#include <cmath>
namespace Tq {
using Key=std::tuple<int,int,int>;
using Word=std::array<int,5>;
using Store=CtxStore<BinProbModel_Std>;
inline int sum(Word x){int r=0;for(auto i:x)r+=i;return r;}
inline int nz(Word x){int r=0;for(auto i:x)r+=i>0;return r;}
inline int key(Word x){return (sum(x)*6+nz(x))*2+((x[1]+x[3])&1);}
struct Slot {Ctx ctx; int state=-1,budget=0;BinProbModel_Std gt,eq;bool signs=false;};
inline std::map<Key,Slot> rows;
inline Key pos(TransformUnit &tu){auto &u=tu.blocks[COMP_Y];return {tu.cs->slice->m_poc,u.x,u.y};}
inline Slot *current=nullptr;
inline void enter(TransformUnit &tu,CompID compID){
 current=nullptr;auto &b=tu.blocks[COMP_Y];
 if(compID!=COMP_Y||b.width<4||b.height<4||b.width>32||b.height>32||tu.lastPos[COMP_Y]<=5||
     tu.cs->slice->m_depQuantEnabledIdc!=1||TU::getNstIdx(tu,COMP_Y))return;
 current=&rows[pos(tu)];current->state=-1;current->signs=false;
}
inline void capture(const Ctx&ctx,int state,int budget){
 if(current){current->ctx=ctx;current->state=state;current->budget=budget;}
}
inline void pred(TransformUnit &tu,CompID c,const Ctx&ctx,int g,int e){
 if(c!=COMP_Y)return;
 auto it=rows.find(pos(tu));if(it==rows.end())return;
 auto &s=it->second;auto &r=static_cast<const Store&>(ctx);
 s.gt=r[g];s.eq=r[e];s.signs=true;
}
struct Domain{
 std::array<std::vector<Word>,432> index;
 std::vector<unsigned char> raw;
 int w,h,skip,last=-1;
 FILE *fp,*out;
 TransBuffer buf;
 Domain(){
   fp=fopen(getenv("TQ_RAW"),"rb");out=fopen("opportunity.csv","wb");
   w=atoi(getenv("TQ_W"));h=atoi(getenv("TQ_H"));skip=atoi(getenv("TQ_START"));
   if(!fp||!out||!w||!h)abort();
   fprintf(out,"poc,x,y,w,h,qp,intra,entry,S,K,C,kind,num,original_cost,base_dist,lambda,dist_delta,rate_delta,sign_delta,gain,dom_rate,win_changes\n");
   raw.resize(w*h);
   for(int i=0;i<32768;++i){Word x;for(int j=0;j<5;++j)x[j]=(i>>(3*j))&7;index[key(x)].push_back(x);}
 }
 void frame(int p){
  if(p==last)return;
  if(fseek(fp,1L*(p+skip)*w*h*3/2,SEEK_SET)||fread(raw.data(),1,raw.size(),fp)!=raw.size())abort();
  last=p;
 }
};
struct Item{double rate,dist,sign;int edits;};
inline void test(TrQuant&tr,TransformUnit&tu,const CPelBuf&predBuf,const CPelBuf&decoded,
  const QpParam&qp,const std::vector<Pel>&lut,bool orgCurve,bool predCurve,int intra){
 const auto &s=*tu.cs->slice;
 const CompID c=COMP_Y;
 const auto &b=tu.blocks[c];const int w=b.width,h=b.height;
 auto it=rows.find(pos(tu));
 if(it==rows.end()||it->second.state<0||!it->second.signs||tu.mtsIdx[c]!=MtsType::DCT2_DCT2||
    tu.lastPos[c]<=5||TU::getNstIdx(tu,c)||s.m_sps->m_bitDepths[ChannelType::LUMA]!=10)return;
 auto &sl=it->second;
 CoeffCodingContext cctx(tu,c,false,tu.cu->getBdpcmMode(c));cctx.setScanPosLast(tu.lastPos[c]);cctx.initSubblock(0);
 TCoeff *q=tu.getCoeffs(c).buf; int ix[6];int orig[6];Word x;
 for(int j=0;j<6;j++){ix[j]=cctx.blockPos(5-j);orig[j]=q[ix[j]];if(abs(orig[j])>7)return;if(j<5)x[j]=abs(orig[j]);}
 if(sl.budget<13+sum(x))return;
 static Domain a; a.frame(s.m_poc);
 Pel org[1024],work[1024];int y0[1024],pp[1024];int64_t od=0;
 for(int y=0;y<h;y++)for(int xx=0;xx<w;xx++){
    int v=4*a.raw[(b.y+y)*a.w+b.x+xx];int p=predBuf.at(xx,y);
    int m=y*w+xx;
    y0[m]=orgCurve?lut[v]:v;pp[m]=predCurve?lut[std::clamp(p,0,1023)]:p;
    org[m]=Pel(y0[m]-pp[m]);int e=y0[m]-std::clamp(pp[m]+int(decoded.at(xx,y)),0,1023);od+=e*e;
 }
 TransList list;list.push_back(tu.mtsIdx[c]);tr.preCalcTrans(tu,c,CPelBuf(org,b),list,a.buf,false);
 auto *source=a.buf[tu.mtsIdx[c]];
 uint32_t oldcount=tu.numPredAreaSigns[c];int signN=oldcount&65535;
 std::vector<uint8_t> prev(tu.getSignsPredArea(c),tu.getSignsPredArea(c)+signN);
 auto eval=[&](const Word&z)->Item{
   int edits=0;
   for(int j=0;j<5;++j){q[ix[j]]=(orig[j]?orig[j]<0:source[ix[j]]<0)?-z[j]:z[j];edits+=z[j]!=x[j];}
   uint64_t r=0;
   // Only touched contexts are copied and evolved for the current candidate.
   auto &origin=static_cast<const Store&>(sl.ctx);
   std::array<BinProbModel_Std,48> hist;int count=0,ids[48];
   auto emit=[&](unsigned id,unsigned y){
     int i=0;while(i<count&&ids[i]!=int(id))++i;
     if(i==count){ids[i]=id;hist[i]=origin[id];++count;}
     hist[i].estFracBitsUpdate(y,r);
   };
   int st=sl.state;
   for(int j=5;j>=0;j--){
     int v=abs(q[cctx.blockPos(j)]);emit(cctx.sigCtxIdAbs(j,q,st),v>0);
     if(v){auto off=cctx.ctxOffsetAbs();for(int t=1;t<=v;t++)emit(cctx.greaterXCtxIdAbs(t,off),v>t);}
     st=((st&1)<<1)^((st>>1)^(v&1));
   }
   bool has=tr.prdCoeffSigns(tu,c,predCurve?&lut:nullptr);
   int ns=has?std::min<int>(tu.maxNumPredSigns(c),tu.numPredAreaSigns[c]&65535):0;
   int large=std::min<int>(ns,tu.numPredAreaSigns[c]>>16);
   auto *flags=tu.getSignsPredArea(c);auto gt=sl.gt,eq=sl.eq;
   uint64_t bill=0;
   for(int i=0;i<ns;i++)(i<large?gt:eq).estFracBitsUpdate(flags[i],bill);
   if(!edits&&(tu.numPredAreaSigns[c]!=oldcount||!std::equal(prev.begin(),prev.end(),flags)))abort();
   double sign=double(bill)/32768.+nz(z)-ns; // common sign count outside five subtracted
   PelBuf rec(work,b);
   tr.invTransformNxN(tu,c,rec,qp,false);
   int64_t d=0;
   for(int j=0;j<w*h;j++){
     if(!edits&&work[j]!=decoded.at(j%w,j/w))abort();
     int e=y0[j]-std::clamp(pp[j]+int(work[j]),0,1023);d+=e*e;
   }
   return {double(r)/32768.+sign,double(d),sign,edits};
 };
 Item base=eval(x);if(base.dist!=od)abort();
 std::array<std::vector<Item>,3> vals;
 for(const auto&z:a.index[key(x)]){
    Item v=z==x?base:eval(z); vals[1].push_back(v);if(v.edits<=2)vals[0].push_back(v);
 }
 vals[2]=vals[1];
 for(int i=0;i<5;++i)for(int j=i;j<5;++j)for(int da:{-1,1})for(int db=-1;db<=1;++db){
    if(i==j ? db==-da : !db)continue;
    Word z=x;z[i]+=da;z[j]+=db;
    if(z[i]<0||z[j]<0||z[i]>7||z[j]>7||sum(z)+13>sl.budget||key(z)==key(x))continue;
    vals[2].push_back(eval(z));
 }
 for(int j=0;j<6;++j)q[ix[j]]=orig[j];
 std::copy(prev.begin(),prev.end(),tu.getSignsPredArea(c));tu.numPredAreaSigns[c]=oldcount;
 for(int family=0;family<3;++family){
    for(double mult:{.5,1.,2.}){
       double lambda=mult*0.57*std::exp2((qp.Qp(false)-12.)/3.);
       double gain=0,dom=0;Item best=base;
       for(auto v:vals[family]){
         double g=(base.dist-v.dist)/lambda+(base.rate-v.rate);
         if(g>gain){gain=g;best=v;}
         if(v.dist<=base.dist)dom=std::max(dom,base.rate-v.rate);
       }
       fprintf(a.out,"%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%d,%zu,%.7f,%.0f,%.8f,%.0f,%.8f,%.8f,%.8f,%.8f,%d\n",
          s.m_poc,b.x,b.y,w,h,qp.Qp(false),intra,sl.state,sum(x),nz(x),key(x)%2,family,vals[family].size(),base.rate,base.dist,lambda,best.dist-base.dist,best.rate-base.rate,best.sign-base.sign,gain,dom,best.edits);
    }
 }
 rows.erase(it);
}
}
