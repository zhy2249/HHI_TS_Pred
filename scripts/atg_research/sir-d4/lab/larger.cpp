#include "extensions.hpp"
struct KMap{
 string name;
 vector<pair<int,int>> k[NT];
 int dot(const int *v,int t){
  int s=0;for(auto&[j,w]:k[t])s+=v[j]*w;return s;
 }
};
using Dict=map<string,KMap>;
array<Dict,10>loadmap(const string&file){
 ifstream f("models/"+file+".kernel");array<Dict,10>d;
 int id,t,n;string tag;
 while(f>>id>>tag>>t>>n){
  auto&z=d[id][tag];z.name=tag;
  for(int j=0;j<n;j++){int k,w;f>>k>>w;assert(f);z.k[t].push_back({k,w});}
 }
 return d;
}
struct Mix{int fixed,adaptive;};
int main(int argc,char**argv){
 setup();define();
 string name=argv[1];auto in=loadmap(argv[2]);
 ofstream f("tables/"+name+".csv");header(f);
 vector<Mix> tests{{0,16},{9,10},{9,14}};
 auto state=make_unique<System0>();
 for(auto&s:segments)if(s.title<4){
  vector<string>tags;
  vector<KMap> M;
  for(auto&[k,m]:in[s.title]){
   for(auto mm:tests)tags.push_back(k+"_"+to_string(mm.fixed)+"_"+to_string(mm.adaptive));
   M.push_back(m);
  }
  tags.push_back("base");
  Table0 acc(tags);File replay("work/"+s.id+".cache");int fr=-1;
  stream(s,[&](const Record&e,const Bus&b){
   if(e.fr!=fr){state->reset();fr=e.fr;}
   View0 vi=state->key(e,b);int v[dimensions];for(int j=0;j<dimensions;j++)v[j]=state->value(vi,j,e);
   auto*sc=(const signed char*)replay.next(16)+8;
   int d=accumulate(sc,sc+8,0),q=e.b,y=e.t>>11,t=e.task;
   auto*row0=acc.ref0(e);
   for(auto&m:M){
    int dot=m.dot(v,t);
    for(auto&w:tests){
     int f=scaled(d,w.fixed),v=sr(dot,14);
     (row0++)->push(y,q,f+sr(v*w.adaptive,8),m.k[t].size());
    }
   }
   row0->push(y,q,scaled(d,9),0);
   state->update(e,vi);
  });assert(replay.end());
  acc.write(f,s.i);
 }
 return 0;
}
