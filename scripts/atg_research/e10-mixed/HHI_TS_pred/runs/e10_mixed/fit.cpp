#include "hooks.h"
#include <fstream>
#include <sstream>
#include <iostream>
#include <algorithm>
#include <map>
#include <cstddef>
#include <string>
#include <vector>
#include <cmath>
#include <cassert>
#include <array>
using namespace std;
using mixlab::Trial;
constexpr int NC=24;
struct Entry{
 int limited,step,base;int v[64];int bit=-1,pred=-1;
 int index(int u,unsigned flags)const{return bit<0?u:((u&~(1<<bit))|(((flags>>pred)&1)<<bit));}
};
int mode,masks,id[NC],cut[NC];
vector<Entry> model[20];
double prob[512][1025],tick;
struct Row {
 uint8_t x[30],n;
 uint16_t raw;
 int16_t sum,initial;
 uint32_t flags;
 float target,wt;
 int key;
};
vector<Row> train[20];vector<string> names,role,config;
struct Moment{
 double h=0,g=0,prior=0;
 void add(const Moment& m){h+=m.h;g+=m.g;prior+=m.prior;}
 Moment operator-(const Moment&m)const{return {h-m.h,g-m.g,prior-m.prior};}
};
void init(string prefix){
 ifstream f(prefix+".base");f>>mode>>masks;
 assert((mode==1||mode==3)&&masks<=NC);
 tick=log(2.)/(mode==1?16:64);
 for(int r=0;r<512;r++)for(int s=0;s<=1024;s++)
    prob[r][s]=1./(1.+(1023-2*r)*exp(-tick*(s-512))/(1+2*r));
 for(int i=0;i<masks;i++)f>>id[i]>>cut[i];
 for(int g=0;g<20;g++){
    int n; f>>n;assert(n>=0&&n<=30);model[g].resize(n);
    for(auto &a:model[g]){f>>a.limited>>a.step>>a.base;for(auto &v:a.v)f>>v;}
 }
 assert(f.good());
}
void readset(string prefix){
 ifstream index(prefix+".lst");
 string cfg,sc,name,file;
 long long total=0,nlb=0,nra=0;
 while(index>>cfg>>sc>>name>>file){
    bool lb=cfg=="LB";int j=names.size();
    names.push_back(name);role.push_back(sc);config.push_back(cfg);
    ifstream f(file,ios::binary);assert(f.good());
    Trial t{};int n=0;
    while(f.read((char*)&t,offsetof(Trial,code))){
       assert(t.n>0&&t.n<=30&&t.g<20&&t.raw<512&&t.n<=model[t.g].size());
       assert(f.read((char*)t.code,t.n));
       auto &a=model[t.g];
       int delta=a[t.n-1].base;
       for(int i=0;i<t.n;i++){assert(t.code[i]<64);delta+=a[i].step*a[i].v[t.code[i]];}
       if(delta!=t.delta){cerr<<t.g+0<<" bad delta "<<delta<<" "<<t.delta<<" "<<int(t.n)<<"\n";abort();}
       Row x{};copy(t.code,t.code+t.n,x.x);x.n=t.n;x.raw=t.raw;x.sum=x.initial=t.delta;x.key=j;
       for(int h=0;h<masks;h++)x.flags|=int(t.flag[id[h]]<=cut[h])<<h;
       const bool guard=(lb||t.flag[1]==0);
       const float blend=guard?0.28f:0.93f;
       x.target=sc=="fit"?blend*t.y+(1-blend)*(t.predicted+.5f)/512.f:float(t.y);
       x.wt=0;
       train[t.g].push_back(x);
       n++;
    }
    assert(f.eof()&&n);
    total+=n;if(sc=="fit"){if(lb)nlb+=n;else nra+=n;}
 }
 vector<double> freq(names.size()),wt(names.size());
 for(auto& group:train)for(auto& e:group)freq[e.key]++;
 double c[2]={};
 for(size_t i=0;i<freq.size();i++)if(role[i]=="fit"){
    wt[i]=clamp(sqrt(4.e5/freq[i]),.4,3.0);
    c[config[i]=="RA"]+=freq[i]*wt[i];
 }
 for(auto& group:train)for(auto& e:group)if(role[e.key]=="fit"){
    int r=config[e.key]=="RA";
    e.wt=float(wt[e.key]*(nlb+nra)*(.50/c[r]));
 }
 cerr<<mode<<" rows "<<total<<" LB "<<nlb<<" RA "<<nra<<"\n";
}
double price(Moment& m,double mu,int old,int step,int vmin,int vmax,double reg,int& value){
 if(m.h<1e-6){value=old;return 0;}
 double avg=(m.g+reg*mu)/(m.h+reg);
 int v=clamp(int(round(avg/step)),vmin,vmax);value=v;
 double y=double(v*step);
 return y*(m.g-.5*y*m.h)-.5*reg*(y-mu)*(y-mu);
}
void update(int g,int j,int iter,double reg,double penalty,bool exchange){
 auto &v=train[g];auto &a=model[g][j];
 int step=a.step,lo=a.limited?0:-96,hi=a.limited?15:96;
 Moment cell[64]{},yes[NC][64]{};
 for(auto& e:v){
    if(e.wt==0||e.n<=j)continue;
    unsigned addr=a.index(e.x[j],e.flags);int old=step*a.v[addr];
    double p=prob[e.raw][clamp(e.sum+512,0,1024)];
    double h=e.wt*p*(1-p);
    Moment m{h,(e.target-p)*e.wt/tick+h*old,h*old};
    cell[addr].add(m);
    if(exchange){
        unsigned z=e.flags;
        while(z){int f=__builtin_ctz(z);yes[f][addr].add(m);z&=z-1;}
    }
 }
 Entry best=a;
 double base=0;
 for(int i=0;i<64;i++)base+=price(cell[i],step*a.v[i],a.v[i],step,lo,hi,reg,best.v[i]);
 double top=base+penalty/(tick*tick);
 if(exchange){
    for(int b=0;b<6;b++)for(int f=0;f<masks;f++){
       int bit=1<<b;Entry test=a;double score=0;
       for(int u=0;u<64;u++)if(!(u&bit)){
           int w=u|bit;Moment y=yes[f][u];y.add(yes[f][w]);Moment sum=cell[u];sum.add(cell[w]);auto n=sum-y;
           double prior=sum.h>1e-6?sum.prior/sum.h:step*.5*(a.v[u]+a.v[w]);
           int fallback=clamp(int(round(prior/step)),lo,hi);
           for(int k:{u,w}){
              auto& m=k==u?n:y;
              double mu=m.h>1e-6?m.prior/m.h:prior;
              score+=price(m,mu,fallback,step,lo,hi,reg,test.v[k]);
           }
       }
       if(score>top){top=score;best=test;best.bit=b;best.pred=f;}
    }
 }
 for(auto& e:v)if(e.n>j){
    int old=a.v[a.index(e.x[j],e.flags)];
    int upd=best.v[best.index(e.x[j],e.flags)]-old;
    e.sum+=upd*step;
 }
 a=best;
}
int main(int argc,char**argv){
 string base=argv[1],dest=argv[2];
 double reg=stod(argv[3]),penalty=stod(argv[4]);int iter=stoi(argv[5]);
 init(base);readset(base);
 #pragma omp parallel for schedule(dynamic)
 for(int g=0;g<20;g++){
    int n=model[g].size();
    for(int i=0;i<iter;i++){
       for(int h=0;h<n;h++){
           int j=(i%2==0)?h:n-1-h;
           update(g,j,i,reg,penalty,i==0&&penalty>=0);
       }
    }
 }
 vector<double> diff(names.size()),vs(names.size());
 ofstream f(dest+".fit");int changes=0;
 for(int g=0;g<20;g++){
    for(auto& a:model[g]){
       f<<a.bit<<" "<<a.pred;
       for(auto z:a.v)f<<" "<<z;
       f<<"\n";changes+=a.bit!=-1;
    }
    for(auto& e:train[g])if(role[e.key]=="dev"){
       auto loss=[&](int d){
          d=mode==1?clamp(d,-48,48):(clamp(d+194,0,384)/4-48)*4;
          double p=prob[e.raw][d+512];return -log2(e.target?p:1-p);
       };
       diff[e.key]+=loss(e.sum)-loss(e.initial);
       vs[e.key]+=loss(e.sum)-loss(0);
    }
 }
 cerr<<"substitutions "<<changes<<"\n";
 for(size_t j=0;j<names.size();j++)if(role[j]=="dev")
    cout<<names[j]<<" "<<diff[j]<<" "<<vs[j]<<"\n";
}
