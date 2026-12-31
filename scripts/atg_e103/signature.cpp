#include "trace.h"
#include "E101/Evidence.h"
#include <unordered_map>
using namespace e101;
struct Record{Input x;uint16_t y;};
using Sig=array<uint64_t,3>;
struct Hash{size_t operator()(const Sig&v)const{return (v[0]*65537+v[1])*1315423911u+v[2];}};
static double h1(double x){return x<=0?0:-x*log2(x);}
int main(int argc,char**argv){
   verify(argc==4,"training root model summary");string root=argv[1],base=argv[2];
   ofstream out(argv[3]);out<<setprecision(14)<<"group,count,fields,tests,unique_predicates,constant,patterns,bits,joint_H,sum_H,affine_rank,distinct_scores,observed_cells,total_cells,mass_pairs\n";
   for(int g=0;g<20;g++){
     string id=to_string(g);
     auto a=readall<Record>(root+"/fit/"+id+".u16");
     auto b=readall<array<uint16_t,96>>(root+"/trail/"+id+".u16");
     verify(a.size()==b.size(),"sync samples");
     ifstream f(base+"/"+id+".code");int typ,n,w,k;f>>typ>>n>>w>>k;
     vector<pair<int,int>> axes;set<int>fields;set<pair<int,int>> preds;int data[32][64]{};
     verify(f.good()&&n<=32&&w<=6,"shape");
     for(int j=0;j<n;j++){
        int c,s;f>>c>>s;
        for(int i=0;i<w;i++){int x,t;f>>x>>t;fields.insert(x);axes.emplace_back(x,t);preds.emplace(x,t);verify(x>=0&&x<336,"field");}
        for(int i=0;i<(1<<w);i++)f>>data[j][i];
     }
     unordered_map<Sig,unsigned,Hash> counts;array<unsigned,192>ones{};
     Sig pivots[192]{};Sig start{};unsigned rank=0;uint64_t used[32]{};set<int> scores;set<pair<int,int>> mo;
     for(size_t j=0;j<a.size();j++){
       Sig s{};
       for(size_t v=0;v<axes.size();v++){
           auto [x,t]=axes[v];int bit=(x<240?a[j].x[x]:b[j][x-240])<=t;
           s[v>>6]|=uint64_t(bit)<<(v&63);ones[v]+=bit;
       }
       int mass=a[j].x[143],nonzero=a[j].x[144];
       verify(mass>=nonzero&&nonzero<=5&&mass<=9*nonzero,"mass support");
       mo.emplace(mass,nonzero);int value=0;
       for(int l=0;l<n;l++){
         int start0=w*l,offset=start0&63;
         uint64_t code=s[start0>>6]>>offset;
         if(offset+w>64)code|=s[(start0>>6)+1]<<(64-offset);
         code&=(1u<<w)-1;used[l]|=uint64_t(1)<<code;value+=data[l][code];
       }
       scores.insert(value);
       if(j==0)start=s;
       if(++counts[s]!=1)continue;
       for(int t=0;t<3;t++)s[t]^=start[t];
       while(s[0]||s[1]||s[2]){
          int v=s[0]?0:s[1]?1:2;int bit=__builtin_ctzll(s[v])+64*v;
          auto&u=pivots[bit];if(!u[v]){u=s;rank++;break;}
          for(int t=0;t<3;t++)s[t]^=u[t];
       }
     }
     double h=0,h0=0;int fixed=0,ncell=0;
     for(auto p:counts)h+=h1(double(p.second)/a.size());
     for(size_t v=0;v<axes.size();v++){
        double t=double(ones[v])/a.size();h0+=h1(t)+h1(1-t);fixed+=(t==0||t==1);
     }
     for(auto v:used)ncell+=__builtin_popcountll(v);
     int bits=int(ceil(log2(counts.size())));
     verify(h<=bits+1e-6&&bits<=int(rank)&&rank<=preds.size(),"information order");
     out<<g<<','<<a.size()<<','<<fields.size()<<','<<axes.size()<<','<<preds.size()<<','<<fixed<<','<<counts.size()<<','<<bits<<','<<h<<','<<h0<<','<<rank<<','<<scores.size()<<','<<ncell<<','<<n*(1<<w)<<','<<mo.size()<<'\n';
   }
}
