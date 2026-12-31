#pragma once
#include <algorithm>
#include <cstdint>
#include <cassert>
namespace axis34 {
constexpr int ncol=80;
static inline int len(int v){return v?32-__builtin_clz(unsigned(v)):0;}
struct Prefix {
 int count=0,nz=0,sum=0,big=0,run=0,prev=0,width=0,high=0,last=0,tail=0;
 void add(int r,int x,int y){
  count++;nz+=(r>0);sum+=r;big+=(r>1);run=r?0:std::min(31,run+1);
  if(r){width=std::max(width,x);high=std::max(high,y);last=x+y;}
  tail=((tail<<1)+(r>0))&255;
  prev=r;
 }
};
struct Keys {
 uint8_t a[ncol]{};
 template<class T>void make(const T*t,int plane,int mode,int qual,int raw,const Prefix&h){
  int w=t[0],ht=t[1],x=t[2],y=t[3],u=t[4],v=t[5],step=t[6]-1,st=t[7],n=t[8],g=t[9],budget=t[10],gap=t[11],first=t[12],edge=t[13],m=t[14],o=t[15];
  assert(first<=1&&step>=0&&step<16&&st<4&&n<16&&g<=n&&m>=o);
  int i=0,l=x+y,r=u+v,inter=qual>>5,qp=qual&31,z=m-o;
  auto add=[&](int p){a[i++]=std::clamp(p,0,31);};
  auto c3=[](int x0){return std::clamp(x0,0,3);};
  auto c7=[](int x0){return std::clamp(x0,0,7);};
  auto pair=[&](int s,int d){add(4*c7(s)+c3(d));};
  auto sym=[&](int s,int d){add(16*inter+4*c3(s)+c3(d));};
  int W=len(w)-1,H=len(ht)-1;
  add(r);pair(len(r),len(w+ht)-3);pair(len(u),len(v));pair(W,H-2);
  add(W+H+16*inter);sym(len(u),len(v));pair(len(r),plane-1);pair(len(w+ht),plane-1);
  add(16*inter+(qp>>1));pair(len(r),(qp-7)/3);pair(W+H-3,len(r)-1);pair(3+W-H,mode);
  add(16*inter+std::min(15,r));pair(2+W-len(u),2+H-len(v));sym(len(r)-1,W+H-5);pair(len(r),mode);
  add(l);pair(len(x),len(y));add(16+l-r);pair(3+x-u,2+y-v);
  pair(3+y-v,2+x-u);pair(len(l),len(r)-1);pair(len(r),len(l)-1);pair(len(l),(x==0)+2*(y==0));
  add(gap);pair(len(gap),len(r)-1);pair(len(gap),len(l)-1);pair(len(l),std::min(x,y));
  sym(len(l)-1,len(r)-1);add(16*inter+std::min(l,15));pair(len(l),plane-1);pair(len(l),first+2*inter);
  pair(step>>1,st);pair(n,g);pair(o,len(z));pair(len(z),st);
  add(m);add(8+m-2*o);add(12+m-3*o);pair(len(budget),step>>2);
  add(n+16*first);add(g+16*first);add(16+2*n+step-15);pair(len(gap),st);
  pair(len(z),first+2*inter);pair(n,st);pair(3+n-o,step>>2);pair(st,edge);
  pair(len(h.count),len(r)-1);pair(len(h.nz),len(h.count)-2);pair(len(h.sum),len(h.big)-1);pair(len(h.run),h.prev);
  add(h.tail&31);pair(h.prev,st);pair(len(h.count),st);pair(h.prev,len(z));
  pair(len(h.sum-h.nz),len(l)-1);pair(len(h.nz),n);pair(3+x-h.width,2+y-h.high);add(16+l-h.last);
  add(16+2*h.nz-h.count);add(16+2*h.big-h.nz);pair(len(h.sum),len(gap)-2);pair(len(h.run),st);
  int b=raw>>6;
  pair(b,st);pair(b,len(z));pair(b,len(l)-1);pair(b,len(r)-1);
  pair(b,n);pair(b,g);pair(b,step>>2);pair(b,o);
  add(raw>>4);add(16*first+(raw>>5));pair(b,inter*2+first);add(16*first+std::min(gap,15));
  pair(len(z),len(l)-1);pair(len(z),n);add(16*inter+std::min(15,z));pair(2*plane+inter,st);
  assert(i==ncol);
 }
};
}
