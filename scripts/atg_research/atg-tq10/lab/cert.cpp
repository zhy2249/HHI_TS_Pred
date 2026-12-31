// Standalone second calculation of the four terminal values. No dependence on Sheet, angles or transfer kernels.
// Full four-channel relaxation. The admissible set includes the stored magnitude in every phase.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <limits>
using namespace std;
struct Local{
 double val[4][2];
 Local(double x,double step,double w,int key,int actual,int required,const double*fees){
  auto mags=[&](int m,int a){
    if(!m)return 0.;
    int n=2*m-a;
    double d=round(step*n),u=round(step*(n+1));
    return min(32767.,floor(((1024-63/n)*d+(63/n)*u)/1024.));
  };
  int base=int(abs(x)*.5/step);
  for(int s=0;s<4;s++)for(int p=0;p<2;p++){
   double result=1.e80;
   auto submit=[&](int m){
    if((required&&!m)||m%2!=p)return;
    double y=mags(m,s%2);
    double r=fees[1280*s+16*key+min(15,m)]+(m>15?2*log2(m/15.):0);
    double cost=w*(y*y-2*abs(x)*y)+r;
    result=min(result,cost);
   };
   submit(p);submit(p+2);submit(actual);
   for(int m=max(4,base-3);m<=base+4;m++)submit(m);
   val[s][p]=result;
  }
 }
 Local(){}
};
extern "C" void independent(int n,const double*h,const double*p,const double*rate,int M,const int*rules,double*out){
 constexpr int to[4][2]={{0,1},{2,3},{1,0},{3,2}};
 for(int i=0;i<n;i++){
  const double*q=p+i*112;const double w=h[i*10],step=h[i*10+1];
  int last=int(h[i*10+2]),entry=int(h[i*10+3]);
  auto price=[&](int s,double v){return Local(v,step,w,int(q[s*7+3]),abs(int(q[s*7+4])),s==last,rate);};
  Local C[16];for(int j=0;j<=min(15,last);j++)C[j]=price(j,q[7*j]);
  for(int k=0;k<=M;k++){
   int u=k?rules[(k-1)*3]:0,v=k?rules[(k-1)*3+1]:1,idx=k?rules[(k-1)*3+2]:0;
   const int a=4096-idx*idx,b=128*idx,d=4096+idx*idx;
   Local A=price(u,(a*q[7*u]+b*q[7*v])/d),B=price(v,(a*q[7*v]-b*q[7*u])/d);
   double z[4];fill_n(z,4,1e75);z[entry]=0;
   for(int j=min(15,last);j>=0;j--){
    const Local&t=(j==u?A:j==v?B:C[j]);
    double tmp[4];fill_n(tmp,4,1e75);
    for(int s=0;s<4;s++)for(int bit=0;bit<2;bit++){
     int dest=to[s][bit];tmp[dest]=min(tmp[dest],z[s]+t.val[s][bit]);
    }
    copy_n(tmp,4,z);
   }
   copy_n(z,4,out+4*(i*(M+1)+k));
  }
 }
}
