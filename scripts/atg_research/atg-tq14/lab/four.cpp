// Price transfers between the SAME incoming/output DQ states.
// Numeric costs only. Signed source coefficients, ascending scan in storage.
// Locally coupled reconstruction bank for interleaved lanes 3,1 and 2,0.
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cassert>
using namespace std;
constexpr double inf=1.e55;
static int step(int s,int q){return ((s&1)*2)|((s>>1)^(q&1));}
static int center(int m,int s,double d) {
 if(!m)return 0;
 int n=2*m-(s&1),a=int(n*d+.5),b=int((n+1)*d+.5);
 return min(32767,a+(63/n*(b-a))/1024);
}
struct Price{double j,r;int m;};
struct Pair{double j,r;int a,b;};
struct Site{
 Price a[4][5]; // 0,1,2, larger odd and larger even
 int v[4][5];double src,w;int sg; bool head;
};
inline void load(Site &f,int j,int L,double x,int a0,double d,double w,const double*r,int fixed,int radius,double bias) {
 f.src=x;f.w=w;f.head=j==L;f.sg=x<0?-1:1;
 for(auto& t:f.a)for(auto&e:t)e={inf,0,0};
 int mmax=j>L?0:radius<0?max(2,a0):max(a0,max(3,int(abs(x)/(2*d))+radius));
 for(int m=0;m<=mmax;m++){
  if(!m&&j==L)continue;
  if(fixed==1&&((m>0)!=(a0>0)))continue;
  if(fixed==2&&m!=a0)continue;
  if(m>2&&m!=a0&&(radius<0||m<int(abs(x)/(2*d))-radius))continue;
  int k=m<=2?m:4-(m&1);
  int y[2]={center(m,0,d),center(m,1,d)};
  for(int s=0;s<4;s++){
    double fee=0.;
    if(j<=L)fee=(r+1280*s)[min(m,15)]+(m>15?2*log2(m/15.):0.)+(a0==m?0:bias);
    double e=abs(x)-y[s%2];double J=w*e*e+fee;
    if(J<f.a[s][k].j){f.a[s][k]={J,fee,m};f.v[s][k]=y[s%2];}
  }
 }
}
inline int key14(int m,int n,int s,int t,bool first,int I,int role){
 return (((((I*2+int(first))*2+role)*3+m)*3+n)*2+(s&1))*2+(t&1);
}
inline int adjust(const int*bank,int m,int n,int s,int t,bool first,int I,int role,int level,double d){
 int col=key14(m,n,s,t,first,I,role);
 int v=bank[col],delta=int(floor(abs(v)*d/64+.5));
 return clamp(level+(v<0?-delta:delta),m?1:-32767,32767);
}
// At a specified parity on both sites, a constraint can optionally lock each support,
// the number of nonzeros on that lane, its mass, or its joint K and mass.
inline Pair lane(const Site& x,const Site& y,int s,int t,int p,int q,int I,double d,
 int action,int restrict0,int a0,int b0,const int* bank,long long&vis){
 Pair best{inf,0,0,0};
 int ca=0,cb=0;
 int aset[3],bset[3];
 for(int j=0;j<5;j++){
  if((j&1)==p&&x.a[s][j].j<inf)aset[ca++]=j;
  if((j&1)==q&&y.a[t][j].j<inf)bset[cb++]=j;
 }
 for(int i=0;i<ca;i++)for(int j=0;j<cb;j++){
  int a=aset[i],b=bset[j];auto A=x.a[s][a],B=y.a[t][b];
  int m=A.m,n=B.m;
  if(restrict0==1&&((m>0)!=(a0>0)||(n>0)!=(b0>0)))continue;
  if((restrict0==2||restrict0==4)&&((m>0)+(n>0)!=(a0>0)+(b0>0)))continue;
  if((restrict0==3||restrict0==4)&&(m+n!=a0+b0))continue;
  if(restrict0==5&&(m!=a0||n!=b0))continue;
  if(restrict0==6&&(m==0||n==0)&&(m!=a0||n!=b0))continue;
  vis++;double J=A.j+B.j;
  if(action&&m<=2&&n<=2&&m+n){
    int a1=adjust(bank,m,n,s,t,x.head,I,0,x.v[s][a],d);
    int b1=adjust(bank,n,m,t,s,y.head,I,1,y.v[t][b],d);
    // Independent transmitted signs for a double sample, one shared sign for a single.
    double gain=(m&&n)?abs(x.src)*a1+abs(y.src)*b1:abs(x.src*a1+y.src*b1);
    J=A.r+B.r+x.w*(x.src*x.src+y.src*y.src+double(a1)*a1+double(b1)*b1-2*gain);
  }
  if(J<best.j)best={J,A.r+B.r,m,n};
 }
 return best;
}
extern "C" void joint(int nt,const int*L,const double*X,const int*O,const double*W,const double*D,const int*keys,const double*R,
 const int*In,const int*BM,const int*BS,const int*bank,int fixed,int restr,int radius,double bias,double*out,int*M,int*S) {
 int off=0;
 for(int u=0;u<nt;u++){
  int end=L[u];double d=D[u],J=0.,Rt=0.;long long vis=0;
  for(int base=0;base<=end;base+=4){
   int top=min(end,base+3);int entry=BS[off+top];
   // padded zero positions above the head start at zero
   int exit=step(BS[off+base],BM[off+base]);
   int orig[4],sq[4];Site a[4];
   
   for(int i=0;i<4;i++){
    int j=base+3-i,k=off+min(end,j);orig[i]= j<=end?BM[k]:0;
    
    load(a[i],j,end,j<=end?X[k]:0,j<=end?(radius<0?BM[k]:abs(O[k])):0,d,W[u],R+keys[k]*16,fixed,radius,bias);
   }
   double best=inf,r0=0;int bestM[4]={},bestS[4]={};
   // parities of both first sites are free, the remaining two are determined
   int A=(entry^exit)>>1,B=(entry^exit)&1;
   for(int ab=0;ab<4;ab++){
    int p[]={ab>>1,ab&1,(ab>>1)^A,(ab&1)^B};
    int s=entry;for(int i=0;i<4;i++){sq[i]=s;s=step(s,p[i]);}
    assert(s==exit);
    auto r=lane(a[0],a[2],sq[0],sq[2],p[0],p[2],In[u],d,base+3<=end,restr,orig[0],orig[2],bank,vis);
    if(r.j>=inf)continue;
    auto t=lane(a[1],a[3],sq[1],sq[3],p[1],p[3],In[u],d,base+2<=end,restr,orig[1],orig[3],bank,vis);
    if(t.j>=inf)continue;
    double F=r.j+t.j;
    if(F<best){best=F;r0=r.r+t.r;bestM[0]=r.a;bestM[1]=t.a;bestM[2]=r.b;bestM[3]=t.b;copy_n(sq,4,bestS);}
   }
   assert(best<inf);J+=best;Rt+=r0;
   for(int i=0;i<4;i++)if(base+3-i<=end){int k=off+base+3-i;M[k]=bestM[i];S[k]=bestS[i];}
  }
  out[3*u]=J;out[3*u+1]=Rt;out[3*u+2]=vis;off+=end+1;
 }
}
