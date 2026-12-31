#pragma once
#include "cum.hpp"
namespace node5 {
struct Layer{
 float head[U5]{},bias[Q][32]{};
 float pred(const Atom5&b)const{
  float v=0;for(int i=0;i<Q;i++)v+=bias[i][b.key[i]];return v;
 }
 void norm(){
  double n=0;for(float v:head)n+=v*v;
  assert(n>0);float p=1/sqrt(n);for(auto&v:head)v*=p;
 }
};
struct Array5:List{
 vector<int> nd;
 vector<float> resid;
 void load(string part){
  for(auto&m:files(part))read(m);
  int p=0;for(auto&b:blocks){nd.push_back(p);p+=b.n;}
  assert(size_t(p)==items.size());resid.resize(items.size());for(int i=0;i<p;i++)resid[i]=items[i].g;
 }
 void subtract(const Layer&a){
  for(size_t i=0;i<blocks.size();i++){
   float v=a.pred(blocks[i]);
   for(int j=nd[i];j<nd[i]+blocks[i].n;j++)resid[j]-=items[j].h*v*a.head[items[j].task];
  }
 }
};
struct Top{double score=0;int id=-1;};
inline Layer fit5(const Array5&a,float reg,int maxFields){
 Layer out;
 double G[Q][32][U5]{},H[Q][32][U5]{};
 // Initial direction from the previous response on the most informative categorical contrast.
 for(size_t i=0;i<a.blocks.size();i++){
  auto&b=a.blocks[i];
  for(int j=a.nd[i];j<a.nd[i]+b.n;j++){
   auto&t=a.items[j];int h=t.task;
   for(int k=0;k<Q;k++){int c=b.key[k];G[k][c][h]+=a.resid[j];H[k][c][h]+=t.h;}
  }
 }
 double M[U5][U5]{};int best=0;double largest=0;
 for(int k=0;k<Q;k++)for(int b=0;b<32;b++){
  double z[U5];for(int u=0;u<U5;u++)z[u]=G[k][b][u]/sqrt(H[k][b][u]+reg);
  for(int u=0;u<U5;u++)for(int v=0;v<U5;v++)M[u][v]+=z[u]*z[v];
 }
 for(int u=0;u<U5;u++)if(M[u][u]>largest){best=u;largest=M[u][u];}
 out.head[best]=1;
 for(int i=0;i<12;i++){
  float v[U5]{};
  for(int u=0;u<U5;u++)for(int j=0;j<U5;j++)v[u]+=M[u][j]*out.head[j];
  copy_n(v,U5,out.head);out.norm();
 }
 size_t n=a.blocks.size();vector<float>g(n),h(n),pred(n);
 for(int pass=0;pass<3;pass++){
  Top q[Q]{};
  for(int k=0;k<Q;k++){
   q[k].id=k;
   for(int j=0;j<32;j++){
    double e=0,p=0;
    for(int u=0;u<U5;u++){float v=out.head[u];e+=v*G[k][j][u];p+=v*v*H[k][j][u];}
    q[k].score+=e*e/(p+reg);
   }
  }
  sort(q,q+Q,[](const Top&x,const Top&y){return x.score==y.score?x.id<y.id:x.score>y.score;});
  for(size_t i=0;i<n;i++){
   auto&b=a.blocks[i];double e=0,p=0;
   for(int j=a.nd[i];j<a.nd[i]+b.n;j++){
    auto&t=a.items[j];float v=out.head[t.task];e+=a.resid[j]*v;p+=t.h*v*v;
   }
   g[i]=e;h[i]=p;pred[i]=0;
  }
  for(auto&u:out.bias)fill_n(u,32,0.f);
  for(int run=0;run<2;run++){
   for(int t=0;t<maxFields;t++){
    int k=q[t].id;double R[32]{},D[32]{};auto&w=out.bias[k];
    for(size_t i=0;i<n;i++){int j=a.blocks[i].key[k];R[j]+=g[i]-h[i]*pred[i];D[j]+=h[i];}
    float d[32];for(int b=0;b<32;b++){d[b]=.75f*clamp(float((R[b]-reg*w[b])/(D[b]+reg)),-1.5f,1.5f);w[b]+=d[b];}
    for(size_t i=0;i<n;i++)pred[i]+=d[a.blocks[i].key[k]];
   }
  }
  double r[U5]{},d[U5]{};
  for(size_t i=0;i<n;i++)for(int j=a.nd[i];j<a.nd[i]+a.blocks[i].n;j++){
   auto&t=a.items[j];float v=pred[i];r[t.task]+=a.resid[j]*v;d[t.task]+=v*v*t.h;
  }
  for(int k=0;k<U5;k++)out.head[k]=r[k]/(d[k]+64.);
  out.norm();
 }
 return out;
}
}
