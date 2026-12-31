#pragma once
#include "AtgPath.h"
#include "UnitTools.h"
#include "CodingStructure.h"

namespace AtgPath
{
inline void splitView(State &p, const CodingStructure &cs, Partitioner &partitioner, const bool (&canSpl)[6],
                      const CodingUnit *left, const CodingUnit *above)
{
  auto &a = p.a;
  a = {};
  a.node = ++p.node;
  a.phase = 1;
  a.inter = !cs.slice->isIntra();
  a.qp = cs.slice->m_iSliceQp + 64;
  const auto ch = partitioner.chType;
  const auto &blk = partitioner.currArea().block(ch);
  a.channel = to_underlying(ch);
  a.lw = AtgPath::bucket(blk.width);
  a.lh = AtgPath::bucket(blk.height);
  a.depth = partitioner.currDepth;
  a.qt = partitioner.currQtDepth;
  a.bt = partitioner.currBtDepth;
  a.split = unsigned(partitioner.currPartLevel().split);
  a.part = partitioner.currPartIdx();
  for (unsigned j = 0; j < 6; ++j) a.legal |= unsigned(canSpl[j]) << j;
  const auto nearby = [&](const CodingUnit *u, uint16_t &w, uint16_t &h, uint16_t &m) {
    if (!u) return;
    w = AtgPath::bucket(u->block(ch).width);
    h = AtgPath::bucket(u->block(ch).height);
    // Mirror cu_skip_flag and cu_residual. The encoder's RDO rootCbf is private
    // for intra/PLT. The reader keeps its initial true value except when
    // cu_skip_flag clears it for a luma CU in an I slice with IBC enabled.
    const bool implicit = CU::isIntra(*u) || CU::isPLT(*u);
    const bool initial = !(u->Y().valid() && u->slice->isIntra() && u->slice->m_ibcFlag);
    const bool root = !u->skip && (implicit ? initial : (u->mergeFlag || u->rootCbf));
    m = 1 + unsigned(u->skip) + 2 * unsigned(CU::isIntra(*u)) + 4 * unsigned(root);
  };
  nearby(left, a.lw0, a.lh0, a.left);
  nearby(above, a.aw0, a.ah0, a.above);
}
} // namespace AtgPath
