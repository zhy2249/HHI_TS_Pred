#include <array>
#include <algorithm>
#include <cmath>
#include <cstdlib>
#include <iostream>
#include <fstream>
#include <stdexcept>
#include <vector>
using namespace std;
struct Head{int p,x,y,w,h,q,t,intra,org,pred,last,nz,lo,hi,qp,skip;};
struct Item{int q,x,z,pos;};
constexpr int F=20, S=1024;
using Shape=array<double,S>;using Basis=array<Shape,32>;
struct Gram{
 long long count=0;
 double yy=0,xy[F]{},xx[F][F]{};
 void push(const array<double,F>& f,double y,double w){
   count++;yy+=w*y*y;
   for(int i=0;i<F;i++)if(f[i]){
      double t=w*f[i];xy[i]+=t*y;
      for(int j=0;j<=i;j++)xx[i][j]+=t*f[j];
   }
 }
};
double table[6][32][32];
void transform(const Shape&x,Shape&y,int m,int n,bool forward){
 int w=1<<m,h=1<<n;
 Shape b;
 auto pass=[&](const double*src,double*dst,int a,int len,int inc){
    for(int i=0;i<len;i++){
       double t=0;
       for(int j=0;j<len;j++)t+=src[j*inc]*(forward?table[a][i][j]:table[a][j][i]);
       dst[i*inc]=t;
    }
 };
 for(int j=0;j<h;j++)pass(x.data()+j*w,b.data()+j*w,m,w,1);
 for(int j=0;j<w;j++)pass(b.data()+j,y.data()+j,n,h,w);
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 static_assert(sizeof(Gram)==(F*F+F+2)*8);
 for(int m=2;m<=5;m++){
    int n=1<<m;
    for(int i=0;i<n;i++)for(int j=0;j<n;j++)table[m][i][j]=sqrt((i?2.:1.)/n)*cos(acos(-1.)/n*(j+.5)*i);
 }
 ifstream in(argv[1],ios::binary);ofstream out(argv[2],ios::binary);
 int a[2][6]={{40,45,51,57,64,72},{57,64,72,80,90,102}};
 Gram stats[3][2][4]{};
 Head u;Item q[S];long long count=0,blocks=0;
 double sse=0,norm=0,ma=0;
 while(in.read((char*)&u,sizeof(u))){
   int n=u.w*u.h;
   if(n<1||n>1024||!in.read((char*)q,n*sizeof(Item)))throw runtime_error("record");
   int w=__builtin_ctz(u.w),h=__builtin_ctz(u.h),alt=(w+h)&1;
   int trans=5-(w+h)/2,inv=7-(u.q+1)/6-trans+alt;
   double step=ldexp(a[alt][(u.q+1)%6],-inv),factor=ldexp(1.,-2*trans+alt);
   int s=0,num=0,st[S]{},level[S]{},idx[S]{};
   Shape z{},r{},f{},p[5];
   double power=0;
   for(int i=n-1;i>=0;i--){
      const auto&v=q[i];int j=v.pos;
      z[j]=v.z/step;power+=z[j]*z[j];
      level[j]=v.q;
      if(v.q){
          ++num;
          idx[j]=2*abs(v.q)-(s&1);
      }
      st[j]=s;
      s=((s&1)<<1)^((s>>1)^(abs(v.q)&1));
   }
   if(num!=u.nz)throw runtime_error("nz");
   transform(z,r,w,h,false);
   double rms=sqrt(power/n);if(rms<=0)throw runtime_error("energy");
   for(int k=0;k<5;k++){
     for(int i=0;i<n;i++){
        double x=r[i]/rms;
        int l=i%u.w?i-1:i,b=i>=u.w?i-u.w:i,rt=(i%u.w)<u.w-1?i+1:i,bot=i<(u.h-1)*u.w?i+u.w:i;
        double mean=(r[l]+r[rt]+r[b]+r[bot])*.25/rms;
        f[i]=k==0?clamp(x,-.5,.5):k==1?clamp(x,-1.5,1.5):k==2?clamp(x,-3.,3.):
             k==3?clamp(x-mean,-.5,.5):mean;
     }
     transform(f,p[k],w,h,true);
   }
   double corr[6]{},den[6]{};
   auto read=[&](int x,int y){return x<0||x>=u.w||y<0||y>=u.h?0.:clamp(z[x+u.w*y],-3.,3.);};
   int dx[]={1,0,1,1,2,0},dy[]={0,1,1,-1,0,2};
   for(int i=0;i<n;i++)if(level[i]){
     double x0=read(i%u.w,i/u.w);
     for(int j=0;j<6;j++){
        double v=read(i%u.w+dx[j],i/u.w+dy[j]);corr[j]+=x0*v;den[j]+=x0*x0;
     }
   }
   double local=0;
   for(int i=0;i<n;i++){
      const auto&v=q[i];int j=v.pos,x=j%u.w,y=j/u.w;
      int group=idx[j]?min(idx[j],3):0;int density=u.nz*8<n?0:u.nz*3<n?1:2;
      double delta=(v.x-v.z)/step;double wt=step*step*factor;local+=wt*delta*delta;ma=max(ma,abs(delta));
      array<double,F> b{};
      for(int k=0;k<5;k++)b[k]=p[k][j];
      int occL=0,occR=0;
      for(int k=0;k<6;k++){
         double l=read(x-dx[k],y-dy[k]),u0=read(x+dx[k],y+dy[k]);
         b[5+k]=l+u0;
         b[11+k]=b[5+k]*corr[k]/(den[k]+8);
         if(k!=3){occL+=l!=0;occR+=u0!=0;}
      }
      const int dir=(v.q>0)-(v.q<0);
      b[17]=dir;b[18]=dir*(occL-occR);b[19]=dir*int(st[j]>=2);
      stats[density][u.intra][group].push(b,delta,wt);
   }
   blocks++;count+=n;sse+=u.lo+65536.*u.hi;norm+=local;
 }
 out.write((char*)stats,sizeof(stats));cout<<blocks<<" "<<count<<" "<<int64_t(sse)<<" "<<int64_t(norm)<<" "<<ma<<endl;
}
