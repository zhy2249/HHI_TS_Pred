// Integer, causal projection on selected prefix cells.
#include "paths.hpp"
#include <limits>
#include <map>
#include <iostream>
#include <unordered_map>
#include <iomanip>
using namespace e4;
using namespace std;
struct Cell {
 double g=0,h=0; int a=0,count=0;
};
struct Observation {
 uint16_t c,s,key[12]; uint8_t x;
 int16_t shift;
};
struct Stream {
 string name;int set;
 vector<Observation> events;
 W bits=0;
};
struct Rank { double score; U key; int a; };
using LUT=unordered_map<U,int>;
constexpr int MAX=48;
int rows[512][2*MAX+1];
double price[512][2];
int state(const Observation& v){
 return rows[v.s][MAX+clamp<int>(v.shift,-MAX,MAX)];
}
U key(const Observation& v,int i){
 return (U(v.c)<<16)|v.key[i];
}
int main(int argc,char** argv){
 if(argc!=3 && argc!=4)throw runtime_error("expected runs and output directory [ablation]");
 string nullModel=argc==4?argv[3]:"full";
 if(nullModel!="full"&&nullModel!="static"&&nullModel!="context"&&nullModel!="value")
   throw runtime_error("unknown ablation");
 string root=argv[1],out=argv[2];
 for(int p=0;p<512;p++){
   for(int i=-MAX;i<=MAX;i++)rows[p][MAX+i]=oddsRow(p,i);
   price[p][0]=-log2(1-probability(p));price[p][1]=-log2(probability(p));
 }
 vector<Stream> streams;
 for(auto& seq:catalog(root)){
   if(seq.set==2)continue;
   Stream data{seq.name,seq.set,{},0};
   frames(root,seq,[&](const auto& obs,int,W bits){
     unsigned hist[16]{}; unsigned k=0,u=0,g=0;
     data.bits+=bits;
     for(const auto& e:obs){
       if(e.ctx==EP){++g;continue;}
       if(e.ctx==END)continue;
       if(e.ctx>=C)throw runtime_error("wrong context count");
       auto at=[&](U j)->uint16_t{return hist[(k-j)&15];};
       auto& v=data.events.emplace_back();
       v.c=e.ctx; v.s=e.state>>6;v.x=e.x;v.shift=0;
       for(int j=0;j<8;j++){
         U prev=at(j+1);
         if(nullModel=="static")prev=0;
         if(nullModel=="context")prev>>=1;
         if(nullModel=="value" && prev)prev=2+(prev&1);
         v.key[j]=prev;
       }
       v.key[8]=u&31;
       v.key[9]=at(1)*2+(g!=0);
       v.key[10]=at(1)*16+((u>>1)&15);
       v.key[11]=at(12);
       hist[k++&15]=e.ctx*2+2+e.x; u=u*2+e.x;
       g=0;
     }
   });
   streams.push_back(move(data));
 }
 int round=0;
 // A simplex of score coordinates; choices fixed using syntax order.
 for(int index:{0,1,2,3,5,7,8,9,10,11}){
    if(index>3&&nullModel!="full")break;
    unordered_map<U,Cell> counts;
    for(auto& data:streams) if(data.set==0) for(auto& v:data.events){
      auto& r=counts[key(v,index)];
      double p=probability(state(v));
      r.g+=v.x-p;r.h+=p*(1-p);r.count++;
    }
    vector<Rank> ranked;
    const double ln=log(2.);
    for(auto& [tag,c]:counts){
       // Bounded log-partition majorizer. 12 pseudo-units of information.
       double h=c.h+12., x=abs(c.g)/h;
       int a=clamp(int(lround(copysign(16*log1p(x)/ln,c.g))),-MAX,MAX);
       double w=abs(a)*ln/16;
       double certificate=(w*abs(c.g)-h*(expm1(w)-w))/ln;
       if(certificate>=3.0 && a)ranked.push_back({certificate,tag,a});
    }
    sort(ranked.begin(),ranked.end(),[](auto a,auto b){return a.score==b.score?a.key<b.key:a.score>b.score;});
    if(ranked.size()>2048)ranked.resize(2048);
    LUT table;
    ofstream f(out+"/table"+to_string(round)+".txt");
    for(auto e:ranked){
      table[e.key]=e.a;auto c=counts[e.key];
      f<<index<<" "<<(e.key>>16)<<" "<<(e.key&65535)<<" "<<e.a<<" "<<e.score<<" "<<c.g<<" "<<c.h<<" "<<c.count<<"\n";
    }
    double gain[2]{},bits[2]{},cover[2]{},n[2]{};
    ofstream g(out+"/stage"+to_string(round)+".csv");
    g<<"case,group,events,hits,entropy_bits,saved,share_pct\n";
    for(auto& data:streams){
      double diff=0;
      W hits=0;
      for(auto& v:data.events){
        auto z=table.find(key(v,index));
        if(z!=table.end()){v.shift+=z->second;hits++;}
        diff+=price[v.s][v.x]-price[state(v)][v.x];
      }
      bits[data.set]+=data.bits;
      gain[data.set]+=diff;
      cover[data.set]+=hits;
      n[data.set]+=data.events.size();
      g<<data.name<<","<<data.set<<","<<data.events.size()<<","<<hits<<","<<data.bits<<","<<diff<<","<<diff*100/data.bits<<"\n";
    }
    cout<<round<<" index="<<index<<" rows="<<ranked.size()<<" dev="<<gain[0]*100/bits[0]<<" screen="<<gain[1]*100/bits[1]<<" hit="<<cover[1]*100/n[1]<<"\n"<<flush;
    round++;
 }
}
