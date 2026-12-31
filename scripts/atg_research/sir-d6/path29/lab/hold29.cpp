#include "pace29.hpp"
#include "merge29.hpp"
namespace choose29{
using namespace pace;
template<int L,int S,bool A>struct Sim{
 using Machine=compact29::Forecaster<L,S,A>;
 Machine h;
 typename Machine::Rates rates[37]{};
 string name;
 Measure w;
 int first=0,seen=0;
 long long checked=0;
 Sim(string owner){
  string arm="S"+owner;
  name=owner;
  pace::Plan p[37];ifstream in(dir+arm+".act",ios::binary);in.read((char*)p,sizeof p);assert(in);
  for(int j=0;j<37;j++){
   memcpy(rates[j].k,p[j].sensitivity,L*16);
   if constexpr(A)memcpy(rates[j].a,p[j].memory,L*16);
  }
 }
 void close(){if(seen){w.flush();if(seen==1)first=w.total;}}
 void run(const Event&e,const pace::Point*p,int val,int old,bool reset,bool check){
  if(reset){close();h.reset();seen++;}
  if(!p){w.post(512,e.y,seen==1,true);return;}
  int r=e.role;auto&v=lite.get(e.c);auto&t=rates[r];typename Machine::Temporary temp;
  int q=h.predict(temp,r,t,v,p->raw,p->s,p->c,e.extra.quality,e.lw,e.lh,e.depth);
  auto prior=h.live[r];h.commit(temp,r,v,e.y,p->s);w.post(q,e.y,seen==1,false);
  if(check){
   int16_t x[16];auto obs=p->x<0>();memcpy(x,&obs,16);memcpy(x+8,p->h,16);
   int before=0;
   for(int j=0;j<L;j++){
    int16_t z[8],after[8];memcpy(z,prior.d+j,16);memcpy(after,h.live[r].d+j,16);
    for(int k=0;k<8;k++){
     int delta=(int(z[k])+(128>>S))>>(8-S);before+=delta*x[8*j+k];
     int gain=(x[8*j+k]*t.k[j][k]+1024)>>11;
     int effect=int(z[k]);
     if constexpr(A)effect=(effect*t.a[j][k]+16384)>>15;
     int out=clamp(effect+((gain*(1024*e.y-2*q-1)+512)>>10),-32768,32767);
     assert(after[k]==out);
    }
   }
   if constexpr(S>0)before=(before+(1<<(S-1)))>>S;
   assert(step28::row(e.u,val+before)==q);checked++;
  }
 }
 void show(ostringstream&o,int id){
  close();o<<id<<','<<name<<','<<w.digest<<','<<w.total<<','<<first<<','<<w.cost<<','<<w.first<<','<<checked<<'\n';
 }
};
void evaluate(){
 setup();load();auto ls=files("select");vector<string>out(ls.size());
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];
  Sim<1,6,false> v[]={Sim<1,6,false>("Full"),Sim<1,6,false>("A"),Sim<1,6,false>("B"),Sim<1,6,false>("A2"),Sim<1,6,false>("B2"),Sim<1,6,false>("OnlyLB"),Sim<1,6,false>("OnlyRA")};
  Measure w;int first=0,seen=0,reg=0;
  visit(m,"select",[&](const Event&evt,const pace::Point*p,int score,int old,bool reset){
   if(reset){if(seen){w.flush();if(seen==1)first=w.total;}seen++;}
   w.post(old,evt.y,!evt.seq,!p);if(p)reg++;
   auto act=[&](auto&x){x.run(evt,p,score,old,reset,true);};
   for(auto&arm:v)act(arm);
  });
  w.flush();if(seen==1)first=w.total;assert(reg==m.n);
  ostringstream o;o<<setprecision(15);
  o<<m.id<<",Lite28,"<<w.digest<<','<<w.total<<','<<first<<','<<w.cost<<','<<w.first<<",0\n";
  auto report=[&](auto&x){assert(x.checked==m.n);x.show(o,m.id);};
  for(auto&arm:v)report(arm);out[i]=o.str();
 }
 string report="i,name,digest,payload,first,nominal,cost1,verified\n";for(auto&b:out)report+=b;
 p5::save5("path29/tables/split.csv",report.data(),report.size());
}
}
int main(){choose29::evaluate();}
