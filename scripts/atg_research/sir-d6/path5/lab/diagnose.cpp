#include "shadow.hpp"
using namespace node5;using namespace p5;
template<bool small>struct Branch:Node<small,2>{
 int role0=0;
 void mask(int code){
  if(code==1||code==3)this->z=_mm256_setzero_si256();
  if(code==2||code==3)this->projected=_mm256_setzero_si256();
 }
};
template<bool small>void study(string part,int amp,int drop,ostream&w){
 auto records=files(part);vector<string>lines(records.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(size_t k=0;k<records.size();k++){
  auto&m=records[k];auto a=readnode(nnfile(m.id));Input x(m);Extra s(m);
  auto ref=fetch5<uint16_t>(m,"p");
  double gain[49]{},total[49]{},from[49]{};int n[49]{},j=0,hits=0;
  Branch<small> net;net.strength=amp;net.load("path5/work");
  uint64_t digest=0;
  for(size_t i=0;i<x.n;i++){
   auto&e=x[i];if(s[i].flag&32)net.reset();
   if(j<int(a.size())&&a[j].at==i){
    Position p=a[j++];if(drop==4)fill_n(p.t,144,uint16_t(0));
    if(drop==5)fill_n(p.adj,32,uint16_t(0));
    net.begin(p);net.mask(drop);
   }
   int r=net.query(e,s[i]);net.commit(e.y);int t=task5(e,s[i]);if(t<0)t=48;
   hits+=r!=ref[i];n[t]++;
   gain[t]+=price[ref[i]][e.y]-price[r][e.y];
   total[t]+=price[e.role==37?512:e.u][e.y]-price[r][e.y];
   from[t]+=price[e.role==37?512:e.r][e.y]-price[r][e.y];
   digest=digest*11400714819323198485ULL+r;
  }
  assert(j==int(a.size()));ostringstream y;y<<setprecision(15);
  for(int t=0;t<49;t++)y<<m.id<<','<<amp<<'_'<<drop<<','<<(small?4:8)<<','<<t<<','<<n[t]<<','<<gain[t]<<','<<total[t]<<','<<from[t]<<','<<0<<','<<0<<','<<digest<<'\n';
  lines[k]=y.str();
 }
 for(auto&s:lines)w<<s;
 w.flush();cerr<<part<<" "<<small<<" "<<amp<<" "<<drop<<endl;
}
int main(int argc,char**argv){
 assert(argc==2);string tag=argv[1];assert(tag=="select"||tag=="train"||tag=="check");setup();
 ofstream w("path5/tables/branch_"+tag+".csv");w<<"i,mode,width,task,n,increment,total,host,clip,peak,digest\n";
 for(int q=0;q<=5;q++){
  if(tag=="train"&&q!=0)continue;
  study<false>(tag,3,q,w);
  if(!q)study<true>(tag,3,q,w);
 }
 if(tag=="select"){study<true>(tag,2,0,w);study<false>(tag,2,0,w);}
}
