#if JVET_BJUT_ATG_E81
  uint16_t pathEstimate() const
  {
    // Normalize the two products to a common fixed shift.
    static constexpr auto w = []() {
      std::array<uint16_t,64> table{};
      constexpr unsigned rate[5] = {10,12,16,20,22};
      for(unsigned i=0;i<5;++i)
        for(unsigned j=0;j<5;++j)
        {
          const unsigned n=rate[i]+rate[j]<=32;
          table[i*8+j]=uint16_t((rate[i]+256*rate[j])<<n);
        }
      return table;
    }();
    const unsigned pair=w[m_weight & 63];
    return uint16_t(((pair&255)*m_stateUsed[0]+(pair>>8)*m_stateUsed[1])>>12);
  }
#endif
