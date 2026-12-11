#pragma once
#include "CommonLib/TsSupportWords.h"
#include <map>
#ifdef TS_R74_BENCH
#include "ts_r74_bench.h"
#endif
namespace TsR74
{
struct Audit
{
  std::vector<uint64_t> current,previous;
  unsigned stride=0;
  int poc=-1;
  std::map<std::array<int,2>,std::array<uint64_t,6>> groups;
  unsigned sampled=0;
#ifdef TS_R74_BENCH
  TsR74Bench::Bench bench;
#endif
#ifdef TS_R74_STATE
  std::map<std::array<int,2>,std::array<uint64_t,3>> transitions;
  void checked(int f,unsigned a,unsigned q)
  {
    auto &v=transitions[{poc,f}];++v[0];v[1]+=(a>>6)!=(q>>6);v[2]+=(a>>14)!=(q>>14);
  }
#endif
  void begin()
  {
    auto &s=TsR61::observed;if(poc==s.poc)return;
#ifdef TS_R74_BENCH
    bench.finish(poc,previous,current);bench.inputs(s);
#endif
    const auto &g=s.grids[0];poc=s.poc;stride=(g.stride+63)/64;
    if(s.same)current.swap(previous);else previous.clear();
    current.assign(stride*TsR61::ceilSite(g.height,g.step),0);
  }
  void save(unsigned x,unsigned y,unsigned X,unsigned Y)
  {
#ifdef TS_R74_BENCH
    bench.writes.push_back({x,y,X,Y,0});
#endif
    TsSupportWords::mark(current,stride,x,y,X,Y);
    auto &v=groups[{poc,2}];++v[0];v[1]+=(X-x)*(Y-y);
    if(x<X)v[2]+=(Y-y)*((X-1)/64-x/64+1);
  }
  void query(int f,unsigned x,unsigned y,unsigned X,unsigned Y,unsigned native)
  {
#ifdef TS_R74_BENCH
    bench.reads.push_back({x,y,X,Y,native});
#endif
    const unsigned n=TsSupportWords::count(previous,stride,x,y,X,Y);
    CHECK(n!=native,"packed reference support differs from the actual native byte grid");
    auto &v=groups[{poc,f}];++v[0];v[1]+=(X-x)*(Y-y);
    if(x<X)v[2]+=(Y-y)*((X-1)/64-x/64+1);
    v[3]+=n;v[4]+=(X-x)<=2;v[5]+=n==0;
    if(sampled++<40)TsSupportWords::visit(stride,x,y,X,Y,[&](unsigned i,uint64_t mask){
      const unsigned first=64*(i%stride),lo=x>first?x-first:0,hi=std::min(64u,X-first);
      std::fprintf(stderr,"R74_V %u %u %llu %llu %u\n",lo,hi,(unsigned long long)previous[i],
                   (unsigned long long)mask,TsSupportWords::population(previous[i]&mask));});
  }
  ~Audit(){
#ifdef TS_R74_BENCH
    bench.finish(poc,previous,current);
#endif
#ifdef TS_R74_STATE
    for(const auto &item:transitions){
      const auto &v=item.second;std::fprintf(stderr,"R74_S %d %d %llu %llu %llu\n",item.first[0],item.first[1],
        (unsigned long long)v[0],(unsigned long long)v[1],(unsigned long long)v[2]);
    }
#endif
    for(const auto &kv:groups){std::fprintf(stderr,"R74_P %d %d",kv.first[0],kv.first[1]);
    for(auto v:kv.second){std::fprintf(stderr," %llu",(unsigned long long)v);}
    std::fputc('\n',stderr);}}
};
inline thread_local Audit audit;
struct Scope
{
  const TransformUnit &tu;CompID c;TsR61::Scope original;
  Scope(const TransformUnit &t,CompID k):tu(t),c(k),original(t,k){}
  ~Scope()
  {
    const auto q=tu.getCoeffs(c);bool nonzero=false;
    for(unsigned y=0;y<q.height && !nonzero;++y)for(unsigned x=0;x<q.width;++x)if(q.at(x,y)){nonzero=true;break;}
    const auto &o=TsR61::observed;if(nonzero)audit.save(o.x0,o.y0,o.x1,o.y1);
  }
};
}
