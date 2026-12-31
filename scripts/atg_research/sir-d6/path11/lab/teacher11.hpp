#pragma once
#include "atom.hpp"
#include "observation.hpp"
#include "coarse.hpp"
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
constexpr int Start=D6N+96,Link=Start+node5::inputs*node5::nbin,Free=Link+96,Extended=Free+48;
struct NodeEvent:Atom{
 uint32_t where=0;
 uint8_t ref=0;uint16_t raw=512;float residual=0;
 inline void source(const Event&e,const Side&s,const Event*before,const Side*prior,int pos){
  set(e,s);raw=e.role==37?512:e.u;if(pass()||kind!=1)return;
  int k=s.val[12];
  if(!k)return;
  assert(before);
  assert(pos>=k-1&&before[-(k-1)].role==13);
  if(prior[-(k-1)].val[13]){ref=7;return;}
  assert(pos>=k&&before[-k].role==31&&before[-k].y==1&&before[-k].seq==e.seq);
  auto&q=before[-k];ref=q.role==31&&q.seq==e.seq&&q.y?uint8_t(min(6,int(q.r)/72)):7;
 }
 inline bool stop(int variant)const{
  if(kind!=1||variant==0||variant==4)return true;
  if((variant==2||variant==5)&&group==31)return true;
  return !y||(key[11]&7)==7;
 }
 inline int idx(int i,int code)const{
  if(code>=3&&kind==1&&i==11&&(key[11]&7))return in(11)-key[11]+8*ref+(key[11]&7);
  return in(i);
 }
};
inline vector<node5::Hint>observed(1);
struct Switch{float read,store,move;int shrink;};
inline Switch rules(int mode,int kind){
  return kind==0?Switch{1,1,0,0}:Switch{0,0,.125f,0};
}
inline float polarity(int j){return (j&1)?-1.f:1.f;}
struct Cell{
 Vec old,ctx,dir,gate,write,act;
 Vec feed,first,second;float err,coef,out,drive,der;
};
struct Model{
 vector<Vec>x;
 Vec st;
 int variant=3,mode=4,branch;
 Vec shift,residue;
 int site=-1;
 inline void fetch(uint32_t k){
  if(int(k)==site)return;
  site=k;shift={};
  if(k){
   auto&v=observed[k];
   for(int j=0;j<node5::inputs;j++)shift.add(x[Start+v.row(j)]);
  }
 }
 int rule=0;
 explicit Model(int k):x(Extended),branch(6),rule(0){}
 inline bool memory()const{return rule==2||rule==4||rule==6||rule==7;}
 inline float bend(float z,int j,float&der)const{
  if(!rule){der=1.f;return z;}
  if(rule==1||rule==2||rule==5||rule==6||rule==7){
   float lim=rule<=2?1.f:.5f;
   if(rule==7&&(j&1)){der=1.f;return z;}
   der=abs(z)<lim?1.f:0.f;return clamp(z,-lim,lim);
  }
  der=z<0?.25f:1.f;return z*der;
 }
 void clear(){st={};site=-1;shift={};}
 float pre(const NodeEvent&e)const{return clamp(prior[e.r]-prior[e.raw],-2.f,2.f);}
 bool readout()const{return branch==3||branch==4||branch==6||branch==7;}
 float factor()const{return readout()?.25f:1.f;}
 bool contrast()const{return branch==2||branch==4;}
 float query(const NodeEvent&v,Cell&c){
  fetch(v.where);auto p=rules(variant,v.kind);
  c.old=st;
  c.dir=x[baseRead+v.id];
  for(int i=1;i<(branch==7?3:4);i++)c.dir.add(x[baseRead+v.out(i)]);
  c.ctx=x[v.in(0)];
  for(int i=1;i<F;i++)if(!(p.shrink&&v.kind==0&&i>=6&&i<=8))c.ctx.add(x[v.idx(i,variant)]);
  float y=0,step=pre(v)*factor();
  for(int j=0;j<H;j++){
   c.feed.z[j]=c.ctx.z[j]+p.store*shift.z[j];
   c.ctx.z[j]+=p.read*shift.z[j];
   c.dir.z[j]+=polarity(j)*p.move*shift.z[j];
   float z=c.ctx.z[j]+c.old.z[j];
   if(branch){
    float c0=x[Link+2*v.group].z[j],c1=x[Link+2*v.group+1].z[j];
    float a=branch>=5?x[Free+v.group].z[j]:(contrast()?.5f*(c1-c0):-.5f*(c0+c1));
    if(readout())c.dir.z[j]+=step*a;else z+=step*a;
   }
   c.ctx.z[j]=bend(z,j,c.act.z[j]);
   y+=c.dir.z[j]*c.ctx.z[j];
  }
  c.out=y;return y;
 }
 void commit(const NodeEvent&v,Cell&c){
  if(!v.stop(variant))return;
  float d=c.out+prior[v.r]-prior[v.raw];
  c.drive=clamp(d,-2.f,2.f);c.der=abs(d)<2.f;
  c.coef=v.y-(v.r==512?.5f:(v.r+.5f)/512.f);
  c.first=x[D6N+v.group];c.second=x[D6N+48+v.group];
  c.gate=x[baseGate+v.id*2+v.y];c.write=x[baseWrite+v.id*2+v.y];
  for(int j=0;j<H;j++){
   auto&u=c.write.z[j];auto&a=c.gate.z[j];
   a=(.5f+.5f*smooth(a));
   float f=c.first.z[j];
   float g=c.second.z[j]*c.coef;
   float v1=c.feed.z[j];
   u=smooth(u)+(f-1)*c.feed.z[j]+g*v1;
   if(mode)u+=x[Link+2*v.group+v.y].z[j]*c.drive;
   if(memory())st.z[j]=c.ctx.z[j]-c.feed.z[j];
   st.z[j]+= (1-a)*(u-st.z[j]);
  }
 }
 void load(string tag){
  ifstream file("path10/work/"+tag+".bin",ios::binary);file.read((char*)x.data(),sizeof(Vec)*x.size());assert(file&&file.peek()==EOF);
 }
};
struct Learn:Model{
 vector<Vec>grad,vel,root;
 vector<int>touched,stamp,step;
 int it=0;float penalty=1.f;float alpha=0;
 explicit Learn(int k):Model(k),grad(Extended),vel(Extended),root(Extended),stamp(Extended,-1),step(Extended){
  penalty=1.f;alpha=k==1?1.f:k==2?.5f:k==3?-.5f:0;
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
 void receive(const NodeEvent&e,const Cell&c,float delta){
  if(!branch)return;
  Vec v;float d=pre(e)*factor()*delta;
  for(int j=0;j<H;j++)v.z[j]=(readout()?c.ctx.z[j]:c.dir.z[j])*d;
  if(branch>=5)push(Free+e.group,v);
  else{
   for(int j=0;j<H;j++)v.z[j]*=-.5f;
   push(Link+2*e.group,v);
   if(contrast())for(int j=0;j<H;j++)v.z[j]=-v.z[j];
   push(Link+2*e.group+1,v);
  }
 }
 void back(const NodeEvent&e,const Cell&c,Vec&adj){
  Vec key,dir,gate,val,d1,d2;
  if(!e.stop(variant)){
   receive(e,c,c.err);
   for(int j=0;j<H;j++){
    key.z[j]=c.err*c.dir.z[j]*c.act.z[j];dir.z[j]=c.err*c.ctx.z[j];adj.z[j]+=key.z[j];
    residue.z[j]+=.125f*polarity(j)*dir.z[j];
   }
   for(int i=0;i<F;i++)push(e.idx(i,variant),key);
   for(int i=0;i<(branch==7?3:4);i++)push(baseRead+e.out(i),dir);
   return;
  }
  float update=c.err;
  if(mode){
   Vec inc;float q=0;
   for(int j=0;j<H;j++){
    float back=(1-c.gate.z[j])*adj.z[j];
    q+=back*x[Link+2*e.group+e.y].z[j];inc.z[j]=back*c.drive;
   }
   push(Link+2*e.group+e.y,inc);
   update+=q*c.der;
  }
  receive(e,c,update);
  for(int j=0;j<H;j++){
   const bool bias=true;
   const bool read=false;
   float f=(bias?c.first.z[j]:0)-1;
   float g=c.second.z[j]*c.coef;
   float target=read?c.dir.z[j]:c.feed.z[j];
   float a=c.gate.z[j],u=c.write.z[j],v=2*a-1,tau=u-f*c.feed.z[j]-g*target-(mode?x[Link+2*e.group+e.y].z[j]*c.drive:0);
   float du=1-tau*tau,dv=1-v*v,to=(1-a)*adj.z[j];
   val.z[j]=to*du*sqrtf(max(0.f,du));gate.z[j]=adj.z[j]*((memory()?c.ctx.z[j]-c.feed.z[j]:c.old.z[j])-u)*.5f*dv*sqrtf(max(0.f,dv));
   float back=update*c.dir.z[j]*c.act.z[j];
   float recur=a*adj.z[j];
   adj.z[j]=back+(memory()?c.act.z[j]*recur:recur);
   if(memory())back+=recur*(c.act.z[j]-1.f);
   key.z[j]=back+to*(f+(read?0:g));
   dir.z[j]=update*c.ctx.z[j]+(read?to*g:0);
   auto p=rules(variant,e.kind);
   residue.z[j]+=p.read*back+p.store*to*(f+g)+p.move*polarity(j)*dir.z[j];
   d1.z[j]=to*c.feed.z[j];d2.z[j]=to*c.coef*target;
  }
  push(D6N+e.group,d1);
  push(D6N+48+e.group,d2);
  for(int i=0;i<F;i++)if(!(rules(variant,e.kind).shrink&&e.kind==0&&i>=6&&i<=8))push(e.idx(i,variant),key);
  for(int i=0;i<(branch==7?3:4);i++)push(baseRead+e.out(i),dir);
  push(baseWrite+e.id*2+e.y,val);
  push(baseGate+e.id*2+e.y,gate);
 }
 void apply(float lr){
  for(int v:touched){
   ++step[v];auto&t=x[v];auto&a=vel[v];auto&b=root[v];
   float r=lr*sqrt(1.-pow(.995,step[v]))/(1.-pow(.91,step[v]));
   if(v>=baseGate&&v<Start)r*=1.8f;else if(v>=Start)r*=.55f;
   for(int j=0;j<H;j++){
    float d=clamp(grad[v].z[j],-80.f,80.f);
    a.z[j]=.91f*a.z[j]+.09f*d;b.z[j]=.995f*b.z[j]+.005f*d*d;
    t.z[j]=t.z[j]*(1.f-(v>=baseGate?.000002f:.00007f)*penalty*lr/.0028f)+r*a.z[j]/(.0001f+sqrtf(b.z[j]));
    if(v>=D6N&&v<Start)t.z[j]=clamp(t.z[j],-2.f,2.f);
    if(v>=Link)t.z[j]=clamp(t.z[j],-.75f,.75f);
    grad[v].z[j]=0;
   }
  }
  ++it;touched.clear();
 }
 void train(const NodeEvent*obs,int n,int burn){
  assert(n<=128);Cell cells[128];clear();
  for(int i=0;i<n;i++){
   auto&v=obs[i];if(v.pass())continue;
   auto&c=cells[i];float d=query(v,c);
   c.err=i<burn?0:v.y-1.f/(1+expf(-clamp(prior[v.r]+d+alpha*v.residual,-12.f,12.f)));
   commit(v,c);
  }
  Vec adj;
  residue={};
  for(int i=n-1;i>=0;i--){
   if(!obs[i].pass())back(obs[i],cells[i],adj);
   if(!i||obs[i-1].where!=obs[i].where){
    if(obs[i].where){auto &v=observed[obs[i].where];for(int k=0;k<node5::inputs;k++)push(Start+v.row(k),residue);}
    residue={};
   }
  }
 }
 void store(string tag){
  auto p="path11/work/teacher/"+tag+".bin";
  ofstream f(p+".partial",ios::binary);Vec zero;
  for(int i=0;i<Extended;i++){
   if(step[i]||i>=baseGate)f.write((char*)&x[i],sizeof(Vec));else f.write((char*)&zero,sizeof(Vec));
  }
  f.close();assert(f);int fd=open((p+".partial").c_str(),O_RDONLY);
  int rc=fsync(fd);assert(!rc);close(fd);
  rc=rename((p+".partial").c_str(),p.c_str());assert(!rc);
 }
};
