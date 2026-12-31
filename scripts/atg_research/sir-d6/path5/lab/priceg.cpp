#include "intgate.hpp"
using namespace node5;
using namespace p5;
template<bool light,int k>void cost(const vector<Meta>&v,ostream&out,bool make,int strength){
 if(make){Node<light,k>fresh;fresh.generate();}
 vector<string> rows(v.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic,1)
 for(size_t l=0;l<v.size();l++){
  auto&m=v[l];Input x(m);Extra s(m);auto q=fetch5<uint16_t>(m,"p");
  auto a=readnode(nnfile(m.id));
  Node<light,k> model;model.load("path5/work");double delta[49]{},total[49]{},old[49]{};
  int n[49]{},clipped=0,reach=0;uint64_t digest=0;model.strength=strength;size_t j=0;int active=0;
  for(int i=0;i<int(x.n);i++){
   auto&e=x[i];if(s[i].flag&32)model.reset();
   if(j<a.size()&&a[j].at==unsigned(i))model.begin(a[j++]);
   int r=model.query(e,s[i]);model.commit(e.y);
   int tag=task5(e,s[i]);if(tag<0)tag=48;
   if(tag<48){
    alignas(32) int16_t z[16];_mm256_store_si256((__m256i*)z,model.feed);
    for(int t=0;t<16;t++){clipped+=abs(int(z[t]))>6000;reach=max(reach,abs(int(z[t])));}
    active++;
   }
   digest=digest*11400714819323198485ULL+r;
   n[tag]++;delta[tag]+=price[q[i]][e.y]-price[r][e.y];
   total[tag]+=price[e.role==37?512:e.u][e.y]-price[r][e.y];
   old[tag]+=price[e.role==37?512:e.r][e.y]-price[r][e.y];
  }
  assert(j==a.size());ostringstream w;w<<setprecision(16);
  for(int t=0;t<49;t++)w<<m.id<<','<<k<<'_'<<strength<<','<<(light?4:8)<<','<<t<<','<<n[t]<<','<<delta[t]<<','<<total[t]<<','<<old[t]<<','<<clipped<<','<<reach<<','<<digest<<'\n';
  rows[l]=w.str();
 }
 for(auto&r:rows)out<<r;
 out.flush();cerr<<"V"<<k<<'/'<<(light?4:8)<<' '<<omp_get_wtime()<<endl;
}
int main(int argc,char**argv){
 setup();assert(argc==2);string tag=argv[1];assert(tag=="select");
 auto v=files(tag);ofstream f("path5/tables/hint_"+tag+".csv");f<<"i,mode,width,task,n,increment,total,host,clip,peak,digest\n";
 #define RUN(k) cost<false,k>(v,f,true,4);cost<false,k>(v,f,false,3);cost<true,k>(v,f,true,4)
 RUN(0);RUN(1);RUN(2);RUN(3);RUN(4);RUN(5);
}
