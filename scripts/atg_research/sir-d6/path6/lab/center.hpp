#pragma once
#include "events.hpp"
namespace d6 {
struct Code{
 const char*key;
 int law,shift,forget,scale,clip,active=0;
};
constexpr Code table6[]={
 {"nearest",0,9,10,0,15},{"nearest6",0,8,10,0,15},{"fading",0,9,8,0,15},
 {"curv",1,9,10,0,15},{"curv2",1,8,10,0,15},{"curv3",1,10,10,0,15},
 {"split",2,9,10,0,15},{"split2",2,8,10,0,15},{"split3",2,10,10,0,15},
 {"split7",2,8,7,0,15},{"split8",2,8,8,0,15},{"split9",2,8,9,0,15},{"calm",2,9,11,0,15},
 {"joint",3,9,10,0,15},{"half",3,8,10,0,15},{"lin",4,9,10,0,15},{"pwr",5,9,10,0,15},
 {"q12",2,8,10,2,11},{"q10",2,8,10,3,9},{"q8",2,8,10,5,7},{"q8b",2,8,9,3,7},
 {"exp0",6,8,10,0,15},{"exp2",6,9,10,0,15},{"floor",7,8,10,0,15},{"slowest",2,10,12,0,15},
 {"coef",2,8,10,0,15,1},{"other",2,8,10,0,15,2},{"rare",2,8,10,0,15,3},
 {"bias",8,8,10,0,15},{"basis",2,8,10,0,15,4},{"semi",2,8,10,0,15,5}
};
inline int centerStep(const Code&code,const Record&e,int&state){
 int u=e.u,q=e.q;
 if(e.task==37)return q;
 if(code.active&&(code.active==1&&e.kind!=1||code.active==2&&e.kind==1||code.active==3&&q>=96&&q<416))return q;
 int s=state*(1<<code.scale);int m=min(q,511-q),p=m*2+1;
 int shift=code.shift;int v=0;
 switch(code.law){
  case 0:v=fix3::roundi(s,shift);break;
  case 1:v=fix3::roundi(int64_t(s)*p*(1024-p),shift+18);break;
  case 2:v=fix3::roundi(s,shift+(m<73)+(m<32)+(m<15)+(m<7)+(m<3));break;
  case 3:v=fix3::roundi(s,shift+(m<98)+(m<52)+(m<26)+(m<12)+(m<6));break;
  case 4:v=fix3::roundi(s*p,shift+9);break;
  case 5:v=fix3::roundi(s,shift+max(0,7-len(m)));break;
  case 6:v=fix3::roundi(s,shift+max(0,6-len(m)));break;
  case 7:v=fix3::roundi(s,shift+(m<80)+(m<34)+(m<16));break;
  case 8:v=fix3::roundi(s,shift+(m<80)+(m<34)+(m<16)+(m<7));break;
 }
 int cut=min(24,(m+3)/4);v=clamp(v,-cut,cut);
 int next=clamp(q-v,0,511);
 int a=code.active==4?q:code.active==5?q-fix3::roundi(v,1):next;
 int grad=a-u;int mx=(1<<code.clip)-1;
 int add=code.scale?fix3::roundi(grad,code.scale):grad;
 state=clamp(state+add-fix3::roundi(state,code.forget),-mx,mx);
 return next;
}
}
