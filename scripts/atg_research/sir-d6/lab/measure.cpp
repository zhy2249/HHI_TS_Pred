#include <bits/stdc++.h>
using namespace std;
#ifdef ORIGINAL
#include "../../sir-d5/speed/build/lite.hpp"
#include "../../sir-d5/speed/lab/api.hpp"
#else
#include "simd.hpp"
#endif
static uint64_t t0(){
 timespec v{};clock_gettime(CLOCK_THREAD_CPUTIME_ID,&v);return 1000000000ULL*v.tv_sec+v.tv_nsec;
}
#ifndef ORIGINAL
template <bool B> uint64_t run(Instance<B>&m,const Input&p,const Extra&x){
 State s;uint64_t sum=0;
 for(unsigned i=0;i<p.n;i++){
  if(!i||p[i].seq!=p[i-1].seq)s.reset();
  Atom c{};c.set(p[i],x[i]);int r=m.read(s,c);m.update(s,c,p[i].y);
  sum=sum*11400714819323198485ULL+uint64_t(r);
 }
 return sum;
}
#endif
int main(int argc,char**argv){
 if(argc!=3)abort();
#ifdef ORIGINAL
 Buffer buf(argv[2]);auto net=loadNet(0xD5A4);
 const auto exec=[&](){
  uint64_t sum=0;
  for(auto[x,n]:buf.spans){clearHidden(net);for(int i=x;i<x+n;i++)sum=sum*11400714819323198485ULL+precomputed(net,buf.p+i,buf.addr.start+buf.off[i]);}
  return sum;
 };
 int n=buf.n;
#else
 Meta v;ifstream f("work/select.txt");
 while(v.next(f)&&v.id!=stoi(argv[2])){}
 if(!f)abort();
 Input p(v);Extra x(v);Instance<true>m;Instance<false>u;m.init();u.init();
 bool four=string(argv[1])=="four";auto exec=[&](){return four?run(m,p,x):run(u,p,x);};
 int n=p.n;
#endif
 uint64_t warm=exec(),start=t0(),value=exec(),end=t0();if(warm!=value)abort();
 cout<<n<<' '<<value<<' '<<(end-start)<<'\n';
}
