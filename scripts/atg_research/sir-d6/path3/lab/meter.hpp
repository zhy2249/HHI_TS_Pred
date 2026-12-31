#pragma once
#include "units.hpp"
// t is centered, integer counts in units 1/256. Counter saturates at +/-128 event errors.
inline int pmass(int r){return r==512?512:2*r+1;}
inline int correction(int base,int delta){return table0[base][48+clamp(delta,-48,48)];}
inline int info_clock(int p){
 // h= p(1-p). Reference 1/4, slow down at the tails. Bound the relaxation timescale.
 int f=min(p,1024-p);
 return (f<130)+(f<55)+(f<23);
}
inline int divide(int x,int q){return int(rnd(x,q));}
struct Tune {
 const char*label;int feat,scale,clock,weight,shift,delay;
};
const Tune menu[]={
 {"R-Z",0,0,10,0,12,0},
 {"R-B",0,0,10,1,13,0},
 {"R-H",0,0,10,2,12,0},
 {"F-Z",0,1,9,0,12,0},
 {"F-B",0,1,9,1,13,0},
 {"F-H",0,1,9,2,12,0},
 {"F-short",0,1,7,1,11,0},
 {"F-long",0,1,11,1,14,0},
 {"F-strong",0,1,9,1,12,0},
 {"F-directed",1,1,9,1,13,0},
 {"F-slope",2,1,9,1,13,0},
 {"F-split",3,1,9,1,13,0},
 {"F-contrast",3,1,9,2,12,0},
 {"F-delay8",0,1,9,1,13,8},
 {"F-delay32",0,1,9,1,13,32},
 {"F-stack",4,1,9,1,13,0},
 {"F-two",5,1,9,1,13,0},
 {"F-four",6,1,9,1,13,0},
 {"F-wide",4,1,9,2,12,0},
 {"F-flat",7,1,9,1,13,0},
};
inline bool active(const Tick&e){return e.c!=1363+ep_site(4648)&&e.c!=1363+ep_site(4160);}
struct Meter{
 int16_t s[38*5]{};
 int key(int v,const Tick&e)const{
  int g=e.role,yp=pmass(e.base),yq=pmass(e.flux);
  switch(v){
   case 1:return g*2+(yq>=512);
   case 2:return g*2+(yq>=yp);
   case 3:return g*4+2*(yp>=512)+(yq>=yp);
   case 7:return unit6(g);
   default:return g;
  }
 }
 int load(const Tune&a,const Tick&e)const{
  if(a.feat<4||a.feat==7)return divide(s[key(a.feat,e)],a.shift);
  int c=a.feat==4?3:a.feat==5?1:2;
  return divide(int(s[e.role])+int(s[38+key(c,e)]),a.shift+1);
 }
 static inline void touch(int16_t&cell,int delta,int k){cell=clamp(int(cell)-divide(cell,k)+delta,-32767,32767);}
 void update(const Tune&a,const Tick&e){
  const int p=pmass(e.base),q=pmass(e.flux);
  const int delta=divide(2*(1024*e.y-q)-a.weight*(q-p),3);
  int k=a.clock+(a.scale?info_clock(q):0);
  touch(s[key(a.feat,e)],delta,k);
  if(a.feat>=4&&a.feat<=6){
   int c=a.feat==4?3:a.feat==5?1:2;touch(s[38+key(c,e)],delta,k);
  }
 }
};
