// Offline min-plus price frontier, on independent historical observations.
// No codec, predictions, bins, stream input, stream output or probability model.
#include <array>
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cassert>
struct V{double sum,d,r,count,touched;};
static constexpr double inf=1e40;
inline V plus(V x,V y){return {x.sum+y.sum,x.d+y.d,x.r+y.r,x.count+y.count,x.touched+y.touched};}
using Tab=std::array<V,256>;
static void reset(Tab& a,int n){for(int j=0;j<n;j++)a[j]={inf,0,0,0,0};}
static int column(int w,int slot){
 if(w==1)return 1;
 // low-order parity and delayed parity checks. Work modulo a fixed sequence of binary column masks.
 int e=(1<<(w-1))-1;
 int c=(slot*5+slot*slot*2+slot/4+3)&e;
 return 1+(c<<1);
}
extern "C" void bill(int n,int W,int N,int full,const int *ep,const int *sign,const double*cost,double*output){
 const int size=1<<W;
 int need=0,t=0;Tab a,b,c;reset(a,size);a[0]={0,0,0,0,0};
 V ans=a[0];double billed=0,carried=0,wait=0,work=0,blocks=0;
 for(int p=0;p<n;p++){
  if(need==N){
   if(ep[p]==0){++wait;continue;}
   int val=sign[p]&1;reset(b,size);
   for(int j=val;j<size;j+=2)b[j>>1]=a[j];
   std::swap(a,b);++t;need=0;
   V e={inf,0,0,0,0};
   for(int j=0;j<size;j++)if(a[j].sum<e.sum)e=a[j];
   ans=e;
   billed=t;carried=t*N;blocks=wait;continue;
  }
  reset(b,size);reset(c,size);
  for(int h=0;h<16;h++){
   const double*z=cost+(p*16+h)*4;if(z[0]>=1e25)continue;
   int k=0;
   for(int l=0;l<(full?4:2);l++)if(h&(1<<l)){
    int v=column(W,(need*4+l+t*7)%61);
    if(l>=2 && W>1)v^=1;
    k^=v;
   }
   if(z[0]<c[k].sum)c[k]={z[0],z[1],z[2],z[3],z[0]>1e-9?1.:0.};
  }
  for(int k=0;k<size;k++)if(c[k].sum<inf){
   for(int j=0;j<size;j++)if(a[j].sum<inf){
    int dst=k^j;
    work++;
    if(a[j].sum+c[k].sum<b[dst].sum)b[dst]=plus(a[j],c[k]);
   }
  }
  std::swap(a,b);need++;
 }
 double vals[]={billed,ans.sum,ans.d,ans.r,ans.count,ans.touched,carried,blocks,work};
 std::copy_n(vals,9,output);
}
