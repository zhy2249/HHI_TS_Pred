// Heterogeneous-length fibre transducer. Included in namespace e3.
// The common-depth capacity is summed BEFORE choosing a realization.
struct Fibre {
  static constexpr int B=24,K=16;
  struct Step {U left; Byte k;};
  struct Leg {
    U vol=1u<<B;
    int h=B;
    int count=0;
    Step steps[17]{};
    void put(U left,U right){
      U v=right-left;
      check(v && right<=vol,"cell width");
      int k=std::max(0,B-ilog(v));
      h+=k;
      vol=v<<k;
      steps[count++]={left,Byte(k)};
    }
    // Offset of the contiguous raw interval, reduced modulo 2^g.
    U residue(U mask)const{
      U r=0;
      for(int i=0;i<count;i++)r=((r-steps[i].left)<<steps[i].k)&mask;
      return r;
    }
  };
  struct Plan {
    Leg route[2];
    int which=0, depth=0;
    U cap[2]{};
    U input=0,output=0;
    int take=0;
    bool merge=false;
    int shift(int h)const{return route[h].h-depth;}
    double price()const{
      return depth-take+std::log2(double(input)/output);
    }
    double exact()const{
      double norm=0;
      for(int h=0;h<2;h++)if(merge || h==which)
        norm+=std::ldexp(double(route[h].vol),-shift(h));
      return depth-std::log2(norm);
    }
  };
  struct Trace {
    W shared=0,discarded=0,second=0,uneven=0,maxgap=0,consumed=0,frontier=0,extra=0;
    double exact=0,price=0,rounding=0,transfer=0;
  } total;
  std::vector<Plan> plan;
  U D=1;
  static U prior_edge(int prior){
    W a=w0(prior),b=w1(prior);
    return U(1+((1u<<B)-2)*a/(a+b));
  }
  static void walk(const State& m,const V& y,int h,Leg& l){
    if(!m.s.same){
      U mid=prior_edge(m.prior);
      l.put(h?mid:0,h?l.vol:mid);
    }
    for(int j=0;j<16;j++){
      auto& t=m.law(j);
      Distribution p{t,h?m.s.shift[j]:0,0,1};
      int k=y[j]&Mask;
      l.put(p.edge(l.vol,k),p.edge(l.vol,k+1));
    }
  }
  static void make(const State& m,Rule r,const Decision& x,int d,U D,Plan& p) {
    p.which=m.s.same?0:x.path;
    p.merge=!m.s.same && !separate(r) && !m.split(r,d,x.y);
    int u=p.which;
    walk(m,x.y,u,p.route[u]);
    p.depth=p.route[u].h;
    if(p.merge){
      walk(m,x.y,1-u,p.route[1-u]);
      p.depth=std::min(p.depth,p.route[1-u].h);
    }
    for(int h=0;h<2;h++)if(p.merge || h==u){
      int g=p.shift(h);
      p.cap[h]=g>B?0:p.route[h].vol>>g;
    }
    p.input=D;
    W mass=W(p.cap[0]+p.cap[1])*D;
    p.take=63-__builtin_clzll(mass)-K;
    p.output=U(mass>>p.take);
    check(p.take>=0 && p.take<=B+2 && p.output>=(1u<<K) && p.output<(2u<<K),"cross-cut capacity");
  }
  static double estimate(const State& m,Rule r,const Decision& x,int d,U D) {
    Plan p;
    make(m,r,x,d,D,p);
    return p.price();
  }
  void begin(size_t n){
    D=1;plan.clear();plan.reserve(n);
  }
  void append(const State& m,Rule r,const Decision& x,int d) {
    Plan& p=plan.emplace_back();
    make(m,r,x,d,D,p);
    D=p.output;
    auto& a=total;
    a.consumed+=W(p.depth-p.take);
    a.exact+=p.exact();a.price+=p.price();
    double projected=p.depth-std::log2(double(p.cap[0]+p.cap[1]));
    a.rounding+=projected-p.exact();
    a.transfer+=p.price()-projected;
    if(p.merge){
      a.shared++;
      a.discarded+=!p.cap[0]||!p.cap[1];
      int g=std::max(p.shift(0),p.shift(1));
      a.uneven+=g>0;
      a.maxgap=std::max(a.maxgap,W(g));
    }
  }
  Data assemble(){
    Data rev;
    auto pull=[&](int n){
      U out=0;
      while(n--){out<<=1;if(!rev.empty()){out|=rev.back();rev.pop_back();}}
      return out;
    };
    auto push=[&](U x,int n){while(n--){rev.push_back(Byte(x&1));x>>=1;}};
    U label=0;
    W cost=0,limit=0;
    for(auto& p:plan){
      cost+=p.depth-p.take;
      limit=std::max(limit,cost+p.take);
    }
    for(auto iter=plan.rbegin();iter!=plan.rend();++iter){
      const auto& p=*iter;
      W n=(W(label)<<p.take)|pull(p.take);
      label=n%p.input;
      U q=U(n/p.input);
      int h=q>=p.cap[0];
      if(h)q-=p.cap[0];
      check(q<p.cap[h],"invalid path");
      int g=p.shift(h);
      total.second+=p.merge && h;
      const Leg& l=p.route[h];
      U tail=pull(g),mask=(1u<<g)-1;
      U z=(q<<g)|((tail+l.residue(mask))&mask);
      check(z<l.vol,"terminal");
      size_t prev=rev.size();
      for(int j=l.count;j-->0;){
        auto st=l.steps[j];
        push(z,st.k);
        z=st.left+(z>>st.k);
      }
      push(z,B);
      for(int j=0;j<g;j++)check(rev[prev+j]==((tail>>j)&1),"wrong passive suffix");
    }
    check(label==0,"entry label");
    size_t trim=0;
    while(trim<rev.size() && rev[trim]==0)trim++;
    size_t written=rev.size()-trim;
    check(written<=limit,"support");
    total.frontier+=cost;
    total.extra+=limit-cost;
    Data data(written/8+1);
    for(size_t i=0;i<written;i++)data[i/8]|=Byte(rev[rev.size()-1-i]<<(7-i%8));
    data[written/8]|=Byte(128>>(written%8));
    return data;
  }
  struct Reader {
    Data src;
    W pos=0,length=0,highest=0;
    W stamp[64]{};
    Byte patch[64]{};
    U D=1,label=0;
    void start(Data payload){
      *this=Reader{};
      src=std::move(payload);
      check(!src.empty()&&src.back(),"missing stop");
      length=8*src.size()-1-__builtin_ctz(unsigned(src.back()));
    }
    U read(int n){
      U v=0;
      while(n--){
        U x=stamp[pos%64]==pos+1 ? patch[pos%64] :
            pos>=length?0:(src[pos/8]>>(7-pos%8))&1;
        v=v*2+x;pos++;
      }
      return v;
    }
    int decode(const State& m,Rule r,Decision& a){
      U z=read(B),v=1u<<B;
      auto commit=[&](U left,U right){
        check(z>=left&&z<right,"input range");
        int k=std::max(0,B-ilog(right-left));
        z=((z-left)<<k)|read(k);v=(right-left)<<k;
      };
      int h=0;
      if(!m.s.same){
        U mid=prior_edge(m.prior);
        h=z>=mid;
        commit(h?mid:0,h?v:mid);
      }
      for(int j=0;j<16;j++){
        Distribution p{m.law(j),h?m.s.shift[j]:0,0,1};
        int k=p.find(v,z);
        commit(p.edge(v,k),p.edge(v,k+1));
        a.y[j]=canonical(k);
      }
      a.path=h;
      int d=m.odds(a.y);
      Plan p;
      make(m,r,a,d,D,p);
      int g=p.shift(h);
      check(g<=B && v==p.route[h].vol && (z>>g)<p.cap[h],"invalid representation");
      W n=W((z>>g)+(h?p.cap[0]:0))*D+label;
      label=U(n>>p.take);
      D=p.output;
      check(label<D,"invalid continuation");
      highest=std::max(highest,pos);
      check(pos>=W(p.take+g),"negative address");
      pos-=p.take+g;
      check(highest-pos<64,"patch overflow");
      for(int i=0;i<p.take;i++){
        W addr=pos+i;
        stamp[addr%64]=addr+1;patch[addr%64]=Byte((n>>(p.take-1-i))&1);
      }
      // The choice of a representative may not leak into the observable state.
      if(p.merge)a.path=(d<0);
      return d;
    }
    void finish(){
      check(!label,"unfinished label");
      W saved=pos;
      while(pos<std::max(highest,length))check(read(1)==0,"extra data");
      pos=saved;
    }
  };
};
