#if JVET_BJUT_DQ8
// Only four-state luma DQ records alternate incoming edges. A column has
// 4 x (even, odd, zero), at most 2 start edges and at most 4 group skips.
struct Dq8Edge
{
  int64_t cost;
  TCoeff  level;
  int8_t  src, dst;
};

struct Dq8Column
{
  Dq8Edge   edge[18];
  Decision *base;
  int       count;
  void add(Decision& dst, int64_t cost, TCoeff level, int source)
  {
    if (cost >= (int64_t(1) << 50)) return;
    CHECKD(count >= 18 || &dst < base || &dst >= base + 4, "DQ8 edge overflow");
    edge[count++] = {cost, level, int8_t(source), int8_t(&dst - base)};
  }
};

class Dq8Bank
{
  static constexpr int64_t unreachable = int64_t(1) << 50;
  struct Pick
  {
    int64_t cost;
    int order;
    int column;
    int end;
    Dq8Edge value;
    bool operator<(const Pick& b) const
    {
      return cost < b.cost || (cost == b.cost && order < b.order);
    }
  };
  static bool valid(const TransformUnit& tu, const Dq8::Word& w)
  {
    const MtsType mode = tu.mtsIdx[COMP_Y];
    if (w.last < 0) return false;
    if (isNST(mode)) return w.last >= LFNST_LAST_SIG_LUMA;
    if (!isMTS(mode)) return true;
    if (w.last == 0) return false;
    if (!CU::isIntra(*tu.cu)) return true;
    const int cls = (w.sum > MTS_TH_COEFF[1]) ? 2 : (w.sum > MTS_TH_COEFF[0]);
    return int(mode)-int(MtsType::MTS_1) < int(MTS_NCANDS[cls]);
  }

  static bool trace(Dq8::Word& w, int end, const Decision* trellis, int first,
                    const TCoeff* input, const ScanElement* scan, int n, const Pick* pick)
  {
    std::memset(w.q, 0, sizeof(TCoeff) * n);
    w.sum = 0;
    w.last = -1;
    w.end = end;
    w.edit = -1;
    int s = end;
    for (int j = 0; s >= 0 && j <= first; ++j)
    {
      CHECKD(s >= 8, "Invalid DQ predecessor");
      Decision d = trellis[j*8 + s];
      if (pick && j == pick->column)
      {
        if ((s & 3) != pick->value.dst || d.rdCost >= unreachable) return false;
        d.absLevel = pick->value.level;
        d.prevId = pick->value.src;
        w.edit = j;
      }
      if (d.absLevel < 0) return false;
      const int p = scan[j].idx;
      w.q[p] = input[p] < 0 ? -d.absLevel : d.absLevel;
      if (d.absLevel) w.last = j;
      w.sum += d.absLevel;
      s = d.prevId;
    }
    return s == -1 && (!pick || w.edit >= 0);
  }

public:
  Dq8Column  columns[Dq8::maxArea];
  Dq8::Paths pool;
  bool       collect = false;

  void finish(const TransformUnit& tu, const TCoeff* input, const ScanElement* scan,
              const Decision* trellis, int first, int winner, TCoeff sum)
  {
    const int n = int(tu.blocks[COMP_Y].area());
    auto& origin = pool.words[0];
    const auto q = tu.getCoeffs(COMP_Y).buf;
    std::memcpy(origin.q,q,sizeof(TCoeff)*n);
    origin.sum = sum;
    origin.end = winner;
    origin.last = tu.lastPos[COMP_Y];
    origin.edit = -1;
    if (!valid(tu,origin)) return;
    pool.count = 1;
    pool.baselineK = 0;
    for (int j=0; j<=origin.last; ++j) pool.baselineK += q[scan[j].idx] != 0;

    for (int s=0; s<4; ++s)
    {
      if (s == winner || trellis[s].rdCost >= unreachable) continue;
      auto& w = pool.words[pool.count];
      if (trace(w,s,trellis,first,input,scan,n,nullptr) && valid(tu,w)) ++pool.count;
    }
    if (pool.baselineK < Dq8::minNonzero) return;
    CHECKD(!collect, "DQ8: missing trellis columns");

    // Rank before pixel evaluation. Visit terminal survivors including those
    // whose own words are ineligible: a single replacement can be legal.
    Pick top[Dq8::maxExtra];
    int ids[Dq8::maxExtra];
    int used = 0;
    for (int end=0; end<4; ++end)
    {
      if (trellis[end].rdCost >= unreachable) continue;
      const int64_t terminalGap = trellis[end].rdCost - trellis[winner].rdCost;
      for (int j=0,s=end; s>=0 && j<=first; ++j)
      {
        const Decision& chosen = trellis[j*8+s];
        const Dq8Column& col = columns[j];
        const int target = s & 3;
        s = chosen.prevId;
        // A skipped group's placeholders are not genuine merge points.
        if (chosen.rdCost >= unreachable) continue;
        for (int k=0; k<col.count; ++k)
        {
          const Dq8Edge& edge = col.edge[k];
          if (edge.dst != target || (edge.src == chosen.prevId && edge.level == chosen.absLevel)) continue;
          const int64_t gap = edge.cost - chosen.rdCost;
          CHECKD(gap < 0, "DQ8: negative merge gap");
          const Pick item {terminalGap + gap, ((first-j)*18+k)*4+end, j, end, edge};
          if (used == Dq8::maxExtra && !(item < top[used-1])) continue;
          // The next candidate is checked in scratch space so that a failed
          // legality check never overwrites the last retained word.
          Dq8::Word trial;
          if (!trace(trial,end,trellis,first,input,scan,n,&item) || !valid(tu,trial)) continue;
          int pos = used;
          if (used == Dq8::maxExtra) --pos;
          const int slot = (used == Dq8::maxExtra) ? ids[pos] : pool.count + used;
          while (pos>0 && item < top[pos-1])
          {
            top[pos]=top[pos-1];ids[pos]=ids[pos-1];--pos;
          }
          ids[pos]=slot;top[pos]=item;
          if (used < Dq8::maxExtra) ++used;
          auto& w = pool.words[slot];
          std::memcpy(w.q,trial.q,n*sizeof(TCoeff));
          w.sum=trial.sum;w.last=trial.last;w.end=end;w.edit=j;
        }
      }
    }
    pool.count += used;
  }
};
#endif
