#include "carry.hpp"
using namespace d6;
struct Pay{double delta=0,early=0,spend=0;int n=0,r=0,hi=0,lag=0;};
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");setup();
 auto a=files(part);vector<string>lines(a.size()),counts(a.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic)
 for(size_t j=0;j<a.size();j++){
  auto&m=a[j];auto seq=stream(m);ostringstream w,ct;w<<setprecision(15);
  for(auto&rule:tests){
   Pay amount[38]{};Memo v[1425]{};int age[1425]{};
   struct Later{int id=-1;Memo next{};}wait[2]{};
   for(size_t i=0;i<seq.size();i++){
    auto&t=seq[i];auto&z=amount[t.task];
    if(t.flags&32){fill_n(v,1425,Memo{});fill_n(age,1425,0);fill_n(wait,2,Later{});}
    int id=t.c;auto&u=v[id];
    int r;
    if(rule.delay){
     Memo p=u;r=scalar(rule,p,t);
     auto&b=wait[i%rule.delay];if(b.id>=0){z.lag+=t.c==b.id;v[b.id]=b.next;}
     b={id,p};
    }else r=scalar(rule,u,t);
    double gain=price[t.q][t.y]-price[r][t.y];z.delta+=gain;
    if(age[id]++<32)z.early+=gain;
    z.n++;z.r+=r!=t.q;z.hi=max(z.hi,abs(u.g));z.spend+=price[t.q][t.y];
   }
   for(int k=0;k<38;k++){
    auto&z=amount[k];w<<m.id<<','<<rule.name<<','<<k<<','<<z.n<<','<<z.delta<<','<<z.early<<','<<z.spend<<','<<z.r<<','<<z.hi<<','<<z.lag<<'\n';
   }
  }
  int prev=-1,age[1424]{},count[1424]{};int64_t n=0,a1=0,a2=0;int last[1424]{};
  for(size_t i=0;i<seq.size();i++){
   auto&t=seq[i];if(t.flags&32){fill_n(last,1424,-10);fill_n(age,1424,0);prev=-1;}
   if(t.task>=37)continue;
   int c=t.c;
   if(c==prev)a1++;
   if(int(i)-last[c]<=2)a2++;last[c]=i;prev=c;n++;age[c]++;count[c]=max(count[c],age[c]);
  }
  for(int k=0;k<1362;k++)if(count[k]>0)ct<<m.id<<','<<k<<','<<count[k]<<','<<n<<','<<a1<<','<<a2<<'\n';
  lines[j]=w.str();counts[j]=ct.str();if(j%10==0)cerr<<part<<" "<<j<<'\n';
 }
 report6("carry_"+part,"i,variant,task,n,bits,early,cost,changed,peak,lost",lines);
 report6("density_"+part,"i,c,peak,n,same_regular,within2",counts);
}
