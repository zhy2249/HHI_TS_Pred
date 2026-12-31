#pragma once
#include "image.hpp"
#include <limits>
namespace e3 {
enum class Rule : U {
  single, explicitMode, aligned, replay, quotient, phase, privateMode, soft, projected
};
inline const char* names[]={"single","explicit","aligned","replay","quotient","phase","private","soft","projected"};
inline bool grid(Rule r){return r==Rule::aligned || r==Rule::replay || r==Rule::quotient;}
inline bool separate(Rule r){return r==Rule::explicitMode || r==Rule::aligned || r==Rule::privateMode;}
struct Decision {V y{}; int path=0;};
struct CountStats {
  W blocks=0,active=0,identity=0,splits=0,alt=0,vertices=0,novel=0;
  double recover=0,ideal=0,actual=0;
};
struct State {
  const Side& s;
  Context& ctx;
  const Table* bank[6];
  int prior;
  int lambda;
  State(const Side& a,Context& c):s(a),ctx(c),prior(c.prior()),lambda(s.step*s.step/8){
    for(int i=0;i<6;i++)bank[i]=&model[c.spike(i)];
  }
  const Table& law(int j)const{return *bank[bandOf[j]];}
  int odds(const V& y)const{
    int d=prior;
    for(int j=0;j<16;j++)d+=law(j).cost(y[j]-s.shift[j])-law(j).cost(y[j]);
    return d;
  }
  bool single(Rule r)const{return r==Rule::single || s.same || (grid(r)&&s.duplicate);}
  bool split(Rule r,int d)const {
    if(r==Rule::phase)return s.energy>lambda*(1+std::abs(d));
    if(r==Rule::soft)return s.energy>lambda*(3+std::abs(d));
    return false;
  }
  V render(Rule r,const Decision& a,int d)const{
    if(grid(r)||r==Rule::single||s.same)return pixels(s.p0,a.y,s.step);
    V res;
    for(int j=0;j<16;j++)res[j]=canonical(a.y[j]-s.shift[j]);
    if((r==Rule::soft&&!split(r,d))||r==Rule::projected){
      V v0=pixels(s.p0,a.y,s.step),v1=pixels(s.p1,res,s.step);
      W w=w0(d),z=w1(d);
      for(int i=0;i<16;i++)v0[i]=int((w*v0[i]+z*v1[i]+(w+z)/2)/(w+z));
      return v0;
    }
    return a.path?pixels(s.p1,res,s.step):pixels(s.p0,a.y,s.step);
  }
  template<Op mode>
  int transact(Rule r,Range& coder,IO* io,Decision& a) const{
    bool one=single(r),sep=separate(r);
    if(one)a.path=0;
    else if(sep)a.path=coder.flag<mode>(io,prior,a.path);
    int d=prior;
    for(int j=0;j<16;j++){
      auto& t=law(j);
      int shift=s.shift[j];
      W a0=1,a1=0;
      if(!one){
        if(sep){a0=1-a.path;a1=a.path;}
        else if(shift){a0=w0(d);a1=w1(d);}
      }
      int y=coder.symbol<mode>(io,Distribution{t,shift,a0,a1},a.y[j]&Mask);
      if constexpr(mode==Op::Read)a.y[j]=canonical(y);
      d+=t.cost(y-shift)-t.cost(y);
    }
    if(!one && !sep){
      if(split(r,d))a.path=coder.flag<mode>(io,d,a.path);
      else a.path=(!grid(r)&&d<0);
    }
    return d;
  }
  void update(Rule r,const Decision& a,int d)const{
    // The hidden route must never enter an observation-only state.
    int h=(r==Rule::privateMode)?a.path:int(d<prior);
    if(single(r))h=0;
    else if(r==Rule::privateMode || d!=prior)ctx.route(h);
    for(int j=0;j<16;j++)ctx.learn(bandOf[j],canonical(a.y[j]-h*s.shift[j])==0);
  }
  void observe(Rule r,const Decision& a,int d,CountStats& stats)const {
    bool one=single(r);
    stats.blocks++;
    stats.active+=!one;
    stats.identity+=!s.same && s.energy==0;
    stats.splits+=!one && (separate(r)||split(r,d));
    stats.alt+=a.path;
    auto softplus=[](int t){return std::log2(1+std::exp2(-std::abs(t)));};
    double base=0;
    for(int j=0;j<16;j++)base+=law(j).normal+law(j).cost(a.y[j]);
    if(!one){
      base+=std::max(0,-prior)+softplus(prior);
      if(separate(r)||split(r,d))base+=d*a.path;
      else{base+=std::min(0,d)-softplus(d);stats.recover+=softplus(d);}
    }
    stats.ideal+=base;
  }
};

// A vertex stores the two supporting costs (common scale 16).
struct Vertex {
  V y;
  int64_t c[2]{};
};
struct Choice {int y;int c0,c1;};
struct Row {
  Choice list[8];
  int n=0;
};
struct Solver {
  const State& m;
  const V& orig;
  Range entrance;
  Rule rule;
  CountStats& stats;
  Decision result{};
  double best=std::numeric_limits<double>::infinity();
  bool novel=false;
  Row rows[16];
  int generated=0;

  Solver(const State& state,const V& x,Range start,Rule r,CountStats& st):
    m(state),orig(x),entrance(start),rule(r),stats(st){}
  void consider(V y,int path,bool inner=false){
    Range trial=entrance;
    Decision a{y,path};
    int d=m.transact<Op::Trial>(rule,trial,nullptr,a);
    V out=m.render(rule,a,d);
    double value=sse(orig,out)+m.lambda*trial.bits();
    if(value<best){best=value;result=a;novel=inner;}
  }
  // At each coordinate, only levels within 3 of the nearest integer
  // can minimize the weighted quadratic + bounded rate penalty.
  void table(int chart) {
    const Side& s=m.s;
    V delta;
    for(int j=0;j<16;j++)delta[j]=orig[j]-(chart?s.p1[j]:s.p0[j]);
    auto f=ht(delta);
    int scale=4*s.step;
    for(int j=0;j<16;j++) {
      int center=divround(f[j],scale);
      auto& row=rows[j];row.n=0;
      const Table& t=m.law(j);
      int off=s.shift[j];
      for(int k=center-3;k<=center+3;k++){
        int y=canonical(k+(chart?off:0));
        int dist=f[j]-scale*k;
        int dr=dist*dist;
        Choice a{y,dr+16*m.lambda*t.cost(y),dr+16*m.lambda*t.cost(y-off)};
        // Remove any strictly dominated choices.
        bool dominated=false;
        for(int n=0;n<row.n;){
          Choice& b=row.list[n];
          if(b.c0<=a.c0&&b.c1<=a.c1){dominated=true;break;}
          if(a.c0<=b.c0&&a.c1<=b.c1)b=row.list[--row.n];
          else n++;
        }
        if(!dominated)row.list[row.n++]=a;
      }
    }
  }
  Vertex support(int64_t a,int64_t b)const {
    Vertex v{};
    for(int j=0;j<16;j++){
      const auto& row=rows[j];
      int z=0;
      for(int k=1;k<row.n;k++){
        auto x=row.list[k],y=row.list[z];
        if(a*(x.c0-y.c0)+b*(x.c1-y.c1)<0)z=k;
      }
      auto u=row.list[z];v.y[j]=u.y;v.c[0]+=u.c0;v.c[1]+=u.c1;
    }
    return v;
  }
  void interior(const Vertex& left,const Vertex& right) {
    int64_t a=left.c[1]-right.c[1], b=right.c[0]-left.c[0];
    if(a<=0||b<=0)return;
    Vertex z=support(a,b);
    if(a*(z.c[0]-left.c[0])+b*(z.c[1]-left.c[1])>=0)return;
    probe(z,true);
    interior(left,z);
    interior(z,right);
  }
  void probe(const Vertex& z,bool inner){
    generated++;
    int d=m.prior+int((z.c[1]-z.c[0])/(16*m.lambda));
    consider(z.y,0,inner);
    if(m.split(rule,d))consider(z.y,1,inner);
  }
  Decision solve(){
    bool one=m.single(rule);
    table(0);
    Vertex v=support(1,0);
    if(one){consider(v.y,0);generated++;}
    else if(separate(rule)){
      consider(v.y,0);
      if(!grid(rule))table(1);
      consider(support(0,1).y,1);
      generated+=2;
    }else{
      for(int h=0;h<(grid(rule)?1:2);h++){
        if(h){table(1);v=support(1,0);}
        Vertex u=support(0,1);
        probe(v,false);
        if(u.y!=v.y){probe(u,false);interior(v,u);}
      }
    }
    stats.vertices+=generated;
    stats.novel+=novel;
    return result;
  }
};
}
