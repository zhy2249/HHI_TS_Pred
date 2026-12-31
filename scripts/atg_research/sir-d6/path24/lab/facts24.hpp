#pragma once
#include "law21.hpp"
#include "link23.hpp"
namespace facts24 {
using namespace try21;
struct Base:link23::Engine<16,1,true,true>{
 const int16_t*agent=nullptr;unsigned j=0;
 void attach(const Source&d){load18("path23/work/core42P.bin",".");agent=d.signedSum.data();}
 int query(const Event&e,const Side&s){
  secondary=agent[j++];
  return link23::Engine<16,1,true,true>::query(e,s);
 }
};
constexpr int N=128;
struct Path{
 int n=-1;
 int start=-1;int open=0;int stage0=0,first=0;
 alignas(64)float v[N]{};
 void push(const Base&b,const Event&e,const Side&s,int q){
  auto*t=s.val;int k=t[12];int d=t[6];
  assert(k<8&&t[0]&&t[1]&&t[8]<16&&t[9]<=t[8]);
  v[0]=1;v[1]=(int(e.u)-256)/160.f;v[2]=prior[e.u]*.5f;
  v[3]=b.amount/32.f;v[4]=b.secondary/32.f;v[5]=b.filter.shift/4.f;
  v[6]=b.edge.count[31]>0?1.f:0.f;v[7]=v[1]*v[1]-.5f;
  v[8]=b.stage/6.f;v[9]=b.correction/3.f;
  v[10]=b.record==512?0.f:(b.record-b.row)/4.f;v[11]=b.residue/8192.f;
  v[12]=v[1]*v[3];v[13]=v[1]*v[4];v[14]=abs(v[3]);v[15]=len(e.run)/4.f;
  if(!b.hist.ongoing){
   n=k;start=k;open=0;first=q;stage0=b.stage;
   assert(k<=1);
   alignas(32)int16_t h[16],f[16],z[16];memcpy(h,b.state.h,32);memcpy(f,&b.same,32);memcpy(z,&b.projected,32);
   for(int i=0;i<16;i++){
    v[16+i]=(h[i]+int(f[i]))/512.f;v[32+i]=h[i]/512.f;v[48+i]=z[i]/32.f;
   }
   int width=t[0],height=t[1],a=t[2],c=t[3],u=t[4],w=t[5],nz=t[8],g=t[9],M=t[14],O=t[15],r=t[11];
   int x=a+c,y=u+w;int s0=16-d;
   v[64]=k;v[65]=v[1];v[66]=v[2];v[67]=v[3];v[68]=v[4];
   v[69]=(int(e.extra.quality&31)-14)/6.f;v[70]=float(e.extra.quality>>5);v[71]=float(s.layer)/3.f;
   v[72]=len(width)-4;v[73]=len(height)-4;v[74]=float(a)/width;v[75]=float(c)/height;
   v[76]=float(x)/8;v[77]=len(x)/4.f;v[78]=len(y)/4.f;v[79]=float(a-c)/(1+x);
   v[80]=float(M)/12;v[81]=float(O)/3;v[82]=len(M-O)/3.f;v[83]=float(M)/(1+O)*.25f;
   v[84]=d/8.f;v[85]=nz/6.f;v[86]=g/4.f;v[87]=float(nz)/(1+s0);v[88]=float(g)/(1+nz);
   v[89]=len(r)/4.f;v[90]=len(t[10])/4.f;v[91]=len(t[7])*.25f;v[92]=len(y+1)-len(x+1);
   v[93]=float((width+height)-x)/16;v[94]=min(x,4)/4.f;v[95]=float(g>=1);
   v[96]=x==0;v[97]=x==1;v[98]=x==2;v[99]=(a==0||c==0);
   v[100]=O==0;v[101]=O==1;v[102]=O>=4;v[103]=M==O;v[104]=M>=2*O+2;v[105]=M>=4*O+1;
   v[106]=nz==0;v[107]=nz==1;v[108]=g==nz;v[109]=r<=1;v[110]=r<=4;v[111]=r<=15;
   v[112]=t[7]&1;v[113]=(t[7]>>1)&1;v[114]=(t[7]>>2)&1;v[115]=(t[7]>>3)&1;
   v[116]=d==1;v[117]=d==16;v[118]=d<=4;v[119]=nz>d;
   v[120]=v[81]*v[65];v[121]=v[82]*v[65];v[122]=v[88]*v[65];v[123]=v[87]*v[65];
   v[124]=v[70]*v[65];v[125]=v[69]*v[65];v[126]=v[69]*v[82];v[127]=v[69]*v[88];
  }else{assert(k==n+1);n=k;}
  if(k>start){v[6]=stage0/8.f;v[9]=prior[first]/2;}
  open++;
 }
};
}
