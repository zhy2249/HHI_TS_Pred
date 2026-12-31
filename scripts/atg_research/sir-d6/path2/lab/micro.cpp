#include "contrast.hpp"
uint64_t stamp(){timespec t{};clock_gettime(CLOCK_THREAD_CPUTIME_ID,&t);return 1000000000ULL*t.tv_sec+t.tv_nsec;}
template<bool Small> uint64_t run(const Transfer<Small>&net,const Input&p,const Extra&x){
 State s;uint64_t checksum=0;
 for(unsigned i=0;i<p.n;i++){
  if(!i||p[i].seq!=p[i-1].seq)s.reset();
  Atom c{};c.set(p[i],x[i]);__m256i w=_mm256_setzero_si256();
  int q=net.query(s,c,w);net.commit(s,c,w,p[i].y);
  checksum=checksum*11400714819323198485ULL+uint64_t(q);
 }
 return checksum;
}
int main(int argc,char**argv){
 if(argc!=3)return 1;
 Meta v;ifstream f("work/select.txt");while(v.next(f)&&v.id!=stoi(argv[2])){}
 if(!f)abort();Input p(v);Extra x(v);Transfer<true> lite;Transfer<false> high;
 for(auto&a:readPlan("path2/work/locked.list")){
  if(a.code=="Mix")lite.restore(a);if(a.code=="Flux")high.restore(a);
 }
 bool l=string(argv[1])=="Mix4";auto measure=[&](){return l?run(lite,p,x):run(high,p,x);};
 uint64_t warm=measure(),start=stamp(),value=measure(),end=stamp();
 if(warm!=value)abort();cout<<p.n<<' '<<value<<' '<<end-start<<endl;
}
