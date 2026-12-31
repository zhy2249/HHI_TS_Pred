#include "NXApi.h"
#include <algorithm>
#include <cstring>
#include <cstdio>
#include <cstdlib>
namespace nx {
inline int bits(unsigned u){return u ? 32-__builtin_clz(u):0;}
inline uint8_t sat(int v){return uint8_t(std::clamp(v,0,255));}
enum {F=2,O=34,C=66,T=98,P=130};
template<class ...V> inline void put(uint8_t*x,V...v){
 static_assert(sizeof...(v)==32);
 const uint8_t a[]={sat(int(v))...};
 std::memcpy(x,a,32);
}
struct Spectrum {int valid=0,degree=0,radius=0,bw=0,bh=0,area=0,col=0,row=0,x=0,y=0;};
static Spectrum neighbor(const CodingUnit *p,bool direction){
 Spectrum a;
 if(!p||!p->firstTU||p->skip||CU::isPLT(*p))return a;
 const auto &tu=*p->firstTU;
 const auto id=tu.blocks[COMP_Y].valid()?COMP_Y:COMP_Cb;
 const auto &b=tu.blocks[id];
 if(!b.valid())return a;
 a.bw=bits(b.width);a.bh=bits(b.height);a.area=bits(b.area());
 if(!TU::getCbf(tu,id)||tu.mtsIdx[id]==MtsType::SKIP)return a;
 const unsigned last=tu.lastPos[id];
 if(last>=b.area())return a;
 a.valid=1;a.degree=bits(last+1);a.radius=32*a.degree/a.area;
 if(direction){
  const auto &s=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)][last];
  a.col=1+(32*s.x/b.width);a.row=1+(32*s.y/b.height);
  a.x=bits(s.x+1);a.y=bits(s.y+1);
 }
 return a;
}
void setup(Input*v,unsigned code,const CodingUnit&,const Partitioner&,const CodingUnit*l,const CodingUnit*u){
 v->mode=code;v->mask=(code-1)%32+1;v->left=l;v->above=u;v->prepared=false;
}
static void spatial(Input&v){
 const bool dir=v.mask&2;
 const auto a=neighbor(v.left,dir),b=neighbor(v.above,dir);
 if(v.mask&1){
  int x=a.degree,y=b.degree,r=a.radius,s=b.radius;
  put(v.x+F,x,y,r,s,x+y,std::max(x,y),std::min(x,y),std::abs(x-y),r+s,std::max(r,s),
   32+x-y,a.valid+2*b.valid,a.bw,a.bh,b.bw,b.bh,a.area,b.area,32+a.area-x,32+b.area-y,
   32+int(v.w+v.h)-a.area,32+int(v.w+v.h)-b.area,32+int(v.w+v.h)-x,32+int(v.w+v.h)-y,
   std::min(r,s),std::abs(r-s),32+r-s,32+a.area-b.area,32+int(v.w)-a.bw,32+int(v.h)-b.bh,
   x+2*y,2*x+y);
 }
 if(dir){
  int h=a.col,k=a.row,p=b.col,q=b.row;
  put(v.x+O,h,k,p,q,32+h-k,32+p-q,h+p,k+q,64+h+p-k-q,h>p,k>q,
   a.x,a.y,b.x,b.y,a.x+b.x,a.y+b.y,16+a.x-a.y,16+b.x-b.y,
   std::max(h,p),std::max(k,q),std::min(h,p),std::min(k,q),std::abs(h-p),std::abs(k-q),
   h+k,p+q,std::max(h,k),std::max(p,q),32+h-q,32+k-p,(h>k)+2*(p>q));
 }
}
void startLast(Input&v,const TransformUnit&tu,CompID id,unsigned w,unsigned h,unsigned mx,unsigned my){
 v.pos=v.previous=v.prefix=v.steps=v.flags=0;v.mx=mx;v.my=my;
 const unsigned a=bits(w),b=bits(h);
 if((v.mask&3)&&(!v.prepared||v.w!=a||v.h!=b)){
  v.w=a;v.h=b;spatial(v);v.prepared=true;
 }
 if(v.mask&8){
  const auto&cu=*tu.cu;auto sl=cu.slice;
  int x=a,y=b,q=64+sl->m_iSliceQp;
  put(v.x+T,x,y,x+y,16+x-y,int(id),tu.depth,CU::isIntra(cu),cu.mergeFlag,
   sl->m_depQuantEnabledIdc,q,sl->m_reverseLastSigCoeffFlag,sl->m_uiTLayer,
   cu.depth,cu.qtDepth,cu.btDepth,cu.mtDepth,CU::isIBC(cu),cu.affine,cu.geoFlag,sl->isIntra(),
   mx,my,mx+my,w,h,x*y,std::max(x,y),std::min(x,y),std::abs(x-y),int(id)*16+x+y,
   q+3*(x+y),q+6*std::max(x,y));
 }
}
#ifdef NX_CAPTURE
#include "NXCollect.h"
#else
#include "NXScore.h"
#endif
unsigned predict(Input&v,unsigned c,unsigned raw,unsigned,unsigned){
 const bool px=(c>=711&&c<=749)||(c>=1125&&c<=1163);
 const bool py=(c>=750&&c<=788)||(c>=1164&&c<=1202);
 const bool sx=(c>=789&&c<=795)||(c>=803&&c<=817);
 const bool y=py||(!px&&!sx);
 int idx=c>=1125?int(c)-1125:int(c)-711;
 v.kind=px?0:py?1:2;
 v.x[0]=uint8_t(idx);v.x[1]=uint8_t(raw>>1);
 const int own=px||py?v.pos:(sx?v.prefix:v.previous);
 const int other=y?v.prefix:v.previous;
 const int m=y?v.my:v.mx,n=y?v.mx:v.my;
 if((v.mask&4)&&!px){
  int d=own-other;
  put(v.x+C,other,32-d,own+other,other==0,other==n,d<0,d==0,32*other/(n+1),other*own,
   other+m,other<=3,32+other-n,std::abs(d),std::max(own,other),std::min(own,other),2*own+other,
   own+2*other,32+own-n,32+other-m,64+other*m-own*n,64+other-m+own-n,
   32+own+other-m,32+own+other-n,32+other-(own>>1),32+own-(other>>1),
   (other>3?other/2:0),bits(other+1),bits(own+other+1),64+2*other-own,64+2*own-other,
   (other+1)*(m-own+1),other+(y?0:32));
 }
 if(v.mask&16){
  int left=m-own;
  put(v.x+P,own,own==m,32+left,own>3,px||py,sx,y,32*own/(m+1),own>>1,own&1,
   own/3,own*own,own*m,own+2*m,2*own+m,2*own+left,32+2*own-m,32+own-2*m,
   (own+1)*(left+1),std::min(own,left),std::max(own,left),own+(y?32:0),
   left+(y?32:0),m,own==0,own==1,own==2,left<=1,own<=3,own+(px||py?0:32),
   bits(own+1),bits(left+1));
 }
#ifdef NX_CAPTURE
 return raw;
#else
 return score(v,raw);
#endif
}
void finish(Input&v,unsigned c,unsigned raw,unsigned y){
#ifdef NX_CAPTURE
 record(v,c,raw,y);
#endif
 if(v.kind<2)v.pos+=y;
}
}
