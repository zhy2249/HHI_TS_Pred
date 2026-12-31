#include "center.hpp"
using namespace d6;
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");setup();
 auto list=files(part);vector<string>out(list.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(size_t k=0;k<list.size();k++){
  auto&m=list[k];auto data=stream(m);ostringstream s;s<<setprecision(14);
  for(auto&c:table6){
   int bank[1425]{},freq[1425]{};
   struct C{double b=0,k=0,base=0;int change=0,n=0,peak=0,clip=0;};
   C hits[38]{};
   for(auto&t:data){
    if(t.flags&32){fill_n(bank,1425,0);fill_n(freq,1425,0);}
    int&cell=bank[t.c];auto&u=hits[t.task];
    int q=centerStep(c,t,cell);
    u.peak=max(u.peak,abs(cell));u.clip+=abs(cell)==(1<<c.clip)-1;
    u.change+=q!=t.q;u.n++;
    double b=price[t.q][t.y],d=b-price[q][t.y];
    u.b+=d;u.base+=b;u.k+=freq[t.c]++<32?d:0;
   }
   for(int j=0;j<38;j++){
    auto&v=hits[j];s<<m.id<<','<<c.key<<','<<j<<','<<v.n<<','<<v.b<<','<<v.k<<','<<v.base<<','<<v.change<<','<<v.peak<<','<<v.clip<<'\n';
   }
  }
  out[k]=s.str();
 }
 report6("center_"+part,"i,variant,task,n,bits,early,cost,changed,peak,clipped",out);
}
