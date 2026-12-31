#include "contrast.hpp"
template<bool small>void check(const Plan&spec,const vector<Meta>&cases,ostream&out){
 Transfer<small> net;net.restore(spec);
 for(auto&m:cases){
  Input in(m);Extra ex(m);State exact,simd;
  uint64_t checksum=0;int starts=0,ready=0;long long n=0;
  for(unsigned i=0;i<in.n;i++){
   if(!i||in[i].seq!=in[i-1].seq){exact.reset();simd.reset();starts++;}
   auto&e=in[i];Atom f{},g{};f.set(e,ex[i]);
   Event alt=e;alt.y^=1;alt.unused^=511;g.set(alt,ex[i]);
   typename Transfer<small>::Work step{};__m256i carry=_mm256_setzero_si256();
   int q=net.plain(exact,g,step),r=net.query(simd,f,carry);
   assert(r==q);checksum=checksum*11400714819323198485ULL+uint64_t(q);
   net.exact(exact,g,step,e.y);net.commit(simd,f,carry,e.y);assert(!memcmp(&exact,&simd,sizeof(State)));
   n++;ready+=!f.pass();
  }
  assert(starts==m.frames);
  out<<m.id<<','<<spec.code<<','<<(small?4:8)<<','<<n<<','<<starts<<','<<ready<<','<<checksum<<'\n';
  if(m.id%7==0)cerr<<spec.code<<' '<<m.id<<endl;
 }
}
int main(){
 auto plans=readPlan("path2/work/locked.list");map<string,Plan>p;for(auto&v:plans)p[v.code]=v;
 vector<Meta>c;for(string tag:{"check","select"}){ifstream f("work/"+tag+".txt");Meta m;while(m.next(f))c.push_back(m);}
 assert(c.size()==60);
 ofstream out("path2/tables/equivalence.csv");out<<"i,code,prec,n,frames,used,digest\n";
 check<true>(p.at("Mix"),c,out);check<false>(p.at("Flux"),c,out);
}
