#include "wide.hpp"
struct EventInfo{
 int16_t row,src;U title,y,cfg,id;
 float weight;
};
static_assert(sizeof(EventInfo)==12);
int main(){
 setup();int nf=define();
 ofstream info("tables/dictionary.csv");info<<"feature,label,kind,id\n";for(int j=0;j<nf;j++)info<<j<<','<<field[j].key<<','<<field[j].kind<<','<<field[j].owner<<'\n';
 ofstream cut("tables/selected.csv");cut<<"case,role,events,taken,sample_weight\n";
 vector<ofstream> outs(NT);for(int j=0;j<NT;j++)outs[j].open("work/"+to_string(j)+".wt",ios::binary);
 cerr<<nf<<" features"<<endl;
 unsigned long total=0;
 for(auto &s:segments)if(s.title<4){
  int n[NT]{},taken[NT]{},remaining[NT]{};
  {File f("work/"+s.id+".obs");for(int i=0;i<s.n;i++){auto*p=f.next(sizeof(Record));n[p[7]]++;}}
  int target[NT]{};mt19937 rng(191453+s.i);
  float w[NT]{};
  for(int i=0;i<NT;i++){
   remaining[i]=n[i];
   target[i]=min(n[i],9200);
   w[i]=s.n?std::clamp(double(n[i])/max(1,target[i]),1.,16.)*pow(weight0(s),.56):0;
  }
  stream(s,[&](const Record&e,const Bus&b){
   int t=e.task;bool select=uint64_t(rng())*remaining[t]<(uint64_t(target[t]-taken[t])<<32);--remaining[t];
   if(!select)return;
   U k[NF];assert(build(e,b,k)==nf);++taken[t];
   EventInfo z{int16_t(e.b),int16_t(e.r),U(s.title),U(e.t>>11),U(s.ra),U(s.i),w[t]};
   outs[t].write((char*)&z,sizeof z);outs[t].write((char*)k,nf);
  });
  for(int i=0;i<NT;i++){
   assert(remaining[i]==0&&target[i]==taken[i]);total+=taken[i];
   cut<<s.id<<','<<i<<','<<n[i]<<','<<taken[i]<<','<<w[i]<<'\n';
  }
 }
 for(auto&f:outs)assert(f);
 cerr<<total<<endl;
}
