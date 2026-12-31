#pragma once
#include "stencil32.hpp"
namespace local32{
struct Signal{
 int16_t x[5]{};bool valid=true;
 int sum()const{return x[0]+x[1]+x[2]+x[3]+x[4];}
 int count()const{return (x[0]>0)+(x[1]>0)+(x[2]>0)+(x[3]>0)+(x[4]>0);}
};
struct Scan{
 uint8_t a[130][130]{};int lastX=0,lastY=0;bool parity=false;int previous=-1;
 uint8_t n[256]{};
 void reset(){memset(a,0,sizeof a);memset(n,0,sizeof n);previous=-1;parity=false;}
 void pre(const Side&s){if(s.flag&40){assert(!parity);reset();}}
 Signal value(const Event&e,const Side&s)const{
  int x=s.val[2],y=s.val[3],p=s.val[11];assert(x<128&&y<128&&which(e)>=0);
  Signal v;
  if(Grid::nst(e)){
   v.valid=p<255;
   for(int j=0;j<5&&j<p;j++)v.x[j]=n[p-1-j];
  }else{
   v.x[0]=a[y][x+1];v.x[1]=a[y][x+2];v.x[2]=a[y+1][x+1];v.x[3]=a[y+1][x];v.x[4]=a[y+2][x];
  }
  return v;
 }
 void update(const Event&e,const Side&s,int y){
  if(parity){
   assert(e.role==37&&s.line==4589);
   a[lastY][lastX]=uint8_t(8+y);if(previous>=0)n[previous]=uint8_t(8+y);
   parity=false;return;
  }
  if(which(e)<0)return;
  lastX=s.val[2];lastY=s.val[3];int u=s.val[12];
  assert(lastX<128&&lastY<128&&u<=7&&(u>0)==(e.role!=31));
  uint8_t z=u+y;a[lastY][lastX]=z;
  previous=Grid::nst(e)?int(s.val[11]):-1;if(previous>=0)n[previous]=z;
  parity=u==7&&y;
 }
};
}

