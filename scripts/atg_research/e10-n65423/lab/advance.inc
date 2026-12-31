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
