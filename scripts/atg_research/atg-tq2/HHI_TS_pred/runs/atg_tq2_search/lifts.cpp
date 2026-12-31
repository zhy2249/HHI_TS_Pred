#include "signal.h"
#include <numeric>
#include <iostream>
#include <cmath>
using V=std::vector<double>;
static const V& dct(int n){
  static std::map<int,V> lib;
  auto&s=lib[n];if(s.empty()){
    s.resize(n*n);
    for(int y=0;y<n;y++)for(int j=0;j<n;j++)
      s[y*n+j]=cos(M_PI*y*(j+.5)/n)*sqrt((y?2.:1.)/n);
  }
  return s;
}
static V forward(const V& x,int w,int h,bool inv){
   V z(w*h),t(w*h);
   auto&W=dct(w);auto&H=dct(h);
   for(int i=0;i<h;i++)for(int a=0;a<w;a++)for(int b=0;b<w;b++)
     t[i*w+a]+=x[i*w+b]*(inv? W[b*w+a]:W[a*w+b]);
   for(int a=0;a<h;a++)for(int b=0;b<h;b++)for(int i=0;i<w;i++)
     z[a*w+i]+=t[b*w+i]*(inv? H[b*h+a]:H[a*h+b]);
   return z;
}
double dot(const V&x,const V&y){return inner_product(x.begin(),x.end(),y.begin(),0.);}
int main(int argc,char**argv){
  if(argc!=3)return 1;
  ifstream input(argv[1],ios::binary);ofstream out(argv[2]);if(!input||!out)return 2;
  int id=0;Head u;Item q[1024];out<<setprecision(14);
  out<<"id,poc,intra,w,h,qp,nz,nac,scale,orig,zero,acenergy,d1,d2";
  for(int i=0;i<4;i++)out<<",m"<<i<<",c"<<i;
  for(int i=0;i<4;i++)for(int j=0;j<=i;j++)out<<",r"<<i<<j;
  out<<"\n";
  while(input.read((char*)&u,sizeof(u))){
    const int n=u.w*u.h; if(n<16||n>1024||!input.read((char*)q,n*sizeof(Item)))return 3;
    Scale sc(u);
    V base(n),x(n),miss(n),mask(n),e(n);int ac=0,nonzero=0;int s=0;
    for(int j=n-1;j>=0;j--){
       auto p=q[j].pos;
       if(p>=n||p<0||sc(rec(s,q[j].q))!=q[j].z)throw runtime_error("DQ");
       s=tr(s,q[j].q);
       x[p]=q[j].x/sc.unit;base[p]=q[j].z/sc.unit;
       e[p]=x[p]-base[p];
       mask[p]=int(!q[j].q&&p!=0);miss[p]=x[p]*mask[p];
       if(q[j].q){nonzero++;ac+=p!=0;}
    }
    if(nonzero!=u.nz)throw runtime_error("support");
    base[0]=0; // DC is frozen, including when the DC label is zero.
    double en=dot(base,base);auto r=forward(base,u.w,u.h,true);
    if(abs(dot(r,r)-en)>1e-7*(1+en))throw runtime_error("scale");
    array<V,4> delta;double clips[2]={1./sqrt(3.),max(1./sqrt(3.),sqrt(en/n))};
    for(int k=0;k<2;k++){
       V v(n),g(n);double t=clips[k];double t2=sqrt(2.)*t;
       for(int i=0;i<n;i++){
           v[i]=-clamp(r[i],-t,t);
           auto pair=[&](int j){double p=clamp(r[i]-r[j],-t2,t2)/8.;g[i]-=p;g[j]+=p;};
           if(i%u.w)pair(i-1);
           if(i>=u.w)pair(i-u.w);
       }
       delta[2*k]=forward(v,u.w,u.h,false);delta[2*k+1]=forward(g,u.w,u.h,false);
    }
    out<<id++<<','<<u.p<<','<<u.intra<<','<<u.w<<','<<u.h<<','<<u.q<<','<<nonzero<<','<<ac<<','<<sc.pixel*sc.unit*sc.unit<<','<<dot(e,e)<<','<<dot(miss,miss)<<','<<en<<','<<clips[0]<<','<<clips[1];
    for(auto&v:delta){
       for(int i=0;i<n;i++)v[i]*=mask[i];
       out<<','<<dot(x,v)<<','<<dot(v,v);
    }
    for(int i=0;i<4;i++)for(int j=0;j<=i;j++)out<<','<<dot(delta[i],delta[j]);
    out<<"\n";
  }
}
