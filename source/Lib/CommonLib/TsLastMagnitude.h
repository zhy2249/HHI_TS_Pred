// R26: a native amplitude context and its decoder-visible singleton/AC partition.
#pragma once
#include "Contexts.h"
#include <array>
#include <vector>

namespace TsLastMagnitude
{
constexpr uint64_t grid=32768, weights=16777216;
inline unsigned unit(unsigned state) { return (state&~63u)+32; }
inline uint64_t blend(uint64_t w,unsigned a,unsigned c) { return (weights-w)*a+w*c; }
inline unsigned forecast(uint64_t w,unsigned a,unsigned c)
{
  const unsigned m=unsigned((blend(w,unit(a),unit(c))+weights/2)/weights);
  return (m>>6)==(a>>6)?a:m;
}
inline unsigned posterior(uint64_t w,unsigned a,unsigned c,unsigned b)
{
  const unsigned pa=b?unit(a):unsigned(grid)-unit(a);
  const unsigned pc=b?unit(c):unsigned(grid)-unit(c);
  const uint64_t den=blend(w,pa,pc);
  return unsigned(std::clamp((w*pc*weights+den/2)/den,uint64_t(1),weights-1));
}
struct Child { BinProbModel_Std state; unsigned epoch=0; };
struct Trial { unsigned parent,child,mixed,before; Child *slot; };
template<unsigned Classes> class PartitionModel
{
public:
  void reset()
  {
    if(++m_epoch==0) { m_rows.clear();m_epoch=1; }
    m_w=weights/2;
  }
  Trial enter(const Ctx &ctx,unsigned id,unsigned category)
  {
    if(m_rows.empty()) { m_rows.resize(ContextSetCfg::NumberOfContexts); }
    CHECK(category>=Classes,"Amplitude subclass outside registered range");
    auto &slot=m_rows[id][category];
    const auto &parent=static_cast<const CtxStore<BinProbModel_Std>&>(ctx)[id];
    if(slot.epoch!=m_epoch) { slot.state=parent;slot.epoch=m_epoch; }
    const unsigned a=parent.state(),c=slot.state.state();
    return {a,c,forecast(m_w,a,c),m_w,&slot};
  }
  unsigned accept(const Trial &t,unsigned b)
  {
    t.slot->state.update(b);m_w=posterior(t.before,t.parent,t.child,b);return m_w;
  }
private:
  std::vector<std::array<Child,Classes>> m_rows;
  unsigned m_epoch=1,m_w=weights/2;
};
using Model=PartitionModel<2>;
} // namespace TsLastMagnitude
