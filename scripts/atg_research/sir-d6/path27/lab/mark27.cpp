#include "ref27.hpp"
namespace dwell27 {
struct Mark{
 uint64_t n=0,terminal=0,zero=0,one=0,pair=0;
 double price0=0,price1=0;
 void add(const Reference&u,int y,int q){
  n++;if(!u.permitted(y))return;
  terminal++;pair+=u.permitted(1);
  if(y)one++;else zero++;
  price0+=price[q][y];
  price1+=price[u.role==37?512:u.raw][y];
 }
};
struct Flow{
 string detail,clip;
};
void run(string part){
 auto ls=files(part);vector<Flow>out(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,part);Probe r;r.init(d);
  Mark branch[384],task[49];long long live=0,term=0,singles=0;
  auto hash=d.visit(r,[&](Probe&u,const Event&e,const Side&s,int f,int q,int y){
   if(u.writing)return;
   assert(u.t>=0&&u.t<49&&u.role==e.role);
   live++;term+=u.permitted(y);singles+=u.permitted(y)&&!u.permitted(1);
   task[u.t].add(u,y,q);branch[u.token&511].add(u,y,q);
  });assert(r.j==d.x.n);
  ostringstream a,b;a<<setprecision(15);
  auto emit=[&](int t,int j,const Mark&v){
   a<<m.id<<','<<t<<','<<j<<','<<v.n<<','<<v.terminal<<','<<v.pair<<','<<v.zero<<','<<v.one<<','<<v.price0<<','<<v.price1<<'\n';
  };
  for(int j=0;j<384;j++)if(branch[j].n)emit(0,j,branch[j]);
  for(int j=0;j<49;j++)if(task[j].n)emit(1,j,task[j]);
  b<<m.id<<','<<hash<<','<<d.x.n<<','<<live<<','<<term<<','<<singles<<'\n';
  out[i]={a.str(),b.str()};if(i%8==0)cerr<<part<<" "<<m.id<<" "<<omp_get_wtime()-start<<endl;
 }
 string a="i,method,id,n,end,pair,zero,one,cost,base\n",b="i,digest,n,active,writes,single\n";
 for(auto&k:out){a+=k.detail;b+=k.clip;}
 save27(part+"_use",a);save27(part+"_mark",b);
}
}
int main(){setup();for(string p:{"select","train"})dwell27::run(p);}
