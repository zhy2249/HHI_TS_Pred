// Exhaust the small active dimensions independently of the support search.
#include "decision.hpp"
#include <iostream>
#include <random>
#include <set>
using namespace e3;

struct Tester {
  unsigned cases=0,strict=0,sawGap=0,exactRisk=0;
  double maxGap=0;
  void run(int id){
    const int s=steps[id%4];
    Context ctx;
    ctx.mode=(id%7+1)*8192;
    Side side{};
    side.step=s;
    side.p0.fill(128);
    side.shift[0]=id%5-2;
    side.shift[1]=(id/5)%5-2;
    side.shift[2]=(id/25)%5-2;
    side.duplicate=(side.shift==V{});
    if(side.duplicate)return;
    V z=ht(side.shift), target;
    for(int j=0;j<16;j++){
      side.p1[j]=128+z[j]*(s/4);
      target[j]=128+(id*17+11*j+5*id*j)%63-31;
    }
    side.same=false;
    State m(side,ctx);CountStats count;
    Solver search(m,target,Range{},Rule::quotient,count);
    search.table(0);
    auto lo=search.support(1,0),hi=search.support(0,1);
    auto full=[&](const V& y){
      V t;for(int j=0;j<16;j++)t[j]=target[j]-128;
      auto f=ht(t); double d=0;
      for(int i=0;i<16;i++){
        int e=f[i]-4*s*y[i];d+=e*e/16.0;
      }
      int pen=0;
      for(int j=0;j<16;j++)pen+=m.law(j).cost(y[j]);
      int delta=m.odds(y);
      return d+m.lambda*(pen+std::min(0,delta)-std::log2(1+std::exp2(-std::abs(delta))));
    };
    auto real=[&](const V& y){
      Range trial;Decision a{y,0};
      int delta=m.transact<Op::Trial>(Rule::quotient,trial,nullptr,a);
      return sse(target,m.render(Rule::quotient,a,delta))+m.lambda*trial.bits();
    };
    double exact=1e100,physical=1e100;
    V y=lo.y;
    V centered;for(int j=0;j<16;j++)centered[j]=target[j]-128;
    auto f=ht(centered);
    for(int i=0;i<343;i++){
      int v=i;
      for(int j=0;j<3;j++){
        y[j]=divround(f[j],4*s)+v%7-3;v/=7;
      }
      exact=std::min(exact,full(y));
      physical=std::min(physical,real(y));
    }
    double endpoints=std::min(full(lo.y),full(hi.y));
    strict+=endpoints>exact+1e-8;
    // Exact value on the lower envelope from the actual support() oracle.
    auto recurse=[&](const auto& self,const Vertex& l,const Vertex& r)->double {
      int64_t a=l.c[1]-r.c[1],b=r.c[0]-l.c[0];
      double val=std::min(full(l.y),full(r.y));
      if(a<=0||b<=0)return val;
      auto q=search.support(a,b);
      if(a*(q.c[0]-l.c[0])+b*(q.c[1]-l.c[1])>=0)return val;
      return std::min(self(self,l,q),self(self,q,r));
    };
    check(std::abs(exact-recurse(recurse,lo,hi))<1e-7,"support loss");
    auto result=search.solve();
    double diff=real(result.y)-physical;
    check(diff>-1e-7,"better than enumeration");
    maxGap=std::max(maxGap,diff);
    sawGap+=diff>1e-8;
    exactRisk+=diff<1e-8;
    cases++;
  }
};

int main(){
  init();
  // A realizable interior optimum: two WHT coordinates, normalized
  // targets 4/9 and 5/9, centre shifts (1,1), equal mode priors.
  {
    Side s{}; s.p0.fill(128);s.step=36;s.shift[0]=s.shift[1]=1;
    s.p1=pixels(s.p0,s.shift,s.step);
    V f{};f[0]=64;f[1]=80;
    V orig=ht(f);for(auto& a:orig)a=128+a/16;
    Context ctx;ctx.mode=32768;ctx.zero[0]=ctx.zero[1]=24576;
    State m(s,ctx);CountStats cnt;
    Solver joint(m,orig,Range{},Rule::quotient,cnt);
    auto out=joint.solve();
    V expected{};expected[1]=1;
    check(out.y==expected && joint.novel,"interior optimum");
    std::cout<<"constructive case "<<cnt.vertices<<" candidates, interior accepted\n";
  }
  Tester test;
  for(int id=0;id<1000;id++)test.run(id);
  std::cout<<"three-coordinate cases "<<test.cases<<" strict interior "<<test.strict
           <<" restricted physical gaps "<<test.sawGap<<" max J gap "<<test.maxGap<<"\n";
  for(int b=0;b<13;b++)for(int d:{-24,-3,0,3,24})
  for(int k:{-255,-17,0,4,191,255}){
    Distribution law{model[b],k,w0(d),w1(d)};
    for(W v:{1ull<<24,1ull<<30,4294967296ull}){
      for(int i=0;i<512;i++){
        U a=law.edge(v,i),z=law.edge(v,i+1)-1;
        check(a<=z && int(law.find(v,a))==i && int(law.find(v,z))==i,"cdf endpoints");
      }
    }
  }
  std::cout<<"CDF boundary tests "<<13*5*6*3*512*2<<"\n";
  std::mt19937 rng(12537);
  W n=0,merged=0;
  for(int i=0;i<32;i++){
    Context ctx;
    Side s{};s.step=steps[i%4];s.p0.fill(125);
    s.shift[0]=1+(i%4);
    V r=ht(s.shift);
    for(int j=0;j<16;j++)s.p1[j]=125+s.step*r[j]/4+int(rng()%3)-1;
    State m(s,ctx);
    Fibre f; f.begin(257);
    std::vector<Decision> data;
    for(int j=0;j<257;j++){
      Decision a;
      a.path=rng()%2;
      for(int k=0;k<16;k++)a.y[k]=canonical(rng()%512);
      int d=m.odds(a.y);
      f.append(m,Rule::meet,a,d);
      if(!m.split(Rule::meet,d,a.y)){a.path=d<0;merged++;}
      data.push_back(a);
    }
    auto bits=f.assemble();
    Fibre::Reader dec;dec.start(bits);
    for(auto& a:data){
      Decision b;
      int d=dec.decode(m,Rule::meet,b);
      check(b.y==a.y && b.path==a.path && d==m.odds(a.y),"different observable");n++;
    }
    dec.finish();
    check(dec.pos==f.total.frontier,"rate");
  }
  std::cout<<"fibre inverses "<<n<<" merged "<<merged<<"\n";
}
