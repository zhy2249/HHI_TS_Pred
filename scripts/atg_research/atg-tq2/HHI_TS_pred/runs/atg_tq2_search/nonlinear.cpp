#include "signal.h"
#include "dct.h"
#include <numeric>
using namespace std;
struct Map{
 int w,h,n;V lam;
 explicit Map(int width,int height):w(width),h(height),n(w*h),lam(n){
    for(int i=0;i<n;i++)lam[i]=4*pow(sin((i%w)*M_PI/(2*w)),2)+4*pow(sin((i/w)*M_PI/(2*h)),2);
 }
 V analysis(const V& a,bool clip=true)const {
   V r=forward(a,w,h,true),x(n);
   double t=sqrt(2./3.);
   for(int i=0;i<n;i++){
      auto edge=[&](int j){double g=r[i]-r[j];if(clip)g-=clamp(g,-t,t);x[i]+=g;x[j]-=g;};
      if(i%w)edge(i-1);
      if(i>=w)edge(i-w);
   }
   return forward(x,w,h,false);
 }
 V step(const V&a,const V&locked,bool anchored=false)const{
    V out=analysis(a);
    for(int i=0;i<n;i++)out[i]=(!i||locked[i]|| (anchored&&i==0))?locked[i]:out[i]/(8+lam[i]);
    return out;
 }
 static double hub(double x){double t=sqrt(2./3.);return abs(x)<=t?.5*x*x:t*abs(x)-t*t*.5;}
 double phi(const V&a)const{
    auto r=forward(a,w,h,true);double sum=0;
    for(int i=0;i<n;i++){if(i%w)sum+=hub(r[i]-r[i-1]);if(i>=w)sum+=hub(r[i]-r[i-w]);}
    return .5*dot(a,a)+sum/8;
 }
};
int main(int argc,char**argv){
 if(argc!=3)return 1;
 ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
 int id=0;Head u;Item q[1024];out<<setprecision(12);
 out<<"id,poc,w,h,QP,nz,ac,patt,erased,forced,destroy,pred1,pred5,den,initial_final,A1,B1,A5,B5,C1,C5,E5,sgap,peak\n";
 while(input.read((char*)&u,sizeof(u))){
    const int n=u.w*u.h;if(n<16||n>1024||!input.read((char*)q,n*sizeof(Item)))return 3;
    Scale sc(u);Map T(u.w,u.h);V a(n),x(n),miss(n),e(n);int nAC=0,mask=0,s=0;
    auto cls=[&](int p){return (p%u.w&1)+2*((p/u.w)&1);};
    for(int i=n-1;i>=0;--i){
       int p=q[i].pos;
       if(p>=n||p<0||sc(rec(s,q[i].q))!=q[i].z)throw runtime_error("nominal");
       s=tr(s,q[i].q);
       x[p]=q[i].x/sc.unit;a[p]=q[i].z/sc.unit;e[p]=x[p]-a[p];
       if(p&&q[i].q){++nAC;mask|=1<<cls(p);}
    }
    int reachable=__builtin_popcount(mask)>=3?15:mask;
    a[0]=0;
    double J0=T.phi(a);
    V agree=T.analysis(a,false);
    double exactBound=0;
    for(int i=0;i<n;i++)exactBound=max(exactBound,abs(agree[i]-a[i]*T.lam[i]));
    if(exactBound>1e-7)throw runtime_error("DCT diagonal");
    V first=T.step(a,a),b=first;
    double J=T.phi(b);
    if(J>J0+1e-8)throw runtime_error("non-decrease");
    for(int k=1;k<5;k++){b=T.step(b,a);double v=T.phi(b);if(v>J+1e-8)throw runtime_error("non-monotone");J=v;}
    auto next=T.step(b,a);
    int forbidden=0,P1=0,P5=0;
    double cross1=0,cross5=0,s1=0,s5=0,sq1=0,sq5=0,zero=0,gap=0,peak=0;
    for(int p=1;p<n;p++){
      if(a[p]){if(a[p]!=b[p])throw runtime_error("projection");continue;}
      if(!(reachable&(1<<cls(p)))){
        ++forbidden;if(abs(b[p])>1e-8)throw runtime_error("parity violation");
      }
      double v=first[p],t=b[p];zero+=x[p]*x[p];
      cross1+=x[p]*v;cross5+=x[p]*t;s1+=v*v;s5+=t*t;
      double q1=round(sc.unit*v)/sc.unit,q5=round(sc.unit*t)/sc.unit;
      sq1+=2*q1*x[p]-q1*q1;sq5+=2*q5*x[p]-q5*q5;
      P1+=q1!=0;P5+=q5!=0;gap+=pow(next[p]-b[p],2);peak=max(peak,abs(t));
    }
    auto scale=sc.pixel*sc.unit*sc.unit;
    out<<id++<<','<<u.p<<','<<u.w<<','<<u.h<<','<<u.q<<','<<u.nz<<','<<nAC<<','<<mask<<','<<n-nAC-1<<','<<forbidden<<','<<exactBound<<','<<P1<<','<<P5<<','<<scale*dot(e,e)<<','<<J0-J<<','<<scale*cross1<<','<<scale*s1<<','<<scale*cross5<<','<<scale*s5<<','<<scale*sq1<<','<<scale*sq5<<','<<scale*zero<<','<<sqrt(gap)<<','<<peak<<'\n';
 }
}
