// Store alternative incoming edges only in a live four-state MTS search.
// A stage has up to 4*(even,odd,zero) + 2 starts + 4 group skips.
struct TqEdge {
  int64_t cost;
  TCoeff level;
  int8_t src, dst;
};
struct TqColumn {
  Decision* base;
  int n;
  TqEdge edge[18];
  void add(Decision& dst, int64_t cost, TCoeff level, int from) {
    if (cost>=(int64_t(1)<<50)) return;
    CHECKD(n>=18 || &dst<base || &dst>=base+4,"TQ18: edge capacity");
    edge[n++]={cost,level,int8_t(from),int8_t(&dst-base)};
  }
};
struct TqBank {
  static constexpr int64_t inf=int64_t(1)<<50;
  TqColumn columns[tq18::area];
  tq18::Paths pool;
  struct Choice {
    int end, position, prev;
    TCoeff level;
    int64_t score;
  };
  // A skipped group has placeholder decisions. Follow their real predecessor ids.
  struct Prefix {
    unsigned mass;
    uint16_t count;
    uint8_t h;
    bool valid;
    void append(int j,TCoeff m) {
      mass+=m;
      count+=m!=0;
      if(m&1) h^=uint8_t(1+j%3);
    }
  };
  Prefix high[tq18::area+1][8];
  static bool recover(tq18::Word &out, const Choice &pick, const Decision *trellis,
                      const TCoeff* src, const ScanElement* scan, int n, int first) {
    std::memset(out.q,0,n*sizeof(TCoeff));out.last=-1;out.sum=0;out.score=pick.score;
    int s=pick.end;
    for(int j=0;s>=0 && j<=first;++j) {
      Decision a=trellis[8*j+s];
      if(j==pick.position){a.absLevel=pick.level;a.prevId=pick.prev;}
      if(a.absLevel<0)return false;
      if(a.absLevel) {
        const int i=scan[j].idx;
        out.q[i]=src[i]<0?-a.absLevel:a.absLevel;
        out.sum+=a.absLevel;out.last=j;
      }
      s=a.prevId;
    }
    return s==-1 && out.last>0;
  }

  void finish(const TransformUnit& tu, const Ctx& ctx, const TCoeff* src, const ScanElement *scan,
              const Decision *trellis,int first,int winner,bool extra) {
    const bool intra=CU::isIntra(*tu.cu);
    const int idx=tu.mtsIdx[COMP_Y]-MtsType::MTS_1;
    const int n=int(tu.Y().area());
    const auto& frac=ctx.getFracBitsAcess();
    const int64_t unit=int64_t(1)<<SCALE_BITS;
    const int64_t target=trellis[winner].rdCost;
    Choice pick[2]={{0,-1,0,0,inf},{0,-1,0,0,inf}};
    const auto offer=[&](Prefix r,int s,int at,int prev,TCoeff m,int64_t fee){
      if(!r.valid || !r.count)return;
      const tq18::Summary a{r.count,r.mass,unsigned(s),r.h};
      if(tq18::replacement(a,intra,idx)!=extra)return;
      const auto v=tq18::plan(a,intra,idx);
      if(v.length<0)return;
      int cls=intra ? int(r.mass>6)+int(r.mass>32):0;
      fee+=frac.getFracBitsArray(Ctx::MTSIdx(cls)).intBits[1]+v.length*unit;
      if(fee>=pick[1].score)return;
      if(fee<pick[0].score){pick[1]=pick[0];pick[0]={s,at,prev,m,fee};}
      else pick[1]={s,at,prev,m,fee};
    };

    // Record compact tag and occupancy summaries of each surviving prefix once.
    for(auto& v:high[first+1])v={0,0,0,false};
    for(int j=first;j>=0;--j) {
      for(int s=0;s<8;++s) {
        const auto& w=trellis[j*8+s];
        auto &r=high[j][s];
        if(w.prevId < -1 || w.absLevel<0) {r={0,0,0,false};continue;}
        r=w.prevId==-1 ? Prefix{0,0,0,true} : high[j+1][w.prevId];
        r.append(j,w.absLevel);
      }
    }
    for(int e=0;e<4;++e){
      const auto terminal=trellis[e].rdCost;
      if(terminal>=inf || terminal-target>12*unit)continue;
      const auto& word=high[0][e];
      if(word.mass>unsigned(trellis[e].absLevel))
        offer(word,e,-1,0,0,terminal);
    }
    for(int e=0;e<4;++e){
      const auto terminal=trellis[e].rdCost;
      if(terminal>=inf || terminal-target>12*unit)continue;
      Prefix low={0,0,0,true};
      for(int j=0,s=e;s>=0 && j<=first;++j){
        const auto& w=trellis[j*8+s];
        if(w.prevId<-1 || w.absLevel<0)break;
        if(w.rdCost<inf) {
          const auto& col=columns[j];
          for(int r=0;r<col.n;++r) {
            const auto& edge=col.edge[r];
            if(edge.dst!=(s&3) || (edge.src==w.prevId && edge.level==w.absLevel))continue;
            const auto fee=terminal+(edge.cost-w.rdCost);
            if(fee>target+12*unit || fee>=pick[1].score)continue;
            Prefix z=edge.src<0?Prefix{0,0,0,true}:high[j+1][edge.src];
            z.append(j,edge.level);
            z.mass+=low.mass; z.count+=low.count;z.h^=low.h;
            if(z.mass <= unsigned(j ? trellis[e].absLevel : edge.level))continue;
            offer(z,e,j,edge.src,edge.level,fee);
          }
        }
        low.append(j,w.absLevel);s=w.prevId;
      }
    }
    for(int j=0;j<2;++j) {
      if(pick[j].score>=inf || (j && pick[j].score-pick[0].score>unit))break;
      tq18::Word w;
      if(recover(w,pick[j],trellis,src,scan,n,first))pool.add(w,n);
    }
  }
};
