#pragma once
#include <cstdint>
namespace n1 {
constexpr int D=128;
struct Input {mutable uint8_t x[D]; unsigned mode; unsigned active;};
unsigned predict(const Input&,unsigned,unsigned);
#ifdef N1_CAPTURE
void record(const Input&,unsigned,unsigned,unsigned);
#endif
}
