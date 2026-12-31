#include "fused_core.hpp"
#include "view9.hpp"
using namespace future9;
using namespace edge7;
struct Old11{uint16_t row,mid;int8_t a,b,c,d;};
template<bool Tiny,bool Bank,int Mode,int B>
void pass11(const Meta&m,const Input&x,const Extra&side,const vector<Spot>&node,const vector<Old11>&r,ostream&out){
 Forecast11<Tiny,Bank,1,B> p;p.boot(".");
 string name=string(Mode<0?"B":"S")+to_string(!Bank)+"0_"+to_string(abs(Mode));
 p.adapt.load("path11/work/"+name+".dat",0);
 uint64_t hash=0,baseline=0;int change=0;double fee=0,g=0,bits[3]{};
 size_t n=0;int frames=0;
 for(size_t i=0;i<x.n;i++){
  auto e=x[i];auto&s=side[i];int y=e.y;e.y^=1;
  if(s.flag&32){assert(!p.hist.ongoing);p.reset();frames++;}
  if(n<node.size()&&node[n].at==i)p.begin(node[n++]);
  int q=p.query(e,s);
  if constexpr(!Tiny&&Bank)assert(p.record==r[i].row);
  double d=price[r[i].row][y]-price[q][y];fee+=price[q][y];g+=d;change+=q!=r[i].row;
  if(!p.word.pass())bits[p.word.kind]+=d;
  hash=hash*11400714819323198485ULL+q;
  baseline=baseline*11400714819323198485ULL+p.record;
  p.commit(y);
 }
 assert(n==node.size()&&!p.hist.ongoing&&frames==m.frames);
 out<<m.id<<','<<name<<','<<Tiny<<','<<B<<','<<hash<<','<<baseline<<','<<fee<<','<<change<<','<<sizeof(p)<<','<<sizeof(p.adapt)<<','<<sizeof(p.adapt.table);
 for(double t:bits)out<<','<<t*100/m.bits;out<<','<<g*100/m.bits<<'\n';
}
int main(){
 setup();auto list=files("select");vector<string>lines(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<int(list.size());j++){
  auto&m=list[j];Input x(m);Extra s(m);auto node=node5::readnode(node5::nnfile(m.id));
  auto old=get7<Old11>("path11/work/"+to_string(m.id)+".rec",x.n);ostringstream w;w<<setprecision(16);
  #define P11(S,K,N,B) pass11<S,K,N,B>(m,x,s,node,old,w);
  P11(0,1,4,1)P11(0,1,4,3)P11(0,1,8,1)P11(0,1,8,2)P11(0,1,8,3)
  P11(0,0,4,3)P11(0,0,8,3)
  P11(1,0,8,3)P11(1,0,-4,3)P11(1,0,-8,3)P11(1,0,-8,2)P11(1,0,-8,1)
  lines[j]=w.str();cerr<<j<<' '<<omp_get_wtime()<<'\n';
 }
 string a="i,code,tiny,shift,digest,inner,cost,change,object,engine,table,regular,level,ep,total\n";
 for(auto&v:lines)a+=v;p5::save5("path11/tables/quick.csv",a.data(),a.size());
}
