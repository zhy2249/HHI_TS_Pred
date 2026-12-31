#include "NXApi.h"
#include <algorithm>
#include <cstring>
namespace nx {
inline unsigned bits(unsigned x){return x ? unsigned(32-__builtin_clz(x)):0u;}
inline unsigned logCode(unsigned x){int s=std::max(0,int(bits(x))-4);return std::min(255u,(x>>s)+8*s);}
inline unsigned sat(int x){return unsigned(std::clamp(x,0,255));}
#include "NXRefs.inl"
enum { L=2,M=14,N=26,O=38,Q=50 };
static void set(uint8_t* x,int i,int a,int b,int c,int d,int e,int f,int g,int h,int k,int j,int p,int q){
 int u[]={a,b,c,d,e,f,g,h,k,j,p,q};
 for(int n=0;n<12;n++)x[i+n]=uint8_t(sat(u[n]));
}
inline int category(const CodingUnit *p){
 if(!p)return 0;
 if(CU::isIntra(*p))return 1;
 if(CU::isIBC(*p))return 2;
 return p->skip?3:p->mergeFlag?4:5;
}
inline int firstCbf(const CodingUnit*p){
 if(!p||p->skip||!p->firstTU||CU::isPLT(*p))return 0;
 const auto&tu=*p->firstTU;int v=0;
 for(auto id:{COMP_Y,COMP_Cb,COMP_Cr})if(tu.blocks[id].valid())v|=(int(TU::getCbf(tu,id))<<int(id));
 return v;
}
struct Spec {int f=0,reach=0,row=0,col=0;};
static Spec band(const CodingUnit*p,bool orientation){
 Spec u;
 if(!p||!p->firstTU||p->skip||CU::isPLT(*p))return u;
 const auto&tu=*p->firstTU;auto id=tu.blocks[COMP_Y].valid()?COMP_Y:COMP_Cb;
 const auto &r=tu.blocks[id];
 if(!r.valid()||!TU::getCbf(tu,id)||tu.mtsIdx[id]==MtsType::SKIP)return u;
 unsigned last=tu.lastPos[id];
 if(last>=r.area())return u;
 u.f=bits(last+1);u.reach=16*u.f/bits(r.area());
 if(orientation){
  const auto &v=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(r.width)][gp_sizeIdxInfo->idxFrom(r.height)][last];
  u.row=1+(16*v.y/r.height);u.col=1+(16*v.x/r.width);
 }
 return u;
}
static void temporal(Input &v,const CodingUnit& cu,bool mv,bool tex){
 if(!(mv||tex)||!cu.Y().valid()||!isLuma(cu.chType))return;
 const auto &r=cu.Y();const auto &sl=*cu.slice;
 if(sl.isIntra())return;
 auto pair=selectReferences(sl);if(!pair.primary)return;
 const auto &pic=*pair.primary;
 int ox=r.x,oy=r.y,w=r.width,h=r.height;
 if(ox<0||oy<0||ox+w>int(pic.getPicWidthInLumaSamples())||oy+h>int(pic.getPicHeightInLumaSamples()))return;
 auto other=pair.secondary;
 if(other&&(other->getPicWidthInLumaSamples()!=pic.getPicWidthInLumaSamples()||
            other->getPicHeightInLumaSamples()!=pic.getPicHeightInLumaSamples()))other=nullptr;
 int a=0,b=0,high=0,bi=0,mag=0,dx=0,dy=0,peak=0,nz=0,same=0;
 if(mv){
  for(int j=0;j<5;j++){
   int x=ox+(w*(j==0?2:2*((j-1)&1)+1))/4,y=oy+(h*(j==0?2:((j-1)&2)+1))/4;
   const auto &mi=pic.m_cs->getMotionInfo(Position(x,y));
   if(!mi.isInter||mi.isIBCmot)continue;
   auto list=mi.refIdx[RPL0]>=0?RPL0:RPL1;
   if(!motionBaseline(pic,other,mi,list))continue;
   int u=mi.mv[list].getHor(),z=mi.mv[list].getVer();
   if(!nz){a=u;b=z;}
   dx+=std::abs(u-a);dy+=std::abs(z-b);nz++;bi+=mi.interDir==3;
   int val=std::abs(u)+std::abs(z);mag+=val;peak=std::max(peak,val);
   high+=val>16;same+=a==u&&b==z;
  }
  const int bit=v.family==6?8:4;
  set(v.x,bit==8?O:N,nz,bi,high,same,logCode(mag),logCode(peak),logCode(dx),logCode(dy),logCode(dx+dy),pair.distance,pair.arrangement,pair.qualityGap);
  v.available|=bit;
 }
 if(tex){
  auto src=pic.getRecoBuf(COMP_Y);auto dst=other?other->getRecoBuf(COMP_Y):src;
  int lo=65535,hi=0,sad=0,edge=0,pk=0,dc=0,small=0;
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
   int x=ox+(w*(i*2+1))/8,y=oy+(h*(j*2+1))/8;
   int s=src.buf[y*src.stride+x],d=s-dst.buf[y*dst.stride+x];
   edge+=std::abs(s-src.buf[y*src.stride+x-int(x>0)])+std::abs(s-src.buf[(y-int(y>0))*src.stride+x]);
   hi=std::max(hi,s);lo=std::min(lo,s);dc+=d;sad+=std::abs(d);pk=std::max(pk,std::abs(d));small+=std::abs(d)<=2;
  }
  set(v.x,O,logCode(hi-lo),logCode(edge),logCode(sad),logCode(sad-std::abs(dc)),logCode(pk),small,
      pair.distance,pair.span,pair.arrangement,pair.qualityGap,64+6*int(bits(sad))-sl.m_iSliceQp,64+6*int(bits(edge))-sl.m_iSliceQp);
  v.available|=8;
 }
}
static void prepare(Input &v,const CodingUnit&cu,const Partitioner&part,const CodingUnit*l,const CodingUnit*u){
 auto x=v.x;const auto &r=part.currArea().block(part.chType);int w=bits(r.width),h=bits(r.height);
 int left=category(l),top=category(u);
 if(v.family==6){
  if(v.mask&1){
   set(x,L,left,top,left==top,left*6+top,left==3||top==3,w,h,w+h,16+w-h,cu.slice->m_uiTLayer,64+cu.slice->m_iSliceQp,part.currDepth);
  }
  if(v.mask&2){
   auto hist=[](const CodingUnit *n)->int{
    if(!n||!CU::isInter(*n)||!n->mergeFlag||n->geoFlag||n->affine||n->mmvdMergeFlag)return 0;
    return 1+std::min(int(n->mergeIdx),15);
   };
   int a=hist(l),b=hist(u);
   set(x,M,a,b,a==b,a+b,left,top,w+h,16+w-h,cu.slice->m_uiTLayer,0,0,0);
  }
  if(v.mask&4){
   auto variant=[](const CodingUnit*n){
    if(!n||!CU::isInter(*n))return 0;
    return n->affine?1:n->geoFlag?2:n->mmvdMergeFlag?3:n->bmMergeFlag?4:5;
   };
   set(x,N,variant(l),variant(u),left,top,w,h,w+h,16+w-h,cu.slice->m_uiTLayer,64+cu.slice->m_iSliceQp,0,0);
  }
  if(v.mask&16){
   set(x,Q,part.currDepth,part.currQtDepth,part.currBtDepth,int(part.currPartLevel().split),part.currPartIdx(),0,0,0,0,0,0,0);
  }
  temporal(v,cu,v.mask&8,false);
 }else if(v.family==2){
  if((v.mask&1)&&(l||u)){
   const auto ch=part.chType;
   int a=l?bits(l->block(ch).width):0,b=l?bits(l->block(ch).height):0;
   int d=u?bits(u->block(ch).width):0,e=u?bits(u->block(ch).height):0;
   set(x,L,left,top,left*6+top,(left==3)+(top==3),a,b,d,e,16+a+b-w-h,16+d+e-w-h,left==top,(left==3&&a>=w)+(top==3&&e>=h));
   v.available|=1;
  }
  if(v.mask&2){
   set(x,M,w,h,16+w-h,w+h,part.currDepth,part.currQtDepth,part.currBtDepth,int(part.currPartLevel().split),part.currPartIdx(),int(part.currPartLevel().firstSubPartSplit),cu.slice->m_uiTLayer,64+cu.slice->m_iSliceQp);
   v.available|=2;
  }
  temporal(v,cu,v.mask&4,v.mask&8);
 }else if(v.family==4||v.family==3){
  if(!(l||u))return;
  bool dir=v.family==4&&bool(v.mask&2);
  if(v.family==3&&(v.mask&1)){
   int a=firstCbf(l),b=firstCbf(u);
   set(x,L,a,b,a+8*b,(a>0)+(b>0),(a&1)+(b&1),((a>>1)&1)+((b>>1)&1),(a>>2)+(b>>2),left,top,left==top,0,0);
   v.available|=1;
  }
  if((v.family==4&&(v.mask&3))||(v.family==3&&(v.mask&2))){
   const auto a=band(l,dir),b=band(u,dir);
   if((v.family==4&&(v.mask&1))||v.family==3){
    int place=v.family==4?L:M;
    set(x,place,a.f,b.f,a.reach,b.reach,a.f+b.f,std::max(a.f,b.f),std::min(a.f,b.f),std::abs(a.f-b.f),a.reach+b.reach,std::max(a.reach,b.reach),16+a.f-b.f,(a.f>0)+2*(b.f>0));
    v.available|=v.family==4?1:2;
   }
   if(dir){
    set(x,M,a.col,a.row,b.col,b.row,16+a.col-a.row,16+b.col-b.row,a.col+b.col,a.row+b.row,32+a.col+b.col-a.row-b.row,a.col>b.col,a.row>b.row,0);
    v.available|=2;
   }
  }
 }
}
void setup(Input* v,unsigned code,const CodingUnit&cu,const Partitioner&part,const CodingUnit*l,const CodingUnit*u){
 auto task=code/100;
 for(unsigned j=2;j<=6;j++)if(task==9||task==j){
  auto &z=v[j];z.reset(code);z.init(j);
  if(task==3&&z.mask>32){z.gt=z.mask;z.mask=15;}
  prepare(z,cu,part,l,u);
 }
}
void cuMode(Input&v,const CodingUnit&cu,unsigned depth){
 if(!(v.mask&8))return;
 int w=bits(cu.block(cu.chType).width),h=bits(cu.block(cu.chType).height);
 set(v.x,O,w,h,w+h,16+w-h,depth,CU::isIntra(cu),CU::isIBC(cu),cu.mergeFlag,cu.affine,cu.skip,64+cu.slice->m_iSliceQp,cu.slice->m_uiTLayer);
 v.available|=8;
}
void startLast(Input&v,const TransformUnit&tu,CompID id,unsigned width,unsigned height,unsigned mx,unsigned my){
 v.pos=0;v.previous=0;v.prefix=0;v.flags=0;v.steps=0;v.mx=mx;v.my=my;v.plane=unsigned(id);
 v.w=bits(width);v.h=bits(height);v.available&=3;
 if(v.mask&8){
  const auto &cu=*tu.cu;
  set(v.x,O,v.w,v.h,v.w+v.h,16+int(v.w)-int(v.h),int(id),tu.depth,CU::isIntra(cu),cu.mergeFlag,
      cu.slice->m_depQuantEnabledIdc,64+cu.slice->m_iSliceQp,cu.slice->m_reverseLastSigCoeffFlag,cu.slice->m_uiTLayer);
  v.available|=8;
 }
}
void levelStart(Input&v,int at,int first,int last,int x,int y,int state,int nz,int rem){
 v.available=0;
 if(v.mask&1){
  const int f=v.pair[0];set(v.x,L,f,nz,nz+f,nz*f,at==last,f==0,nz==0,nz>f,0,0,0,0);v.available|=1;
 }
 if(v.mask&2){
  int m=v.pair[1];set(v.x,M,m,bits(m),m>0,m>>1,m&1,0,0,0,0,0,0,0);v.available|=2;
 }
 if(v.mask&4){
  set(v.x,N,x,y,x+y,x==0,y==0,bits(at+1),at-first,bits(last-at+1),bits(last+1),v.plane,state,bits(rem));v.available|=4;
 }
}

#ifdef NX_CAPTURE
#include "NXCollect.h"
#else
#include "NXTables.inl"
#endif
unsigned predict(Input&v,unsigned c,unsigned raw,unsigned a,unsigned b){
 unsigned g=v.family;auto x=v.x;
 x[0]=uint8_t(g==5?(c>=927?c-927:c>=535?c-535:c-269):g==4?(c>=1125?c-1125:c-711):g==3?(c>=1296?c-1280:c-167):c);
 x[1]=uint8_t(raw>>1);
 if(g==6){
  unsigned k=c<=30?0:c<=40?1:2;v.kind=k;
  v.available=(v.available&8)|(1u<<k);
  if(v.mask&2){x[M+9]=uint8_t(v.pos);x[M+10]=uint8_t(v.num);x[M+11]=uint8_t(v.lastLevel);}
  if(v.mask&4){x[N+10]=uint8_t(v.pos);x[N+11]=uint8_t(v.high);}
  if(v.mask&16){
   x[Q+5]=v.pos;x[Q+6]=v.previous;x[Q+7]=uint8_t(v.flags);x[Q+8]=std::min(255u,v.steps);
   x[Q+9]=v.steps?1+(v.flags&1):0;x[Q+10]=v.steps?1+2*(v.previous==c)+(v.flags&1):0;
   x[Q+11]=uint8_t(v.previous*2+(v.flags&1));
   v.available|=16;
  }
 }else if(g==4){
  bool px=(c>=711&&c<=749)||(c>=1125&&c<=1163);
  bool py=(c>=750&&c<=788)||(c>=1164&&c<=1202);
  bool sx=(c>=789&&c<=795)||(c>=803&&c<=817);
  bool y=py||(!px&&!sx);v.kind=px?0:py?1:2;
  unsigned own=px||py?v.pos:(sx?v.prefix:v.previous);
  unsigned other=y?v.prefix:v.previous;
  int max0=y?v.my:v.mx,max1=y?v.mx:v.my;
  v.available&=11;
  if(v.mask&4){
   std::fill_n(x+N,12,uint8_t(0));
   if(!px){
    set(x,N,other,32+int(other)-int(own),own+other,other==0,other==max1,other>own,other==own,16*other/(max1+1),other*own,other+max0,other<=3,32+int(other)-max1);
    v.available|=4;
   }
  }
  if(v.mask&16){
   set(x,Q,own,own==max0,32+max0-int(own),own>3,v.steps,v.flags&7,px||py,sx,y,own*16/(max0+1),v.steps?1+(v.flags&1):0,own>>1);
   v.available|=16;
  }
 }else if(g==2)v.kind=0;
 else if(g==3){
  v.kind=c==167?3:c<170?0:c<175?1:2;
  v.available&=11;
  if(v.mask&4){
   unsigned t=v.cb[0],u=v.cb[1],r=v.cb[2];int jnt=(c>=1296)?c-1295:0;
   set(x,N,t,u,r,t+3*u+9*r,t==2,u==2,r==2,t+u+r,jnt,(u==2)+(r==2),v.steps,v.flags&7);
   if(t||u||r||jnt)v.available|=4;
  }
 }else if(g==5){
  v.kind=std::min(3u,v.gt-1);
  if(v.mask&8){
   set(x,O,v.gt,v.lastLevel,v.num,v.high,v.total,8*v.high/(v.num+1),v.gt<=v.lastLevel,v.gt+v.lastLevel,
       v.gt*v.high,v.total>=v.gt*(v.num+1),v.flags&15,v.steps);
   v.available|=8;
  }
  if(v.mask&16){
   int p=int(a>>7),q=int(b>>7),err=v.error[v.kind];
   set(x,Q,p,q,128+p-q,std::abs(p-q),128+p-int(raw/2),128+q-int(raw/2),
           128+err/16,std::abs(err)/8,err>0,p>q,std::min(raw,511-raw),int(raw/2)+err/32);
   v.available|=16;
  }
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
 if(v.family==6){
  v.steps++;v.previous=c;v.flags=v.flags*2+y;
  if(v.kind==1){v.num++;v.lastLevel=v.lastLevel*2+y;}
  if(v.kind==2)v.high=1+2*(c-41)+y;
 }else if(v.family==4){
  v.steps++;v.flags=v.flags*2+y;
  if(v.kind<2)v.pos+=y;
 }else if(v.family==5){
  if(v.mask&16){
   auto &err=v.error[v.kind];
   err=std::clamp((7*err)/8+int(512*y)-int(raw),-2047,2047);
  }
  if(v.mask&8){
   ++v.steps;v.flags=v.flags*2+y;
   if(!y||v.gt==unsigned(GTN)){v.lastLevel=v.gt+y;++v.num;v.high+=v.lastLevel>1;v.total+=v.lastLevel;}
  }
 }else if(v.family==3&&c>=168&&c<175){
  v.cb[c<170?0:c<172?1:2]=1+y;v.steps++;v.flags=v.flags*2+y;
 }
}
}
