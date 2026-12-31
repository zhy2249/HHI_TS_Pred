struct Range
{
  unsigned width = 510;
  uint64_t j = 0;

  unsigned interval(unsigned row, unsigned y) const
  {
    const unsigned rare = 1 + ((width * std::min(row, 511u - row)) >> 9);
    return y == (row >> 8) ? width - rare : rare;
  }
  void step(unsigned row, unsigned y)
  {
    width = interval(row, y);
    const int bound = y == (row >> 8) ? 1 : 6;
    for (int n = 0; n < bound && width < 256; ++n)
    {
      width <<= 1;
      ++j;
    }
  }
  void nonterminal()
  {
    width -= 2;
    if (width < 256) { width <<= 1; ++j; }
  }
  uint64_t bytes(uint64_t ep) const
  {
    // Terminal LPS takes seven shifts. Finish and align as in BinEncoder.
    return (j + ep + 7 + 9) / 8;
  }
};

