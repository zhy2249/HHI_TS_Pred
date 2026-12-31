#define main unused_dynamic
#include "testdyn.cpp"
#undef main
int main(){
 setup();int nf=define();
 auto coeff=loadmap("tau");auto mem=make_unique<System0>();
 vector<ofstream>out(NT);for(int t=0;t<NT;t++)out[t].open("work/"+to_string(t)+".jointpkt",ios::binary);
 for(auto &s:segments)if(s.title<4){
  int n[NT]{},taken[NT]{},remaining[NT]{};
  {File f("work/"+s.id+".obs");for(int i=0;i<s.n;i++){auto*p=f.next(sizeof(Record));n[p[7]]++;}}
  mt19937 rng(191453+s.i);
  for(int i=0;i<NT;i++)remaining[i]=n[i];int fr=-1;
  stream(s,[&](const Record&e,const Bus&b){
   if(fr!=e.fr)mem->reset(),fr=e.fr;
   int t=e.task;const auto v0=mem->key(e,b);
   bool selected=uint64_t(rng())*remaining[t]<(uint64_t(min(n[t],9200)-taken[t])<<32);--remaining[t];
   if(selected){
    taken[t]++;int v[dimensions];
    for(int i=0;i<dimensions;i++)v[i]=mem->value(v0,i,e);
    signed char z[8]{};
    for(int l=0;l<5;l++){
     const int fold=l==4?9:l;
     int dot=coeff[fold].at("J4").dot(v,t);
     z[l]=clamp(sr(sr(dot,14)*10,8),-48,48);
    }
    z[5]=e.t>>11;z[6]=s.i;
    out[t].write((char*)z,8);
   }
   mem->update(e,v0);
  });
 }
 return 0;
}
