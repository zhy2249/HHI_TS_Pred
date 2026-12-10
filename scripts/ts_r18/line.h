// Included inside TsR18 by the private line-search build, after Grid.
// All costs below are frozen integer energies. The owner recomputes real J.
using Planes = std::array<std::vector<TCoeff>,3>;

struct LineStats
{
  uint64_t blocks=0, repeated=0, improved=0, edits=0, maxPasses=0;
  long double repeatSaving=0, lineSaving=0;
  ~LineStats()
  {
    std::printf("@R18C %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %" PRIu64 " %.20Lg %.20Lg\n",
                blocks,repeated,improved,edits,maxPasses,repeatSaving,lineSaving);
  }
};

struct Search
{
  Grid &g;
  const std::vector<TCoeff> &entry;
  const Planes &inverse;
  std::vector<uint8_t> &selected;
  int passes=0, bestLine=-1;
  int64_t saving=0;
  std::vector<TCoeff> initial, stable;
  std::array<uint8_t,32> choice{};
  using State = std::array<int64_t,3>;

  int magnitude(int p,int k) const { return std::abs(candidate(entry[p],k)); }

  int64_t energy() const
  {
    int64_t cost=0;
    for (int p=0; p<g.width*g.height; ++p)
      if (entry[p])
      {
        CHECK(g.q[p]!=candidate(entry[p],selected[p]),"Stale line state");
        cost+=g.own(p,std::abs(g.q[p]),inverse[selected[p]][p],false);
      }
    return cost;
  }

  // Keep the original candidate set across sweeps. The two differences
  // relative to its center hold even if the current choice is no longer 0.
  int64_t relax()
  {
    int64_t saved=0;
    for (passes=0; passes<64; ++passes)
    {
      int64_t gain=0;
      for (int color=0; color<3; ++color)
        for (int y=0; y<g.height; ++y)
          for (int x=(color+y)%3; x<g.width; x+=3)
          {
            const int p=x+y*g.width;
            const int a=std::abs(entry[p]);
            if (!a) { continue; }
            State scores{};
            for (int k=0; k<3; ++k)
              scores[k]=g.own(p,magnitude(p,k),inverse[k][p],false);
            if (a>1) { scores[1]-=g.children(p,a-1); }
            if (a<32767) { scores[2]+=g.children(p,a); }
            const int best=firstMinimum(scores);
            if (scores[best]<scores[selected[p]])
            {
              gain+=scores[selected[p]]-scores[best];
              selected[p]=uint8_t(best);
              g.q[p]=candidate(entry[p],best);
            }
          }
      if (!gain) { return saved; }
      saved+=gain;
    }
    THROW("Coordinate phase limit exceeded");
  }

  // Read support and local price indices from the fixed grid. The only
  // variable parent is the preceding site in this line.
  int64_t fee(int p,int a,int previous,int orthogonal) const
  {
    const int b=magnitude(p,a);
    if (!b) { return 0; }
    const int64_t delta=int64_t(g.src[p])-inverse[a][p];
    return g.weight*delta*delta+mapped(p,b,std::max(previous,orthogonal));
  }

  int64_t mapped(int p,int a,int h) const
  {
    if (!a) { return 0; }
    const int cut=g.cutoff[p];
    const int64_t r=cut ? g.prices(p).cost(TsFixedPrediction::remap(a,h),g.rice,15,cut)
                        : int64_t(TsFixedPrediction::riceLength(a,g.rice,15))<<SCALE_BITS;
    return 256*r;
  }

  void inspect(int line,bool column)
  {
    const int length=column ? g.height : g.width;
    const int count=column ? g.width : g.height;
    const int stride=column ? g.width : 1;
    const int step=column ? 1 : g.width;
    const int start=line*step;
    // A zero disconnects two positive runs. With no neighbouring pair,
    // every change is independent and the coordinate minimum is final.
    bool connected=false;
    for (int i=1; i<length; ++i)
    {
      const int p=start+i*stride;
      if (g.q[p] && g.q[p-stride]) { connected=true; break; }
    }
    if (!connected) { return; }
    State tail{};
    std::array<std::array<uint8_t,3>,32> back{};
    int64_t baseline=0;
    for (int i=length-1; i>=0; --i)
    {
      const int p=start+i*stride;
      const int other=line ? std::abs(g.q[p-step]) : 0;
      State continuation=tail;
      if (line+1<count)
      {
        const int d=p+step;
        const int fixed=i ? std::abs(g.q[d-stride]) : 0;
        for (int k=0; k<3; ++k)
        {
          const int64_t extra=mapped(d,std::abs(g.q[d]),std::max(fixed,magnitude(p,k)));
          continuation[k]+=extra;
          if (k==selected[p]) { baseline+=extra; }
        }
      }
      baseline+=fee(p,selected[p],i ? std::abs(g.q[p-stride]) : 0,other);
      for (int prev=0; prev<3; ++prev)
      {
        const int previous=i ? magnitude(p-stride,prev) : 0;
        State costs{};
        for (int k=0; k<3; ++k) { costs[k]=fee(p,k,previous,other)+continuation[k]; }
        // Lexicographically smaller magnitude first on equal suffix costs.
        int best=costs[1]<=costs[0] ? 1 : 0;
        if (costs[2]<costs[best]) { best=2; }
        back[i][prev]=uint8_t(best);
        tail[prev]=costs[best];
      }
    }
    CHECK(tail[0]>baseline,"Lost a feasible chain");
    if (baseline-tail[0]>saving)
    {
      saving=baseline-tail[0];
      bestLine=(column ? g.height : 0)+line;
      int prev=0;
      for (int i=0; i<length; ++i)
      {
        choice[i]=back[i][prev];
        prev=choice[i];
      }
    }
  }

  void solve(int64_t before)
  {
    CHECK(g.width>32 || g.height>32,"Unsupported TS shape");
    initial.assign(g.q,g.q+entry.size());
    const int64_t reduced=relax();
    CHECK(energy()!=before-reduced,"Coordinate reduction mismatch");
    if (lineArm()==2) { return; }
    stable.assign(g.q,g.q+entry.size());
    for (int y=0; y<g.height; ++y) { inspect(y,false); }
    for (int x=0; x<g.width; ++x) { inspect(x,true); }
    static LineStats stats;
    ++stats.blocks;
    stats.repeated+=reduced>0;
    stats.repeatSaving+=reduced;
    stats.maxPasses=std::max(stats.maxPasses,uint64_t(passes));
    if (bestLine>=0)
    {
      ++stats.improved;
      stats.lineSaving+=saving;
      const bool column=bestLine>=g.height;
      const int length=column ? g.height : g.width;
      const int start=column ? bestLine-g.height : bestLine*g.width;
      const int stride=column ? g.width : 1;
      int touched=0;
      for (int i=0; i<length; ++i)
      {
        const int p=start+i*stride;
        selected[p]=choice[i];
        g.q[p]=candidate(entry[p],choice[i]);
        touched+=g.q[p]!=stable[p];
      }
      CHECK(touched<2 || energy()!=before-reduced-saving,"Coupled change or energy mismatch");
      stats.edits+=touched;
    }
  }
};
