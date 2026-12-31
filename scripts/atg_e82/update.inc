#if JVET_BJUT_ATG_E81
  // 15-bit complement maps the update for bin 1 to the update for bin 0.
  // Both used and persistent state must be evaluated from the old persistent state.
  void updatePath(unsigned bin)
  {
    static_assert(MASK_0 == 32767 && MASK_1 == 32767, "path update requires full precision");
    const int r0 = m_rate >> 4, r1 = m_rate & 15;
    const unsigned w = m_rateOffset[bin];
    const int a0 = std::max(2,r0 + int(w >> 4) - ADJUSTMENT_RANGE);
    const int a1 = std::max(2,r1 + int(w & 15) - ADJUSTMENT_RANGE);
    const unsigned m = bin * 32767u;
    const unsigned s0 = m_state[0]^m, s1 = m_state[1]^m;
    m_stateUsed[0] = uint16_t((s0 - (s0 >> a0)) ^ m);
    m_stateUsed[1] = uint16_t((s1 - (s1 >> a1)) ^ m);
    m_state[0] = uint16_t((s0 - (s0 >> r0)) ^ m);
    m_state[1] = uint16_t((s1 - (s1 >> r1)) ^ m);
  }
#endif
