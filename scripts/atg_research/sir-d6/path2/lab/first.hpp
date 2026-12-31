#pragma once
#include "simd.hpp"
using Key=uint8_t;
struct Tracker{
 int axis[3][2]{},maxi[3][2]{};
 int cgroups=0,nonempty=0,signalled=0,prevCgs=0,cgbool=0;
 int localnz=0,first=0,alive=0,ng=0;
 int seen=0,sig=0,gt=0,gt2=0;int64_t error[3]{};
 int line=0,xy=0;int age=0;int priorMass[3]{};
 unsigned packed=0;
 void begin(const Event&e,const Side&s){
  if(s.flag&32)*this=Tracker{};
  if(s.flag&3){memset(axis,0,sizeof axis);memset(maxi,0,sizeof maxi);memset(priorMass,0,sizeof priorMass);}
  if(s.flag&4){memset(axis,0,sizeof axis);memset(maxi,0,sizeof maxi);}
  if(s.flag&8){
   cgroups=nonempty=signalled=prevCgs=0;seen=sig=gt=gt2=0;memset(error,0,sizeof error);packed=0;
  }
  if(s.flag&16){cgbool=0;localnz=0;first=0;alive=0;ng=0;age=0;}
 }
 void post(const Event&e,const Side&s){
  int y=e.y;
  if(e.role==10||e.role==11){
   int pl=e.plane-1,side=e.role-10;auto*z=s.val;assert(pl>=0&&pl<3);
   axis[pl][side]=z[7+side]+y;maxi[pl][side]=z[9+side];return;
  }
  if(e.role==30){
   cgroups++;cgbool=1;prevCgs=((prevCgs<<1)|y)&31;nonempty+=y;signalled=y;return;
  }
  if(e.role==31){
   seen++;sig+=y;age++;localnz+=y;if(y)first=age;
   error[0]+=1024*y-2*e.r-1;packed=(packed*2+y)&63;
  }
  if(e.role==13){
   if(s.val[13]){seen++;sig++;localnz++;age++;packed=(packed*2+1)&63;first=age;}
   gt+=y;ng+=y;error[1]+=1024*y-2*e.r-1;
  }
  if(e.role==14){gt2+=y;error[2]+=1024*y-2*e.r-1;}
  if(e.role==31||e.role==13){if(e.plane>=1&&e.plane<=3)priorMass[e.plane-1]=min(255,sig+gt);}
 }
};
inline int grade6(int v){return (v>=-2048)+(v>=-768)+(v>=-256)+(v>=0)+(v>=256)+(v>=768)+(v>=2048);}
inline int shape6(int x,int y){return pack(3+x-y,len(x+y));}
inline int high6(const Event&e){
 return e.role==10||e.role==11?0:e.role==12?1:e.role==30?2:e.role==31?3:e.role==13?4:e.role>=14&&e.role<=16?5:-1;
}
constexpr int NUM=22;
const char*names6[NUM]={"prefix","bound","progress","xy","rank","local","end","risk","xfer","area","orient","active","first","exposure","state","mass","firstPlane","hazard","max","hit","location","relation"};
struct Cond{
 int group=0,detail=0;Key x[NUM]{};
 void make(const Tracker&h,const Event&e,const Side&s){
  group=high6(e);assert(group>=0);auto*v=s.val;int j=0;
  if(group<=1){
   int a=v[6],ax=(a==1||a==3)?0:1,other=1-ax;
   int k=v[7+ax],l=v[7+other],m=v[9+ax],n=v[9+other];
   assert(e.plane>0&&e.plane<=3&&k<=m&&l<=n&&a>=1&&a<=4);
   int p=e.plane-1,w=h.axis[0][ax],u=h.maxi[0][ax];
   detail=(a-1)*3+p;
   x[j++]=k;x[j++]=m-k;x[j++]=pack(quant(k,m),k&1);x[j++]=pack(3+k-l,quant(l,n));
   x[j++]=pack(k,m-k);x[j++]=min(63,k*2+(k&1));x[j++]=pack(m,n);
   x[j++]=pack(k,(m-k)<=1);x[j++]=pack(quant(k,m),p?quant(w,u):0);
   x[j++]=pack(m/2,n/2);x[j++]=pack(3+m-n,3+k-l);x[j++]=pack(v[3]/2,p);
   x[j++]=pack(k,logbin(l));x[j++]=pack(k,3+w-k);x[j++]=pack(min(7,k),m%4);
   x[j++]=pack(k,v[3]);x[j++]=pack(p?min(7,w):0,p?quant(w,u):0);
   x[j++]=pack(k/2,logbin(m-k));x[j++]=val(m);x[j++]=pack(k&1,l);
   x[j++]=pack(min(7,l),logbin(k));x[j++]=pack(logbin(k+l),quant(k,m));
  }else{
   int w=v[0],ht=v[1],x0=v[2],y0=v[3],u=v[4],t=v[5],step=v[6],st=v[7],nz=v[8],gt=v[9],mass=v[14],occ=v[15];
   int d=x0+y0,end=u+t,area=w+ht,diff=mass-occ;
   detail=group==2?12:group==3?13:13+min(7,int(v[12]));
   assert(w&&ht&&e.plane>=1&&e.plane<=3&&nz<16&&gt<=nz);
   int unfilled=h.cgbool&&nz==0;
   x[j++]=step;x[j++]=pack(unfilled,step);x[j++]=pack(min(7,step/2),min(7,nz));
   x[j++]=pack(3+x0-u,3+y0-t);x[j++]=pack(logbin(d),logbin(end));
   x[j++]=pack(occ,logbin(diff));x[j++]=pack(logbin(u),logbin(t));x[j++]=pack(unfilled?1:0,logbin(v[11]));
   x[j++]=pack(grade6(h.error[0]),grade6(h.error[1]));
   x[j++]=pack(logbin(w),logbin(ht));x[j++]=pack(quant(x0,d),quant(u,end));
   x[j++]=pack(h.cgbool+2*(v[18]==2),nz);
   x[j++]=pack(min(7,step/2),h.first);x[j++]=pack(logbin(h.seen),quant(h.sig,h.seen));
   x[j++]=pack(st,v[13]);x[j++]=pack(gt,nz);
   x[j++]=pack(logbin(e.plane>1?h.priorMass[0]:0),logbin(e.plane==3?h.priorMass[1]:0));
   x[j++]=pack(unfilled?(1+min(5,occ)):0,step);x[j++]=pack(quant(end,area),quant(d,area));
   x[j++]=pack(quant(h.gt,h.sig),quant(h.sig,h.seen));x[j++]=pack(quant(d,end),logbin(v[11]));
   x[j++]=pack(grade6(h.error[0]),logbin(h.seen));
  }
  assert(j==NUM&&detail<21);for(int k:x)assert(k<64);
 }
};
