// Numerical dynamic programming over stored projection vectors. No codec linkage.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cassert>
using namespace std;
constexpr double huge=1e60;
struct Link{int parent,level;double price;};
static inline int next4(int s,int m){return ((s>>1)^(m&1))+2*(s&1);}
static inline int atom(int k,double g){
 if(!k)return 0;
 int a=int(g*k+.5),b=int(g*(k+1)+.5);
 return min(32767,(1024*a+(63/k)*(b-a))>>10);
}
static inline double fee(const double*p,int m){return m<15?p[m]:p[15]+2*log2(m/15.0);}
// distance in units of whole reference bits. All four terminal actions are returned.
extern "C" void minimize(int count,int n,const int*project,const double*step,const double*weight,
 const int*pool,const int*ix,const double*R,const double*last,const int*scan,
 int first,double rho,int span,int*mag,int*dec,double*score){
 for(int a=0;a<count;a++,project+=n){
  double v[4]={huge,huge,huge,huge},without=0,w=weight[a],d=step[a];
  Link history[1024][4];
  auto rate=R+pool[a]*22*5*16;
  for(int j=n-1;j>=0;j--){
   int x=abs(project[scan[j]]);
   auto pay=rate+ix[j]*80;
   double up[4]={huge,huge,huge,huge},zero=w*x*x;
   for(int s=0;s<4;s++)if(v[s]<huge*.5){
    int r=next4(s,0);
    up[r]=v[s]+zero+rho*pay[16*s];
    history[j][r]={s,0,pay[16*s]};
   }
   int base=int(x/(2*d));
   for(int m=max(1,base-span);m<=max(2,base+span+1);++m){
    int b=2*m;if(b>32767)break;
    double t0=x-atom(b,d),t1=x-atom(b-1,d);
    t0*=w*t0;t1*=w*t1;
    for(int s=0;s<4;s++){
     int r=next4(s,m);
     double p=fee(pay+16*s,m),val=v[s]+(s&1?t1:t0)+rho*p;
     if(val<up[r]){up[r]=val;history[j][r]={s,m,p};}
    }
    if(j>=first){
     int r=m&1;double p=fee(pay+64,m)+last[j],val=without+t0+rho*p;
     if(val<up[r]){up[r]=val;history[j][r]={4,m,p};}
    }
   }
   without+=zero;copy(up,up+4,v);
  }
  for(int t=0;t<4;t++,score+=4,mag+=n,dec+=n){
   int s=t,lastpos=-1,k=0;double p=0;
   for(int j=0;j<n;j++){
    int l=scan[j];int q=0,b=0;
    if(s<4&&v[t]<huge/2){
     Link u=history[j][s];p+=u.price;
     if(u.level){int sg=project[l]<0?-1:1;q=sg*u.level;b=sg*atom(2*u.level-(u.parent&1),d);lastpos=j;k+=u.level;}
     s=u.parent;
    }
    mag[l]=q;dec[l]=b;
   }
   score[0]=v[t];score[1]=p;score[2]=lastpos;score[3]=k;
  }
 }
}
extern "C" void charge(int count,int n,const int*mag,const int*pool,const int*ix,const int*scan,const double*R,const double*prior,const double*last,double*result){
 for(int i=0;i<count;i++,mag+=n,result+=4){
  double p=0,q=0;int k=n-1;while(k>=0&&!mag[scan[k]])k--;
  int state=0;double lastR=k<0?0:last[k];
  for(int j=k;j>=0;j--){
   int m=abs(mag[scan[j]]),b=0;for(int z=j+1;z<=min(k,j+4);z++)b+=min(3,abs(mag[scan[z]]));
   int ctx=((pool[i]/4*4+(j>0)+(j>3)+(j>15))*5+(b>0)+(b>1)+(b>3)+(b>7))*2+(k==j);
   p+=fee(R+((pool[i]*22+ix[j])*5+(j==k?4:state))*16,m);
   q+=fee(prior+(state*80+ctx)*16,m);
   state=next4(state,m);
  }
  result[0]=p+lastR;result[1]=q+lastR;result[2]=state;result[3]=k;
 }
}
// Spatial coordinates are in grouped scan order. Internal parity check codes choose synthesis operators.
static inline int label(int j,int m,int rule){
 constexpr int a[6]={1,2,0,0,3,1};
 if(rule==1)return (m&1)*a[j%6];
 if(rule==2)return (m>0)*(1+j%3);
 if(rule==3)return (m&1)*a[j%6]^((m>>1)&1)*(1+j%3);
 if(rule==4)return (m&1)*(1+j%3);
 return (m&1)*(j%2+1);
}
extern "C" void coset(int count,int n,const int*project,const double*step,const double*weight,
 const int*pool,const int*ix,const double*R,const double*last,const int*scan,
 int first,double rho,int span,int*mag,int*dec,double*score,int rule){
 for(int a=0;a<count;a++,project+=n){
  double v[16],without=0,w=weight[a],d=step[a];fill(v,v+16,huge);
  Link history[1024][16];auto rate=R+pool[a]*22*5*16;
  for(int j=n-1;j>=0;j--){
   int x=abs(project[scan[j]]);auto pay=rate+ix[j]*80;
   double up[16],zero=w*x*x;fill(up,up+16,huge);
   double co[4][5];int level[4][5];double rc[4][5];
   for(int s=0;s<4;s++){
     co[s][0]=zero+rho*pay[16*s];rc[s][0]=pay[16*s];level[s][0]=0;
     for(int k=1;k<5;k++)co[s][k]=huge;
   }
   int base=int(x/(2*d)),bins=rule==3?4:2;
   for(int m=max(1,base-span);m<=max(2,base+span+1);++m){
    int b=2*m;if(b>32767)break;
    double t0=x-atom(b,d),t1=x-atom(b-1,d);
    t0*=w*t0;t1*=w*t1;int k=1+m%bins;
    for(int s=0;s<4;s++){
     double p=fee(pay+16*s,m),val=(s&1?t1:t0)+rho*p;
     if(val<co[s][k]){co[s][k]=val;level[s][k]=m;rc[s][k]=p;}
    }
    if(j>=first){
     int r=(m&1)+4*label(j,m,rule);double p=fee(pay+64,m)+last[j],val=without+t0+rho*p;
     if(val<up[r]){up[r]=val;history[j][r]={16,m,p};}
    }
   }
   for(int s=0;s<4;s++)for(int k=0;k<=bins;k++)if(co[s][k]<huge*.5){
     int m=level[s][k],p0=next4(s,m)+4*label(j,m,rule);
     for(int u=0;u<16;u+=4){
       int r=p0^u;double val=v[s+u]+co[s][k];
       if(val<up[r]){up[r]=val;history[j][r]={s+u,m,rc[s][k]};}
     }
   }
   without+=zero;copy(up,up+16,v);
  }
  for(int t=0;t<4;t++,score+=4,mag+=n,dec+=n){
   int s=int(min_element(v+4*t,v+4*t+4)-v);
   double cost=v[s],p=0;int lastpos=-1,k=0;
   for(int j=0;j<n;j++){
    int l=scan[j],q=0,b=0;
    if(s<16&&cost<huge/2){
     Link u=history[j][s];p+=u.price;
     if(u.level){int sg=project[l]<0?-1:1;q=sg*u.level;b=sg*atom(2*u.level-(u.parent&1),d);lastpos=j;k+=u.level;}
     s=u.parent;
    }
    mag[l]=q;dec[l]=b;
   }
   score[0]=cost;score[1]=p;score[2]=lastpos;score[3]=k;
  }
 }
}
