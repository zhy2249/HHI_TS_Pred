// Audit only. The bin is the unmodified R82 receiver's actual decision.
// The current residual support is read only after completing the CTU.
#pragma once
#include "CommonLib/TsTemporal.h"
#include <array>
#include <cstdio>
#include <cstdlib>
#include <vector>

namespace TsR85Audit
{
using TsTemporal::History;
using TsTemporal::Sites;
struct Record
{
  Sites region;
  std::array<int32_t, 19> fields;
};
struct Observer
{
  FILE *file = nullptr;
  std::vector<Record> pending;
  ~Observer() { if (file) std::fclose(file); }

  static int count(const History *grid, const Sites &s)
  {
    if (!grid) return -1;
    int result = 0;
    for (unsigned y=s.y; y<s.Y; ++y)
      for (unsigned x=s.x; x<s.X; ++x)
        result += grid->level.at(y*grid->stride+x) != 0;
    CHECK(unsigned(result)!=TsTwoReference::area(*grid,s), "packed and byte-grid areas differ");
    return result;
  }

  template<class Read>
  unsigned observe(Ctx &ctx, unsigned id, const CompArea &area, Read read)
  {
    const auto &a = TsTemporal::active;
    CHECK(!a.current || !a.current->online || !a.cs->sps->m_tsTwoReferenceSkip, "need R82");
    const auto &slice = *a.cs->slice;
    const auto &pic = *a.cs->picture;
    const auto region = a.sites(area);
    const History *past=nullptr, *future=nullptr;
    if (!slice.isIntra() && !slice.isIRAP())
      for (unsigned l=0; l<2; ++l)
        for (int j=0; j<slice.m_numRefIdx[l]; ++j)
        {
          const auto *ref = slice.getRefPic(RefPicList(l),j);
          if (!ref || ref->m_layerId!=pic.m_layerId) continue;
          const auto &v = ref->temporalAmplitude;
          if (!v.complete || v.poc!=ref->m_poc || v.width!=a.current->width || v.height!=a.current->height) continue;
          if (v.poc<pic.m_poc && (!past || v.poc>past->poc)) past=&v;
          if (v.poc>pic.m_poc && (!future || v.poc<future->poc)) future=&v;
        }
    const int dl = past ? pic.m_poc-past->poc : 0;
    const int dr = future ? future->poc-pic.m_poc : 0;
    const int left = count(past,region), right = count(future,region);
    CHECK((dl==1)!=(a.prior!=nullptr), "differing prior selection");
    const int raw = static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id].state_est();
    const int base = int(TsTemporal::arithmeticRow(id,raw));
    const unsigned bit = read();
    Record sample{region, {pic.m_poc,int(slice.m_uiTLayer),slice.m_iSliceQp,int(id),int(region.x),int(region.y),
                      int(region.X-region.x),int(region.Y-region.y),dl,dr,left,right,int(a.older!=nullptr),
                      raw,base,int(bit),int(TsTemporal::Price::at(base,bit)),int(TsTemporal::Price::at(raw,bit)),0}};
    pending.push_back(sample);
    return bit;
  }

  void finish()
  {
    if (!file)
    {
      const char *path = std::getenv("HHI_R85_AUDIT");
      CHECK(!path, "expected output path for diagnostic");
      file = std::fopen(path,"wbx");
      CHECK(!file, "cannot create event file");
    }
    for (auto &e : pending)
    {
      e.fields.back()=count(TsTemporal::active.current,e.region);
      CHECK(std::fwrite(e.fields.data(),sizeof(int32_t),e.fields.size(),file)!=e.fields.size(),"cannot write audit");
    }
    pending.clear();
  }
};
inline thread_local Observer audit;
}
