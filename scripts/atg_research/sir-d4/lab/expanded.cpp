#include "extensions.hpp"
// Sufficiency for regularised linear response. Reference signal remains 567.
constexpr int L=208;
struct Align{
 alignas(64) double gram[L][L]{},first[L]{},energy=0;
 int count=0;
 void add(const float *x,double delta,double v){
  energy+=v;count++;
  for(int j=0;j<dimensions;j++)first[j]+=x[j]*delta;
  // Exact for the selected training population.
  if(count>0){
   for(int j=0;j<dimensions;j++){
    const double a=v*x[j];
    for(int k=0;k<=j;k++)gram[j][k]+=a*x[k];
   }
  }
 }
};
int main(int argc,char**argv){
 setup();bool weighted=argc>2;int lag=stoi(argv[1]);assert(lag>=0&&lag<16);
 string nm=string("plus")+to_string(lag)+(weighted?"b":"");
 ofstream out("meta/"+nm+".binary",ios::binary);
 auto memory=make_unique<System0>();
 vector<Align>A(4*NT);
 for(auto&s:segments)if(s.title<4){
  int last=-1,it=0;
  double w=weighted?weight0(s):pow(weight0(s),.56);
  Record buf[16]{};View0 views[16]{};
  stream(s,[&](const Record&e,const Bus&b){
   if(last!=e.fr){memory->reset();last=e.fr;it=0;}
   if(lag>0&&it>=lag)memory->update(buf[(it-lag)&15],views[(it-lag)&15]);
   View0 v=memory->key(e,b);
   alignas(64) float features[L]{};
   for(int i=0;i<dimensions;i++)features[i]=memory->value(v,i,e)*(1.f/1024);
   double p=(e.b+.5)/512;
   A[s.title*NT+e.task].add(features,w*((e.t>>11)-p),w*p*(1-p));
   if(!lag)memory->update(e,v);
   else{buf[it&15]=e;views[it&15]=v;}
   it++;
  });
  cerr<<s.i<<" "<<clock()/double(CLOCKS_PER_SEC)<<"\n";
 }
 for(auto &a:A){
  for(int i=0;i<dimensions;i++)for(int j=0;j<i;j++)a.gram[j][i]=a.gram[i][j]; out.write((char*)&a.energy,8);out.write((char*)&a.first,dimensions*8);
  for(int j=0;j<dimensions;j++)out.write((char*)&a.gram[j],dimensions*8);
 }
}
