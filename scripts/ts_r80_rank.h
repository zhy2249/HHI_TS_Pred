#pragma once
#include "CommonLib/CodingStructure.h"
#include "CommonLib/Picture.h"
#include "BinDecoder.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <unistd.h>

namespace TsR80
{
class Observe
{
  FILE *pipe = nullptr;
  bool eligible = false;
  void emit(std::array<int32_t, 12> row)
  {
    CHECK(std::fwrite(row.data(), sizeof(int32_t), row.size(), pipe) != row.size(), "closed TS rank audit");
  }

public:
  Observe()
  {
    const char *fd = std::getenv("HHI_R80_FD");
    CHECK(!fd, "missing TS rank observation pipe");
    pipe = fdopen(dup(std::atoi(fd)), "wb");
    CHECK(!pipe, "invalid TS rank observation pipe");
  }
  ~Observe() { if (pipe) std::fclose(pipe); }

  void begin(const TransformUnit &tu, CompID c, const CoeffCodingContext &g)
  {
    eligible = g.bdpcm() == BdpcmMode::NONE;
    if (!eligible) return;
    const auto &s = *tu.cu->slice;
    const auto &pic = *tu.cs->picture;
    const auto &a = tu.blocks[c];
    bool referenced = false;
    if (!s.isIRAP() && !s.isIntra())
      for (int list = 0; list < 2; ++list)
        for (int j = 0; j < s.m_numRefIdx[list]; ++j)
        {
          const auto *r = s.getRefPic(RefPicList(list), j);
          if (r && r->m_poc == s.m_poc - 1 && r->m_layerId == pic.m_layerId) referenced = true;
        }
    const auto buf = pic.getRecoBuf();
    const auto &plane = buf.get(c);
    emit({0, s.m_poc, int(pic.m_layerId), int(referenced), int(c), a.x, a.y,
          int(a.width), int(a.height), int(plane.width), int(plane.height), g.maxLog2TrDRange()});
  }

  unsigned bin(BinDecoderBase &dec, unsigned id, unsigned pos, unsigned threshold)
  {
    if (!eligible) return dec.decodeBin(id);
    const auto &row = static_cast<const CtxStore<BinProbModel_Std>&>(dec.getCtx())[id];
    const int index = row.state_est(), c0 = row.estFracBits(0), c1 = row.estFracBits(1);
    const unsigned b = dec.decodeBin(id);
    emit({1, int(pos), int(threshold), index, int(b), c0, c1, int(id)});
    return b;
  }

  void level(int pos, int rank, int a, int mapped, int p)
  {
    if (eligible) emit({2, pos, rank, a, mapped, p});
  }
};
inline thread_local Observe observer;
}
