// Pricing a finite family of reconstruction sets on arrays. No reference software.
#include <algorithm>
#include <array>
#include <cmath>
#include <cassert>
#include <cstdint>
using namespace std;
constexpr double inf=1e50;
inline int base(int n,double d){
 if(n==0)return 0;
 int v=int(n*d+.5),b=int((n+1)*d+.5);
 return min(32767,v+((63/n)*(b-v))/1024);
}
inline double price(const double* r,int m){return m<=15?r[m]:r[15]+2*log2(m/15.);}
struct Score{double j,r,after,matched;int changes;};
extern "C" void grades(int nt,const int*len,const double*x,const int*o,const double*w,const double*scale,const int*key,const double*rate,
 int fixed,int counter,int span,double trust,int start,const double*post,double*result){
 int offset=0;
 for(int t=0;t<nt;t++){
  int L=len[t];double d=scale[t],wt=w[t];
  if(L<start){offset+=L+1;continue;}
  // old, 7/8, 3/4; price for each DQ exit and one-bit carry separately
  Score prev[3][8],next[3][8];
  for(auto&row:prev){for(auto&v:row)v={inf,0,0,0,0};row[0]={0,0,0,0,0};}
  long long visits=0,sites=0,active=0;
  for(int j=L;j>=0;j--){
   for(auto&row:next)for(auto&v:row)v={inf,0,0,0,0};
   int k=offset+j;const double*r=rate+key[k]*16;
   int old=abs(o[k]);double target=fixed?x[k]:abs(x[k]),second=post?post[k]:target;
   int bottom=max(1,int(target/(2*d))-span);
   int top=max(5,int(target/(1.5*d))+span+1);top=max(top,old);
   int initial=fixed==2?old:fixed&&old?bottom:(j==L?bottom:0);
   if(fixed==2|| (fixed&&!old))top=old;
   int eq=0;
   for(int m=initial;m<=top;m=m?m+1:bottom){
    if(m==0&&j==L)continue;
    if(m!=0&&m<bottom&&m!=old)continue;
    if(2*m>32767)continue;
    sites++;if(m)active++;
    int recon[2]={base(m*2,d),base(m?2*m-1:0,d)};
    double fees[4];for(int i=0;i<4;i++)fees[i]=price(r+1280*i,m)+(m!=old?trust:0);
    for(int s=0;s<8;s++)if(prev[0][s].j<inf){
     int a=s&1,b=(s>>1)&1,p=m&1;
     int lift=counter==0?((m>>1)&1):counter==1?(a^b)&p:counter==2?int(m>0):counter==3?a:0;
     int z=((s&4)^(lift<<2))|(a<<1)|(b^p);
     int u=recon[a];double fee=fees[s%4];
     for(int l=0;l<3;l++){
      double center=((8-l)*u+4)>>3;
      double dx=target-center;const auto &v=prev[l][s];
      double J=v.j+wt*dx*dx+fee;
      ++visits;
      if(J<next[l][z].j){
       double q=second-center;double base0=target-u;
       next[l][z]={J,v.r+fee,v.after+wt*q*q+fee,v.matched+wt*base0*base0+fee,v.changes+(m!=old)};
      }
     }
    }
    (void)eq;
   }
   for(int l=0;l<3;l++)copy(next[l],next[l]+8,prev[l]);
  }
  double *r=result+123*t;
  for(int l=0;l<3;l++)for(int s=0;s<8;s++){
   auto v=prev[l][s];int k=5*(8*l+s);r[k]=v.j;r[k+1]=v.r;r[k+2]=v.after;r[k+3]=v.matched;r[k+4]=v.changes;
  }
  r[120]=visits;r[121]=sites;r[122]=active;offset+=L+1;
 }
}
