#include "law21.hpp"
#include "driver21.hpp"
using namespace try21;
namespace prior22{
template<int Z>struct Observer:route21::Split{
 const Source&data;size_t n=0;
 Observer(const Source&d):data(d){prepare(".");}
 int query(Event e,const Side&s){
  int a=amount;int b=data.signedSum[n++];
  if constexpr(Z==0){amount=0;secondary=0;}
  if constexpr(Z==1){secondary=0;}
  if constexpr(Z==2){amount=0;secondary=b;}
  if constexpr(Z==3){secondary=b;}
  if(e.role!=37)e.r=prior16::predict(e.u,amount);
  return route21::Split::query(e,s);
 }
};
template<int Z>void one(const Source&d,ostringstream&o,ostringstream&rows){
 Observer<Z> p(d);Measure a;double terms[49]{};int f=0;
 auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int fr,int r,int y){
  if(f!=fr){if(f)a.flush();f=fr;}
  a.post(r,y,fr==1,e.role==37);terms[u.t]+=price[r][y];
 });
 a.flush();assert(h==a.digest&&d.x.n==p.n);
 o<<d.m.id<<','<<Z<<','<<a.cost<<','<<a.first<<','<<a.ep<<','<<a.total<<','<<h<<'\n';
 for(int j=0;j<49;j++)rows<<d.m.id<<','<<Z<<','<<j<<','<<terms[j]<<'\n';
}
void run(string part){
 auto set=files(part);vector<string>doc(set.size()),ts(set.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int k=0;k<int(set.size());k++){
  Source d(set[k],part);ostringstream s,t;s<<setprecision(17);t<<setprecision(17);
  one<0>(d,s,t);one<1>(d,s,t);one<2>(d,s,t);one<3>(d,s,t);
  doc[k]=s.str();ts[k]=t.str();
  #pragma omp critical
  cout<<part<<" "<<k<<" "<<d.m.id<<endl;
 }
 string a="i,use,cost,first,bypass,payload,digest\n",b="i,use,t,cost\n";
 for(auto&v:doc)a+=v;
 for(auto&v:ts)b+=v;
 p5::save5("path22/tables/axes_"+part+".csv",a.data(),a.size());
 p5::save5("path22/tables/axes_roles_"+part+".csv",b.data(),b.size());
}
}
int main(int argc,char**argv){setup();for(int i=1;i<argc;i++)prior22::run(argv[i]);}
