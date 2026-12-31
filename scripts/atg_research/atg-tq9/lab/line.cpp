// Offline squared distances on numeric arrays only. No codec or stream I/O.
#include <algorithm>
#include <cmath>
#include <array>
#include <cstdint>
#include <vector>
using namespace std;
constexpr double BIG=1.e90;
struct Edge{double j,rate; int mag;};
struct Link{int s,m;double r;};
inline double fee(int n,double const *r) {
  return n<=15?r[n]:r[15]+2*log2(n/15.);
}
static int center(int n,double D,const int*delta) {
  if(!n) return 0;
  int a=int(floor(n*D+.5)),b=int(floor((n+1)*D+.5));
  int t=63/n+(n<65?delta[n]:0);
  return max(0,min(32767,int(floor(a+t*(b-a)/1024.))));
}
// style 0 all labels through a deterministic safe bound, style 1 nominal four,
// style 2 biased four, style 3 actual persistent q, style 4 exact within support,
// style 5 two scalar thresholds on the unit level, style 6 outside-invariant.
// J uses w*(x-d)^2 + fee. Always starts in 0, terminates in any state.
extern "C" void search(int nt,int const*L,double const*X,int const*O,double const*W,double const*D,
 double const*Q,int const*key,double const*R,int const*tr,int const*delta,int style,
 double bias,double near0,double rho,double trust,double *out,int*ms,int*ss,int trace,int stride,int variant,double* tail,int endmode){
 int off=0;vector<array<Link,4>>hist(1024);
 for(int b=0;b<nt;b++){
    int len=L[b]+1;double h=D[b],w=W[b];
    double v[4]={0,BIG,BIG,BIG},fees[4]={0};
    double useful=0;
    for(int k=len-1;k>=0;k--){
      int i=off+k;double x=abs(X[i]),u=x*Q[b];int a0=abs(O[i]);
      const double *r=R+key[i]*16;
      Edge best[4][3]; for(auto& ar:best)for(auto& e:ar)e={BIG,0,0};
      int band=(k==len-1)?1:0;
      int depth=(endmode&&k==0&&!band)?2:stride;
      auto put=[&](int a,int m){
        if(!m&&k==len-1)return;
        if(style==4&&((a0==0)!=(m==0))) return;
        if(style==6&&((a0!=m)&&(a0>=2||m>=2)))return;
        for(int aa=a;aa<=a+depth;aa+=2){
          int sub= (endmode&&k==0&&!band)?2+aa:band;
          double d=center(m?2*m-a:0,h,delta+sub*65);
          double z=x-d;
          double rate=rho*fee(m,r+(stride?aa*80*16:0))+trust*(a0!=m);
          double j=w*z*z+rate;auto&c=best[aa][m==0?0:2-m%2];
          if(j<c.j||(j==c.j&&m<c.mag))c={j,rate,m};
        }
      };
      if(style==3){put(0,a0);put(1,a0);}
      else if(style==1||style==2||style==5){
        put(0,0);put(1,0);
        int f=max(1,int(floor(u-1.5+(style==2?bias:0))));
        int end=(u<(style==1?1.5:near0))?2:f+3;
        for(int n=f;n<=end;n++){
          int y=n;
          if(style==5&&n<=4&&end>2&&u>=n+2+bias)y+=4;
          put(n%2,(y+1)/2);
        }
        if(style==5)for(int n=max(5,f);n<=min(8,end);n++)if(u<n-2+bias)put(n%2,(n-3)/2);
      }else{
        int mx=max(4,int(x/(2*h))+4);
        for(int m=0;m<=mx;m++){put(0,m);put(1,m);}
      }
      if(tail&&k==0){
        for(int s=0;s<4;s++) for(int p=0;p<3;p++)tail[nt*12+b*4+s]=min(tail[nt*12+b*4+s],best[depth?s:s&1][p].j);
      }
      double z[4]={BIG,BIG,BIG,BIG},rr[4]={0};
      for(int s=0;s<4;s++)if(v[s]<BIG){
        for(int p=0;p<3;p++){
          const auto& e=best[depth?s:s&1][p];if(e.j==BIG)continue;
          int t=tr[4*p+s];if(tail&&k==1)tail[b*12+s*3+p]=v[s]+e.j;
          if(variant){
            const bool alt=(variant==1&&band)||(variant==2&&e.mag>=3)||(variant==3&&e.mag==1&&band)||
                (variant==4&&k==1)||(variant==5&&k>0&&k%16==0)||(variant==6&&k==len-2)||
                (variant==7&&e.mag>=2)||(variant==8&&k<=3&&k>0);
            if(alt)t=tr[12+4*p+s];
          }
          if(variant==9) t=(k==0?0:(k==1&&t==2?0:t));
          if(v[s]+e.j<z[t]){
            z[t]=v[s]+e.j;rr[t]=fees[s]+e.rate;
            if(trace)hist[k][t]={s,e.mag,e.rate};
          }
        }
      }
      copy(z,z+4,v);copy(rr,rr+4,fees);
      useful+=u<1.5;
    }
    int end=min_element(v,v+4)-v;
    out[4*b]=v[end];out[4*b+1]=fees[end];out[4*b+2]=end;out[4*b+3]=useful;
    if(trace) for(int k=0;k<len;k++){
      auto a=hist[k][end];ms[off+k]=a.m;ss[off+k]=a.s;end=a.s;
    }
    off+=len;
 }
}
