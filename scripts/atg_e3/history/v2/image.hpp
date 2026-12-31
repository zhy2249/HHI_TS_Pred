#pragma once
#include "coder.hpp"
#include <cstring>
namespace e3 {
using V=std::array<int,16>;
constexpr int steps[4]={8,12,20,36};
inline void walsh(int a, int b, int c, int d, int* y){
  y[0]=a+b+c+d; y[1]=a+b-c-d; y[2]=a-b-c+d; y[3]=a-b+c-d;
}
inline V ht(const V& v){
  V tmp,w;
  for(int j=0;j<4;j++)walsh(v[j],v[j+4],v[j+8],v[j+12],&tmp[4*j]);
  for(int j=0;j<4;j++)walsh(tmp[j],tmp[j+4],tmp[j+8],tmp[j+12],&w[4*j]);
  return w;
}
inline int sse(const V& a,const V& b){
  int d=0;
  for(int j=0;j<16;j++){int t=a[j]-b[j];d+=t*t;}
  return d;
}
inline V pixels(const V& base, const V& residual,int step) {
  V z=ht(residual);
  for(int j=0;j<16;j++)z[j]=std::clamp(base[j]+(step/4)*z[j],0,255);
  return z;
}
inline V fetch(const Data& plane,int stride,int x,int y){
  V out;
  for(int i=0;i<16;i++)out[i]=plane[(y+i/4)*stride+x+i%4];
  return out;
}
inline void writeblock(Data& dst,int stride,int x,int y,const V& block){
  for(int i=0;i<16;i++)dst[(y+i/4)*stride+x+i%4]=Byte(block[i]);
}
struct MV{int x,y;};
struct Context {
  // Running frequencies use only observations already seen by the decoder.
  int zero[6]={23000,43900,51700,55900,60700,62000};
  int mode=49152;
  int spike(int band)const{
    U f=U(zero[band]);
    // Choose the closest dyadic spike from the odds of the zero event.
    U q=(f*4+1)/(65536-f);
    return std::min(12,ilog(std::max(1u,q+(q>>2))));
  }
  int prior()const{
    int a=std::max(mode,65536-mode), b=65536-a;
    int beta=std::min(6,ilog(U((a+a/3)/b)));
    return mode>=32768?beta:-beta;
  }
  void learn(int band, bool iszero){
    zero[band]+=divround((iszero?65535:1)-zero[band],64);
  }
  void route(int choice){
    mode+=divround((choice?1:65535)-mode,64);
  }
};
inline constexpr int bandOf[16]={0,1,2,3,1,2,3,4,2,3,4,5,3,4,5,5};

struct Side {
  V p0,p1,shift;
  int step,ctx,energy;
  bool same,duplicate;
};
struct Plane {
  int w,h;
  Data prev,cur;
  std::vector<MV> vectors;
  Context ctx[16]{};
  Plane(int x,int y):w(x),h(y),prev(w*h,128),cur(w*h,128),vectors(w/4+1){}
  Side prepare(int x,int y,int step,bool intra){
    int a[4],b[4],dc=0;
    for(int i=0;i<4;i++){
      a[i]=y?cur[(y-1)*w+x+i]:128;
      b[i]=x?cur[(y+i)*w+x-1]:128;
      dc+=a[i]+b[i];
    }
    if(!y && x){dc=0;for(int i=0;i<4;i++)dc+=2*b[i];}
    if(!x && y){dc=0;for(int i=0;i<4;i++)dc+=2*a[i];}
    dc=(dc+4)/8;
    int act=0;
    for(int i=0;i<4;i++){
      if(!y)a[i]=dc;
      if(!x)b[i]=dc;
      act+=std::abs(a[i]-dc)+std::abs(b[i]-dc);
    }
    Side s{};
    s.step=step;
    V spatial,flat;
    for(int i=0;i<16;i++){
      flat[i]=dc;
      int ay=i/4+1,bx=i%4+1;
      spatial[i]=(a[i%4]*bx+b[i/4]*ay+(ay+bx)/2)/(ay+bx);
    }
    MV best{0,0};
    if(intra){
      s.p0=spatial; s.p1=flat;
    }else{
      // The displacement is inferred from the decoded L-shaped template.
      int bestCost=1<<29;
      auto test=[&](int dx,int dy) {
        int xx=x+dx,yy=y+dy;
        if(xx<(x?1:0) || yy<(y?1:0) || xx+4>w || yy+4>h)return;
        int v=0;
        if(y)for(int i=0;i<4;i++)v+=std::abs(a[i]-prev[(yy-1)*w+xx+i]);
        if(x)for(int i=0;i<4;i++)v+=std::abs(b[i]-prev[(yy+i)*w+xx-1]);
        if(v<bestCost){best={dx,dy};bestCost=v;}
      };
      test(0,0);
      for(MV m:{vectors[x/4],vectors[x/4+1],x?vectors[x/4-1]:MV{0,0}})test(m.x,m.y);
      for(int stride:{4,2,1}){
        MV mid=best;
        test(mid.x-stride,mid.y);test(mid.x+stride,mid.y);
        test(mid.x,mid.y-stride);test(mid.x,mid.y+stride);
      }
      s.p0=fetch(prev,w,x+best.x,y+best.y);
      s.p1=spatial;
    }
    vectors[x/4]=best;
    V diff;
    for(int j=0;j<16;j++)diff[j]=s.p1[j]-s.p0[j];
    V freq=ht(diff);
    for(int j=0;j<16;j++)s.shift[j]=divround(freq[j],4*step);
    s.same=(s.p0==s.p1);
    s.duplicate=(s.shift==V{});
    auto delta=ht(s.shift);
    int residual=0,offset=0;
    for(int j=0;j<16;j++){
      int e=diff[j]-step/4*delta[j];
      residual+=e*e;offset+=std::abs(diff[j]);
    }
    s.energy=residual;
    s.ctx=(intra?8:0)+4*(act>=8*step)+(offset>=step*3)+(offset>=step*10)+(offset>=step*26);
    return s;
  }
  void finish(){prev.swap(cur);}
};
}
