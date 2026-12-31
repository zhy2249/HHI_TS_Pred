// Maximal priced freedom of a 4-state machine at a fixed TU entry.
// No entropy coding, pixel operations, reference software or I/O.
#include <cmath>
#include <algorithm>
#include <array>
#include <cstdint>
using namespace std;
constexpr double INF=1e35;
inline int sw(int s){return ((s&1)<<1)|(s>>1);}
inline int nom(int idx,double h){
 if(!idx)return 0;
 int v=int(idx*h+.5),w=int((idx+1)*h+.5);
 return min(32767,v+(63/idx*(w-v))/1024);
}
inline double price(const double*r,int m){return m<=15?r[m]:r[15]+2*log2(m/15.);}
struct Score{double c,d;};
struct Trace{int m,s;};
extern "C" void costs(int count,const int*len,const double*x,const int*old,const double*wt,const double*scale,const int*key,const double*tab,
 int view,int st,int gain,int mode,int shape,int delta,double trust,double*out,int*path){
 int off=0;
 Trace hist[1024][4][4];
 for(int t=0;t<count;t++){
  int L=len[t];double w=wt[t],h=scale[t];int nc=mode?4:1;
  Score prev[4][4],next[4][4];
  for(int i=0;i<nc;i++) for(int s=0;s<4;s++) prev[i][s]={s?INF:0.,0};
  
  for(int j=L;j>=0;j--){
   const int k=off+j;const double xx=abs(x[k]);int a0=abs(old[k]);const double *r=tab+key[k]*16;
   const int top=max(a0,max(4,int(xx/(2*h))+4));
   const int band=j==L?1:j==0?2:0;
   for(int i=0;i<nc;i++)for(int s=0;s<4;s++)next[i][s]={INF,0};
   for(int m=0;m<=top;m++){
    if((!m&&j==L)||(view&&(!m!=!a0))||(st&&m!=a0))continue;
    int cost[2]={nom(2*m,h),nom(m?2*m-1:0,h)};
    double fees[4];for(int s=0;s<4;s++)fees[s]=price(r+1280*s,m)+(a0!=m?trust:0);
    for(int i=0;i<nc;i++){
     int f= (i>>(j%2))&1;
     for(int s=0;s<4;s++)if(prev[i][s].c<INF){
      int phase=s&1;int z=sw(s)^(m%2);
      if(mode==0&&gain==1&&!m)z=s;  // zeros freeze
      if(mode==0&&gain==2&&m>=2&&!(m&1))z=s;
      if(mode==0&&gain==3&&m>0)z^=s&1;
      if(mode==0&&gain==4&&!m)z=sw(s)^(s&1);
      if(mode==0&&gain==5&&!m)z=sw(s)^(s>>1);
      if(mode==0&&gain==6&&band==1)z^=2;
      if(mode==0&&gain==7&&m>=2)z^=1;
      if(mode==0&&gain==8&&m>=2)z^=((m>>1)&1);
      if(mode==0&&gain==9&&m==1)z^=s&1;
      int active=shape==0|| (shape==1&&band==1)||(shape==2&&j!=L)||(shape==3&&j<=3)||(shape==4&&m>=2)||(shape==5&&m==1)||(shape==6&&j*2>=L);
      double y=cost[phase];
      if(m&&active){
       double val=0;
       if(mode==1)val=f*(cost[phase^1]-y);
       if(mode==2)val=(f?-h:h);
       if(mode==3)val=(f?-h:h)*(phase?1:-1);
       if(mode==4)val=(i%2?-h:h);
       if(mode==5)val=(i%2?-h:h)*(phase?1:-1);
       if(mode==6)val=(i%2?-h:h)*((m%2)?1:-1);
       if(mode==0&&shape)val=(phase?1:-1)*h;
       int a=int(abs(val*delta)/32+.5);
       y=clamp(y+((val*delta)<0?-a:a),1.,32767.);
      }
      double d=w*(xx-y)*(xx-y);double v=prev[i][s].c+d+fees[s];
      if(v<next[i][z].c){
       next[i][z]={v,prev[i][s].d+d}; if(path)hist[j][i][z]={m,s};
      }
     }
    }
   }
   for(int i=0;i<nc;i++)for(int s=0;s<4;s++)prev[i][s]=next[i][s];
  }
  // final state low=parity over j even, high=parity over j odd
  for(int i=0;i<4;i++)for(int s=0;s<4;s++){
   int at=32*t+i*8+s*2;
   out[at]=i<nc?prev[i][s].c:INF;out[at+1]=i<nc?prev[i][s].d:0;
  }
  if(path)for(int last=0;last<4;last++)if(prev[0][last].c<INF){
   int s=last;for(int j=0;j<=L;j++){auto z=hist[j][0][s];path[4*(off+j)+last]=z.m;s=z.s;}
  }
  off+=L+1;
 }
}
