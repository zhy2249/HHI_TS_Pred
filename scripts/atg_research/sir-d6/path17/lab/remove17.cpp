#include "flows17.hpp"
using namespace studio17;
template<int F>void run(const Study&d,ostream&out){
 explore17::Arc<true,F> p;p.prepare(".");
 double bits=0,ep=0,first=0,cost[49]{};
 auto key=d.visit(p,[&](auto&z,const Event&e,const Side&s,int n,int q,int y){
  double v=price[q][y];bits+=v;first+=n==1?v:0;ep+=e.role==37?v:0;cost[z.t]+=v;
 });
 out<<d.m.id<<','<<F<<','<<bits<<','<<first<<','<<ep<<','<<key;
 for(auto v:cost)out<<','<<v;out<<'\n';
}
int main(){
 setup();auto l=files("select");vector<string>v(l.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(l.size());i++){
  Study d(l[i],"select");ostringstream o;o<<setprecision(16);
  #define K(j) run<j>(d,o)
  K(0);K(1);K(2);K(4);K(8);K(16);K(32);K(3);K(17);K(19);K(21);K(23);K(27);K(31);K(63);
  v[i]=o.str();cerr<<i<<endl;
 }
 string t="i,id,cost,first,ep,hash";for(int j=0;j<49;j++)t+=",c"+to_string(j);t+="\n";
 for(auto&s:v)t+=s;save17("ablation",t);
}
