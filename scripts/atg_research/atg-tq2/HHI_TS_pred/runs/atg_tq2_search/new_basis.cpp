#include <cassert>
#define main archived_method
#include "nonlinear.cpp"
#undef main
#include "shape.h"
#include <cstdlib>
int main(int argc,char**argv){
  if(argc!=3)return 1;
  ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
  int id=0;Head u;Item q[1024];out<<setprecision(13);
  out<<"id,poc,w,h,Q,nz,zeros,active,den,base,flat,incoming,full,full_float,flat_float,base_float";
  for(int j=6;j<=24;j++)out<<",a"<<j<<",b"<<j<<",c"<<j;out<<"\n";
  while(input.read((char*)&u,sizeof(u))){
    int n=u.w*u.h;
    if(n<16||n>1024||!input.read((char*)q,n*sizeof(Item)))return 3;
    int s=0,count=0;Map T(u.w,u.h);Scale sc(u);V z(n),x(n),L(n),e(n);
    vector<Costs> prefix(n);Costs a{0,INF,INF,INF},b{};
    vector<int> phase(n),idx(n);
    for(int i=n-1;i>=0;i--){
       int p=q[i].pos;
       x[p]=q[i].x/sc.unit;
       z[p]=q[i].z/sc.unit;e[p]=x[p]-z[p];
       phase[i]=s;
       int k=idx[i]=rec(s,q[i].q);assert(sc(k)==q[i].z);
       prefix[i]=a;a=advance(a,k,false);s=tr(s,q[i].q);
    }
    z[0]=0;auto g=T.analysis(z);double factor=sc.unit*sc.unit*sc.pixel;
    double gain[7]{},A[25]{},B[25]{},C[25]{};int active=0;
    for(int i=0;i<n;i++){
       int p=q[i].pos;
       if(p&&!q[i].q){
          count++;
          auto w=cell(0,prefix[i],b);assert(w.rhs==w.lhs&&w.lhs>=6);
          int j=w.lhs;double value=j/12.,tau=(2-(phase[i]&1))*.5;
          double r=g[p],lambda=T.lam[p];
          double old=r/(8+lambda);A[j]+=factor*x[p]*old;B[j]+=factor*old*old;C[j]+=1;
          double p0=r/(24+lambda),p1=r*tau*tau/(24+lambda*tau*tau);
          double p2=r*value*value/(24+lambda*value*value);
          double vals[]={old,p0,p1,p2,p2,p0,old};
          active+=round(p2*sc.unit)!=0;
          for(int m=0;m<7;m++){
             double v=vals[m];
             if(m<4)v=round(sc.unit*v)/sc.unit;
             gain[m]+=factor*(2*x[p]*v-v*v);
          }
       }
       b=advance(b,idx[i],true);
    }
    out<<id++<<','<<u.p<<','<<u.w<<','<<u.h<<','<<u.q<<','<<u.nz<<','<<count<<','<<active<<','<<dot(e,e)*factor;
    for(auto v:gain)out<<','<<v;
    for(int j=6;j<=24;j++)out<<','<<A[j]<<','<<B[j]<<','<<C[j];out<<'\n';
  }
  return 0;
}
