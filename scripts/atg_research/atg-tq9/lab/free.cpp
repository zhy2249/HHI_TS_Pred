// Second, independent numerical recurrence. Start a word at any position <= the old last.
// Cost relative to all-zero distortion. No entropy engine or pixel reconstruction.
#include <cmath>
#include <algorithm>
using namespace std;
extern "C" void freecost(int nt,const int*L,const double*X,const double*W,const double*D,const double*Q,
 const int*key,const double*rate,const int*intra,const int*par,int typ,int policy,double penalty,double*out){
 int off=0;
 for(int b=0;b<nt;b++){
  int ell=L[b];double v[4]={1e90,1e90,1e90,1e90};int last[4]={};
  for(int j=ell;j>=0;j--){
   const int i=off+j;double x=abs(X[i]);int nk=key[i]&~1;
   double u=Q[b]*x;int first=max(1,int(floor(u-(typ?1.25:1.5))));
   int end=u<(typ?1.75:1.5)?2:first+3;
   double z[4]={1e90,1e90,1e90,1e90};int zl[4]={};
   for(int a=-1;a<4;a++){
    bool start=a==-1;
    if(start&&policy==0&&j!=ell)continue;
    if(!start&&v[a]>=1e85)continue;
    int s=max(0,a);
    const double *r=rate+16*(80*s+nk+start);
    int row=start?0:j>0?1:(s==2&&typ==3?3:2);
    const int *theta=par+16*intra[b]+4*row;
    for(int n=0;n<=end;n++){
     if((n==0&&start)||(n>0&&(n<first||(n&1)!=(s&1))))continue;
     int m=(n+1)/2;
     double h=D[b],c=0;
     if(n){
       double l=floor(h*n+.5),l1=floor(h*(n+1)+.5);
       int shift=63/n+(n<=4?theta[n-1]:0);
       c=min(32767.,floor((l*1024+shift*(l1-l))/1024));
     }
     double fee=m<=15?r[m]:r[15]+2*log2(m/15.);
     double init=policy==0?0:penalty*(1+log2(j+1.));
     double val=(start?init:v[a])+W[b]*c*(c-2*x)+fee;
     int t=(s>>1)^(m&1)^((s&1)<<1);
     if(j==1){
       if(typ==3&&!(t&1)&&(m&1))t^=2;
       if((typ==1||typ==2)&&t==2)t=0;
     }
     if(val<z[t]){z[t]=val;zl[t]=start?j:last[a];}
    }
   }
   copy(z,z+4,v);copy(zl,zl+4,last);
  }
  int t=min_element(v,v+4)-v;
  bool empty=policy==2&&v[t]>=0;
  out[b*2]=empty?0:v[t];out[b*2+1]=empty?-1:last[t];off+=ell+1;
 }
}
