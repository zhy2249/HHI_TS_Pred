#include "flex30.hpp"
#include "wire30.hpp"
namespace delta30{
void example(){
 setup();pull29::load();united30::Wrapper<4,4,false> p;
 p.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
 auto m=files("select").at(0);Source data(m,"select");p.reset();
 ostringstream head,lanes;
 head<<"stream,no,context,slot,task,raw,S,C,y,k0,k1,k2,k3,sum,stage,q,error\n";
 lanes<<"j,x,D,H,F0,F1,F2,F3,F,a,k,b0,b1,r,rawTerm,sumTerm,gamma,v,W,obs,Z,term,M,gate,drive,after,Dafter\n";
 for(int i=0;i<1024;i++){
  auto&e=data.x[i];if(e.role==37)continue;
  auto&s=data.s[i];Token t;t.bind(e,s,data.score[i],data.signedSum[i],0,e.y);auto before=p.memory;
  p.amount=t.s;p.secondary=t.c;int q=p.query(e,s);p.commit(e.y);
  if(i<80||e.role!=13||!e.y||t.s==0)continue;
  int16_t h[8],d[8],z[8],newH[8],newD[8];auto x=t.obs();
  memcpy(h,before.h.h,16);memcpy(d,before.live[e.role].d,16);memcpy(z,&x,16);
  memcpy(newH,p.memory.h.h,16);memcpy(newD,p.memory.live[e.role].d,16);
  auto&v=p.weights.fixed.items[t.slot];auto&u=p.weights.readout[e.role];
  int total=0;int err=1024*int(e.y)-2*q-1;
  for(int j=0;j<8;j++){
   lanes<<j<<','<<z[j]<<','<<d[j]<<','<<h[j];int f=0;
   for(int k=0;k<4;k++){
    int s=int((p.weights.book.term[t.key.id(k)]>>(8*(j%4)+4*(j/4)))&15)-8;
    f+=64*s;lanes<<','<<s;
   }
   int w=v.w[j]+((u.u[j]*((e.u>>1)-128)+64)>>7)+((u.v[j]*t.s+32)>>6);
   int obs=64*v.correction[j]+((d[j]+2)>>2);
   int Z=(h[j]+f+4)>>3;
   int term=64*Z*w+obs*z[j];total+=term;
   int a=(v.decay[0][j]*(h[j]+f)+128)>>8;
   int gamma=p.weights.temporal[e.role][j],gate=(gamma*f+32)>>6;
   int k=(v.drive[0][j]*t.s+4)>>3;
   assert(clamp(a-f+gate+k+16*v.bias[e.y][j],-12288,12288)==newH[j]);
   lanes<<','<<f<<','<<int(v.decay[0][j])<<','<<int(v.drive[0][j])<<','<<int(v.bias[0][j])<<','<<int(v.bias[1][j])<<','<<int(v.w[j])<<','<<int(u.u[j])<<','<<int(u.v[j])<<','<<gamma<<','<<int(v.correction[j])<<','<<w<<','<<obs<<','<<Z<<','<<term<<','<<a<<','<<gate<<','<<k<<','<<newH[j]<<','<<newD[j]<<'\n';
  }
  int score=64*t.s+((total+32)>>6);assert(q==step28::row(t.u,score));
  head<<m.id<<','<<i<<','<<e.c<<','<<int(t.slot)<<','<<int(e.role)<<','<<e.u<<','<<t.s<<','<<t.c<<','<<int(e.y);
  for(int k=0;k<4;k++)head<<','<<t.key.id(k);
  head<<','<<total<<','<<score<<','<<q<<','<<err<<'\n';
  auto a=head.str(),b=lanes.str();p5::save5("path30/tables/example.csv",a.data(),a.size());p5::save5("path30/tables/lanes.csv",b.data(),b.size());return;
 }
 abort();
}
}
int main(){delta30::example();}
