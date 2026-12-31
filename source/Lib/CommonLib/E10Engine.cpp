#include "CommonDef.h"
#if JVET_BJUT_ATG_E10
#include "E10/State.h"
namespace e10 {
namespace {
#include "E10/Rows.inc"
#include "E10/Interval.inc"
}
unsigned State::predict(const Point&pt) {
  Input z;
  materialise(z,pt,region,memory);
  return requestRow(mode,families[pt.c],z);
}
} // namespace e10
#endif
