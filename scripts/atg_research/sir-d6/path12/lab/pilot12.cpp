#include "observe12.hpp"
#include "phase12.hpp"
#include "lag12.hpp"
using namespace lagpulse;
template<int D,int B>void test(const Meta&m,const vector<marks::Code>&a,const Prior12&table,int k,ostream&w){
 Model12<D,B>p;int cur=0;double parts[4]{};int charged=0;uint64_t dig=0;
 for(auto&t:a){
  if(cur!=int(t.tu)){p.reset();cur=t.tu;}
  Input12 u{uint8_t(t.x()),uint8_t(t.y()),uint8_t(min(2,t.a())),uint8_t(2*t.inside()+t.inter())};
  int q=p.predict(u,table);p.commit(t.sign());parts[u.slot]+=1-price[q][t.sign()];charged+=q!=512;
  dig=11400714819323198485ULL*dig+q;
 }
 double g=0;w<<m.id<<','<<k<<','<<D<<','<<B<<','<<a.size()<<','<<sizeof(p)<<','<<charged<<','<<dig;
 for(double s:parts){g+=s;w<<','<<100*s/m.bits;}w<<','<<100*g/m.bits<<'\n';
}
int main(){
 setup();auto sets=files("select");auto profiles=path7::get7<Prior12>("path12/work/lag12.dat",6);
 vector<string>rows(sets.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(sets.size());i++){
  auto&m=sets[i];auto a=marks::load(m);ostringstream w;w<<setprecision(14);
  #define P(d,k) test<d,8>(m,a,profiles[k],k,w);test<d,9>(m,a,profiles[k],k,w);test<d,14>(m,a,profiles[k],k,w);
  P(4,0)P(6,1)P(12,2)P(4,3)P(6,4)P(12,5)
  rows[i]=w.str();
 }
 string s="i,k,d,b,n,size,active,digest,a,b0,c,d0,gain\n";for(auto&w:rows)s+=w;p5::save5("path12/tables/lag_score.csv",s.data(),s.size());
}
