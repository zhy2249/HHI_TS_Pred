#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cassert>
using namespace std;
struct Entry{double J,R;int sw;};
struct Back{int s,m;};
constexpr double inf=1e38;
inline int center13(int n,double h){
 if(n<=0)return 0;
 int v=int(n*h+.5),w=int((n+1)*h+.5);
 return min(32767,v+((63/n)*(w-v))/1024);
}
inline double price13(const double*r,int m){return m<=15?r[m]:r[15]+2*log2(m/15.);}
inline int parity3(int x){return (0x96>>x)&1;}
inline int next13(int s,int m,int j,int g){
 int a=s&1,b=(s>>1)&1,c=s>>2,p=m&1,t=(a<<1)|(b^p);
 int extra=0;
 switch(g){
  case 0:break;
  case 1:extra=(a^b)&p;break; // carry in the number of odd steps
  case 2:extra=a;break;
  case 3:extra=(j>>1)&p;break;
  case 4:extra=(m>0);break;
  case 5:extra=m>=2;break;
  case 6:extra=m>=2?1-p:0;break;
  case 7:extra=(m>>1)&1;break;
  case 8:extra=(a^b)&(m!=0);break;
  case 9:extra=(j%3==0)&p;break;
  case 10:extra=((j*3)^(j>>2)^(j>>3))&p;break;
  case 11:extra=a^((j&1)&p);break;
  case 12:extra=(m>0)?a:0;break;
  case 13:extra=(m>0)?b:0;break;
  case 14:extra=(m>0)?b:0;t=(m>0)?t:(s&3);break;
  case 15:{static constexpr int xt[]={0,5,1,6,2,4,3,7,2,7,3,4,0,6,1,5};return xt[s+p*8];}
  case 16:extra=a&(!p);break;
  case 17:extra=a&(!m);break;
  case 18:extra=(a^b)&p; t=(m>0)?t:(s&3);break;
  case 19:extra=(p&b);break;
  case 20:extra=(!m);break;
 }
 return t|((extra^c)<<2);
}
extern "C" void solve(int nt,const int*L,const double*X,const int*O,const double*W,const double*D,const int*key,const double*tab,
 int fixed,int g,int proj,int width,int shape,int terminal,int cut,double trust,int span,double*out,int*trace,int*head){
 Back hist[1024][8];int off=0;
 for(int t=0;t<nt;t++){
  int last=L[t];double h=D[t],w=W[t];Entry v[8],z[8];
  long long ops=0;
  for(int k=0;k<8;k++)v[k]={k?inf:0,0,0};
  const int S=g==0?4:8;
  for(int j=last;j>=0;j--){
   int k=off+j;double x=abs(X[k]);const double*r=tab+key[k]*16;
   int a0=abs(O[k]);int upper=max(4,int(x/(2*h))+4);
   int lb=max(1,int(x/(2*h))-span);int ub=min(upper,int(x/(2*h))+span+1);
   if(fixed==2)lb=ub=a0;
   for(int s=0;s<S;s++)z[s]={inf,0,0};
   auto put=[&](int m){
    if((!m&&j==last)||(fixed&&(!a0!=!m)))return;
    double toll[4];for(int s=0;s<4;s++)toll[s]=price13(r+s*1280,m)+(a0!=m?trust:0);
    int y[2]={center13(2*m,h),center13(2*m-1,h)};
    bool scope=shape==0||(shape==1&&m==1)||(shape==2&&m>=2)||(shape==3&&j==0)||(shape==4&&j!=0)||(shape==5&&m<=2)||(shape==6&&j<=3);
    for(int s=0;s<S;s++)if(v[s].J<inf){
     int a=s&1,c=s>>2;int zz=next13(s,m,j,g);
     double y0=y[a];
     if(m&&scope&&width){
      int control=parity3(s&proj);double delta=(y[control]-y[a])*(double)width/32.;
      if(proj>=8){
       int pol=parity3(s&(proj%8));
       if(proj>=16)pol^=m&1;
       delta=(pol?1:-1)*h*width/32.;
      }
      int shift=int(floor(abs(delta)+.5));
      y0=clamp(y0+(delta<0?-shift:shift),1.,32767.);
     }
     double fee=toll[s&3];double cost=v[s].J+w*(x-y0)*(x-y0)+fee;
     ops++;
     if(cost<z[zz].J){z[zz]={cost,v[s].R+fee,v[s].sw+(m!=a0)};if(trace)hist[j][zz]={s,m};}
     (void)c;
    }
   };
   if(j!=last&&!(fixed==2&&a0))put(0);
   if((!fixed||a0)&&ub>0){for(int m=lb;m<=ub;m++)put(m);}
   for(int s=0;s<S;s++)v[s]=z[s];
  }
  double *b=out+22*t;
  int best=0;for(int s=0;s<8;s++){
   b[s]=v[s].J;b[8+s]=v[s].R;if(v[s].J<v[best].J)best=s;
  }
  int sel=best;
  if(terminal&&last>=cut&&head[t]>=0){
   double a0=inf;
   for(int s=0;s<S;s++)if(parity3(s&terminal)==head[t]&&v[s].J<a0){sel=s;a0=v[s].J;}
  }
  b[16]=best;b[17]=sel;b[18]=ops;b[19]=v[best].sw;b[20]=v[sel].sw;b[21]=S;
  if(trace&&v[sel].J<inf){
   int s=sel;
   for(int j=0;j<=last;j++){
    auto x=hist[j][s];trace[2*(off+j)]=x.s;trace[2*(off+j)+1]=x.m;s=x.s;
   }
   assert(s==0);
  }
  off+=last+1;
 }
}
