#pragma once
#include "atom.hpp"
#ifndef D6_WIDTH
#define D6_WIDTH 16
#endif
constexpr int H=D6_WIDTH;
struct alignas(32) Vec{
 float z[H]{};
 void add(const Vec&v){for(int i=0;i<H;i++)z[i]+=v.z[i];}
};
inline float retention(int j){return 1.f-exp2f(-.15f-1.25f*(j%5));}
inline float smooth(float x){return x/sqrtf(1.f+x*x);}
struct Cell{
 Vec old,ctx,dir,gate,write;
 Vec derivative;
 float err;
};
struct Model{
 vector<Vec>x;
 Vec st;
 int variant;
 explicit Model(int k):x(D6N),variant(k){}
 void clear(){st={};}
 float query(const Atom&v,Cell&c){
  c.old=st;
  c.dir=x[baseRead+v.id];
  for(int i=1;i<4;i++)c.dir.add(x[baseRead+v.out(i)]);
  c.ctx=x[v.in(0)];
  for(int i=1;i<F;i++)c.ctx.add(x[v.in(i)]);
  float y=0;
  for(int j=0;j<H;j++){
   float a=c.ctx.z[j]+c.old.z[j],b=a,da=1;
   if(variant==1){b=clamp(a,-1.f,1.f);da=float(abs(a)<1.f);}
   if(variant==2){b=smooth(a);da=(1-b*b)*sqrtf(max(0.f,1-b*b));}
   if(variant==3){b=clamp(a,-.5f,.5f);da=float(abs(a)<.5f);}
   if(variant==4){
    float k=(j%2==0?.25f:-.25f);b=a;
    y+=k*(b*b);da=1;
   }
   c.ctx.z[j]=b;c.derivative.z[j]=da;y+=c.dir.z[j]*b;
  }
  return y;
 }
 void commit(const Atom&v,Cell&c){
  
  c.gate=x[baseGate+v.id*2+v.y];c.write=x[baseWrite+v.id*2+v.y];
  for(int j=0;j<H;j++){
   auto&u=c.write.z[j];auto&a=c.gate.z[j];
   a=(.5f+.5f*smooth(a));
   u=smooth(u);
   st.z[j]+= (1-a)*(u-st.z[j]);
  }
 }
 void load(string tag){
  ifstream file("path2/work/"+tag+".bin",ios::binary);file.read((char*)x.data(),sizeof(Vec)*x.size());assert(file&&file.peek()==EOF);
 }
};
struct Learn:Model{
 vector<Vec>grad,vel,root;
 vector<int>touched,stamp,step;
 int it=0;
 explicit Learn(int k):Model(k),grad(D6N),vel(D6N),root(D6N),stamp(D6N,-1),step(D6N){
  mt19937 rng(13321);normal_distribution<float>d(0.f,1.f);
  for(int q=0;q<D6N;q++)for(int j=0;j<H;j++){
   float a=retention(j)*2-1;
   x[q].z[j]=q>=baseGate?clamp(a/sqrtf(1-a*a),-1.6f,2.5f):
     d(rng)*(q>=baseWrite?.08f:q>=baseRead?.004f:.055f);
  }
 }
 void push(int k,const Vec&d){
  if(stamp[k]!=it){stamp[k]=it;touched.push_back(k);}
  grad[k].add(d);
 }
 void back(const Atom&e,const Cell&c,Vec&adj){
  Vec key,dir,gate,val;
  for(int j=0;j<H;j++){
   key.z[j]=c.err*(c.dir.z[j]*c.derivative.z[j]+(variant==4?((j%2==0)?.5f:-.5f)*c.ctx.z[j]:0.f));dir.z[j]=c.err*c.ctx.z[j];
   
   float a=c.gate.z[j],u=c.write.z[j],v=2*a-1,du=1-u*u,dv=1-v*v;
   val.z[j]=(1-a)*adj.z[j]*du*sqrtf(max(0.f,du));
   gate.z[j]=adj.z[j]*(c.old.z[j]-u)*.5f*dv*sqrtf(max(0.f,dv));
   adj.z[j]=key.z[j]+a*adj.z[j];
  }
  for(int i=0;i<F;i++)push(e.in(i),key);
  for(int i=0;i<4;i++)push(baseRead+e.out(i),dir);
  push(baseWrite+e.id*2+e.y,val);
  push(baseGate+e.id*2+e.y,gate);
 }
 void apply(float lr){
  for(int v:touched){
   ++step[v];auto&t=x[v];auto&a=vel[v];auto&b=root[v];
   float r=lr*sqrt(1.-pow(.995,step[v]))/(1.-pow(.91,step[v]));
   if(v>=baseGate)r*=1.8f;
   for(int j=0;j<H;j++){
    float d=clamp(grad[v].z[j],-80.f,80.f);
    a.z[j]=.91f*a.z[j]+.09f*d;b.z[j]=.995f*b.z[j]+.005f*d*d;
    t.z[j]=t.z[j]*(v>=baseGate?.999998f:.99993f)+r*a.z[j]/(.0001f+sqrtf(b.z[j]));
    grad[v].z[j]=0;
   }
  }
  ++it;touched.clear();
 }
 void train(const Atom*obs,int n,int burn){
  assert(n<=128);Cell cells[128];clear();
  for(int i=0;i<n;i++){
   auto&v=obs[i];if(v.pass())continue;
   auto&c=cells[i];float d=query(v,c);
   c.err=i<burn?0:v.y-1.f/(1+expf(-clamp(prior[v.r]+d,-12.f,12.f)));
   commit(v,c);
  }
  Vec adj;
  for(int i=n-1;i>=0;i--)if(!obs[i].pass())back(obs[i],cells[i],adj);
 }
 void store(string tag){
  auto p="path2/work/"+tag+".bin";
  ofstream f(p+".partial",ios::binary);Vec zero;
  for(int i=0;i<D6N;i++){
   if(step[i]||i>=baseGate)f.write((char*)&x[i],sizeof(Vec));else f.write((char*)&zero,sizeof(Vec));
  }
  f.close();assert(f);int fd=open((p+".partial").c_str(),O_RDONLY);
  int rc=fsync(fd);assert(!rc);close(fd);
  rc=rename((p+".partial").c_str(),p.c_str());assert(!rc);
 }
};
