#pragma once
#include "label28.hpp"
namespace local32{
struct Grid{
 uint8_t cell[130][130]{};
 bool parity=false;int lastX=0,lastY=0,previous=0;
 int n0=0,n1=0,bad=0,bad0=0,bad1=0,refreshed=0;
 void begin(const Side&s){
  if(s.flag&40){assert(!parity);memset(cell,0,sizeof cell);refreshed++;previous=0;}
 }
 static bool nst(const Event&e){return e.c>=445&&e.c<711;}
 void neighbours(const Side&s,int*o)const{
  int x=s.val[2],y=s.val[3];assert(x<128&&y<128);
  o[0]=cell[y][x+1];o[1]=cell[y][x+2];o[2]=cell[y+1][x+1];o[3]=cell[y+1][x];o[4]=cell[y+2][x];
 }
 void post(const Event&e,const Side&s){
  if(parity){
   assert(e.role==37&&s.line==4589);
   cell[lastY][lastX]=uint8_t(8+e.y);parity=false;return;
  }
  if(which(e)<0||nst(e))return;
  int x=s.val[2],y=s.val[3],k=s.val[12];assert(x<128&&y<128&&k<=7);
  int z[5];neighbours(s,z);
  int m=0,q=0;
  for(int j=0;j<5;j++){m+=z[j];q+=z[j]>0;}
  bool mismatch=m!=s.val[14]||q!=s.val[15];
  if(!k)n0++;else n1++;
  if(mismatch){
   if(!k)bad0++;else bad1++;
   bad++;
  }
  auto&v=cell[y][x];v=uint8_t(k+e.y);
  if(k==7&&e.y){lastX=x;lastY=y;parity=true;}
 }
};
}
