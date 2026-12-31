#if JVET_BJUT_ATG_E81 && !ENABLE_CABAC_DUMP && !ENABLE_TRACING && !RExt__DECODER_DEBUG_BIT_STATISTICS
  if (path.mode == 3 && !tsAudit)
  {
    const unsigned q = probModel.state_est();
    const unsigned g = Atg82::families[ctxId];
    const unsigned used = Atg82::row(path,ctxId,q,g);
    const unsigned lps = AtgE4::lps(m_range,used);
    const unsigned upper = m_range - lps;
    const unsigned split = upper << 7;
    const unsigned pick = m_value >= split;
    const unsigned y = (used >> 8) ^ pick;
    const unsigned width = pick ? lps : upper;
    const int shift = pick ? probModel.getRenormBitsLPS(lps) : int(upper < 256);
    m_range = width << shift;
    m_value = (m_value - (pick ? split : 0)) << shift;
    m_bitsNeeded += shift;
    if (m_bitsNeeded >= 0)
    {
      m_value += m_bitstream->readByte() << m_bitsNeeded;
      m_bitsNeeded -= 8;
    }
    Atg82::push(path,ctxId,q,y,g);
    probModel.updatePath(y);
    m_binBuffer.addBin(y,ctxId);
    return y;
  }
#endif
