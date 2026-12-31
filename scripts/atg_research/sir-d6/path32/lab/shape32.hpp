#pragma once
#include "line32.hpp"
namespace shape32{
constexpr int features=24;
struct Feature{
 int i,domain,v[features];
 void bind(const local32::Signal&r,const Event&e,const Side&s){
  assert(r.valid);
  auto*z=r.x;auto*t=s.val;
  int x=t[2],y=t[3],xs=t[4],ys=t[5];
  auto sign=[](int a){return (a>0)-(a<0);};
  int o=t[15],m=t[14],k=min(4,int(t[12]));bool alt=local32::Grid::nst(e);
  assert(r.sum()==m&&r.count()==o&&o<=5&&m<=45);
  domain=k+5*alt;
  i=(domain*6+o)*46+m;
  int mask=0,energy=0,large=0,odd=0,maxi=0;
  for(int j=0;j<5;j++){
   mask|=(z[j]>0)<<j;energy+=z[j]*z[j];large+=z[j]>1;odd+=z[j]&1;maxi=max(maxi,int(z[j]));
  }
  int a=z[0]+z[3],b=z[1]+z[4],d=z[2];int p=z[0]-z[3],q=z[1]-z[4];
  int xa=sign(x-y),off=sign((x-xs)-(y-ys));int ta=(z[0]>0)+(z[3]>0),tb=(z[1]>0)+(z[4]>0);
  int j=0;auto put=[&](int x){assert(x>=0&&x<32);v[j++]=x;};
  put(0);put(mask);
  put(a);put(d);put(ta*3+tb);put(maxi);put(large);put(odd);
  put(clamp(a-b+15,0,31));put(clamp(4*d-m+15,0,31));
  put(abs(p));put(abs(q));put(3*(1+sign(p))+1+sign(q));
  put((1+xa)*10+abs(p));put(p*xa+9);put(q*xa+9);put(1+sign(p*q));
  put(off*p+9);put(min(31,x+y));put((x==0)+2*(y==0)+4*(x==1)+8*(y==1));
  put(min(31,int(t[8])*2+int(t[7]&1)));put(min(31,int(t[6])-1+16*(t[7]&1)));
  put(min(31,(o*energy-m*m+2)/5));
  put(alt?z[0]:min(31,4*min(7,x)+min(3,y)));
  assert(j==features);
 }
};
constexpr int count=10*46*6;
}
