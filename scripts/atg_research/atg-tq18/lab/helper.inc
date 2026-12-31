inline bool eligible(const TransformUnit &tu)
{
  const auto &s = *tu.cs->slice;
  const auto &b = tu.blocks[COMP_Y];
  const int limit = CU::isIntra(*tu.cu) ? 32 : 16;
  return s.m_depQuantEnabledIdc == 1 && !s.m_signDataHidingEnabledFlag && !s.m_explicitScalingListUsed &&
         s.m_sps->m_bitDepths[ChannelType::LUMA] == 10 && !tu.cu->sbtInfo && !CU::isIBC(*tu.cu) &&
         b.width >= 4 && b.height >= 4 && b.width <= limit && b.height <= limit &&
         TU::getDelayedSignCoding(tu, COMP_Y);
}

inline Summary summarize(const TransformUnit &tu)
{
  Summary a;
  const auto &b = tu.blocks[COMP_Y];
  const auto *p = g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)];
  const auto *q = tu.getCoeffs(COMP_Y).buf;
  for (int j = 0; j <= tu.lastPos[COMP_Y]; ++j)
    a.add(j, unsigned(std::abs(q[p[j].idx])));
  return a;
}

inline bool replacement(const Summary &a, bool intra, int t)
{
#if JVET_BJUT_TQ18 == 2
  return a.active(intra) && tq16::select(intra,t,a.s) != tq16::Atom::unchanged;
#else
  return false;
#endif
}

inline void record(const Summary &a, bool intra, int t)
{
  struct Usage
  {
    unsigned long long hidden = 0, changed = 0, tag = 0;
    ~Usage()
    {
      std::fprintf(stderr, "%s hidden=%llu changed=%llu check=%llx\n", TQ18_NAME, hidden, changed, tag);
    }
  };
  static thread_local Usage stats;
  ++stats.hidden;
  stats.changed += replacement(a,intra,t);
  stats.tag += (a.K * 257u + a.mass) * 128u + 16u*t + a.s*4u + a.h;
}
} // namespace tq18
