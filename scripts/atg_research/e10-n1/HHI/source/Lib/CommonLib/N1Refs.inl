struct TemporalPair
{
  const Picture *primary = nullptr;
  const Picture *secondary = nullptr;
  uint8_t distance = 0;
  uint8_t arrangement = 0;
  uint8_t qualityGap = 0;
  uint8_t span = 0;
  uint8_t intra = 0;
  bool ready = false;
};
static TemporalPair selectReferences(const Slice &sl)
{
  TemporalPair pair;
  pair.ready = true;
  if (sl.isIntra()) return pair;
  if (sl.isIRAP()) return pair;

  const Picture *nearest[2]{}, *next[2]{};
  const auto distance = [&](const Picture *p) { return std::abs(int64_t(p->m_poc) - sl.m_poc); };
  for (const auto list : { RPL0, RPL1 })
  {
    if (list == RPL1 && !sl.isInterB()) continue;
    for (int i = 0; i < sl.m_numRefIdx[list]; ++i)
    {
      const auto *p = sl.getRefPic(list, i);
      // The decoder also marks generated unavailable pictures reconstructed.
      // Those placeholders have no decoded picture header or valid motion map.
      if (!p || p == sl.m_pic || sl.m_isUsedAsLongTerm[list][i] || p->m_layerId != int(sl.m_nuhLayerId) ||
          p->m_temporalId > sl.m_uiTLayer || !p->m_referenced || !p->m_reconstructed ||
          p->m_unscaledPic != p || !p->m_cs || !p->m_cs->slice || p->m_slices.empty() ||
          !p->m_slices.front() || !p->m_slices.front()->m_picHeader || p->isRefScaled(sl.m_pps) ||
          p->m_poc != sl.getRefPOC(list, i) || p->m_poc == sl.m_poc)
      {
        continue;
      }
      // Leading RASLs may use pre-CRA references on continuous decode.
      // Trailing pictures must give the same result after a CRA seek.
      if (sl.m_iAssociatedIRAPType == NAL_UNIT_CODED_SLICE_CRA &&
          sl.m_eNalUnitType != NAL_UNIT_CODED_SLICE_RASL && p->m_poc < sl.m_iAssociatedIRAPPOC)
      {
        continue;
      }
      const int side = p->m_poc > sl.m_poc;
      const Picture *&first = nearest[side];
      if (!first || distance(p) < distance(first))
      {
        next[side] = first;
        first = p;
      }
      else if (!next[side] && p->m_poc != first->m_poc)
      {
        next[side] = p;
      }
    }
  }
  // When opposite references are missing, retain a companion in
  // list order. A new nearest reference displaces the previous one.
  // Prefer a bracket. For an equidistant pair, use the closer temporal
  // layer for texture, motion and labels, then prefer the earlier POC.
  const auto *past = nearest[0];
  const auto *future = nearest[1];
  const int side = future && (!past || distance(future) < distance(past) ||
                              (distance(future) == distance(past) && future->m_temporalId > past->m_temporalId));
  pair.primary = nearest[side];
  pair.secondary = nearest[1 - side] ? nearest[1 - side] : next[side];
  // Compute reference geometry once per slice or entropy reset. The same
  // rules apply to all lists. No decision uses the SPS reorder limit.
  if (pair.primary)
  {
    const Picture &p = *pair.primary;
    pair.distance = uint8_t(bits(unsigned(distance(&p))));
    pair.qualityGap = uint8_t(std::clamp(64 + sl.m_iSliceQp - p.m_slices.front()->m_iSliceQp, 0, 159));
    pair.intra = p.m_slices.front()->isIntra() ? 2 : 1;
    if (pair.secondary)
    {
      pair.arrangement = (p.m_poc < sl.m_poc) != (pair.secondary->m_poc < sl.m_poc) ? 2 : 1;
      pair.span = uint8_t(bits(unsigned(std::abs(int64_t(pair.secondary->m_poc) - p.m_poc))));
    }
  }
  return pair;
}

// A collocated MV is indexed in its owning slice, not the current slice
// or the last slice of the picture. Read saved POCs, never an older DPB pointer.
static int motionBaseline(const Picture &src, const Picture *dst, const MotionInfo &mi, RefPicList &chosen)
{
  const Slice *owner = nullptr;
  for (const auto *slice : src.m_slices)
  {
    if (slice && slice->m_independentSliceIdx == mi.sliceIdx)
    {
      owner = slice;
      break;
    }
  }
  if (!owner) return 0;
  const int64_t span = dst ? int64_t(src.m_poc) - dst->m_poc : 0;
  int best = 0;
  for (const auto list : { RPL0, RPL1 })
  {
    const int i = mi.refIdx[list];
    if (!(mi.interDir & (1 << list)) || i < 0 || i >= owner->m_numRefIdx[list] ||
        owner->m_isUsedAsLongTerm[list][i]) continue;
    const int64_t base = int64_t(src.m_poc) - owner->getRefPOC(list, i);
    if (!base || std::abs(base) > 2048) continue;
    // A direct link wins. Otherwise prefer the matching direction, then
    // the endpoint nearest the second picture. L0 breaks exact ties.
    const bool same = base * span >= 0;
    const bool prior = best * span >= 0;
    if (!best || (same != prior ? same : std::abs(base - span) < std::abs(best - span)))
    {
      chosen = list;
      best = int(base);
      if (base == span) break;  // An exact endpoint cannot be improved.
    }
  }
  return best;
}

