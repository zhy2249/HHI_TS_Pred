#pragma once
#include <algorithm>
#include <cstdint>
namespace e101 {
// Two proposals, integer variance transport and its factored half-step form.
// Products fit in signed 32 bits. floor((m*den+v*d)/(2*den)) is evaluated without a signed shift.
inline unsigned move(unsigned r,int d,unsigned lg) {
  int m=2*int(r)+1;
  return unsigned(m*((1<<lg)+(1024-m)*d))>>(1+lg);
}
inline unsigned flow(unsigned r,int s){
  return move(r,std::clamp(s,-32,32),15);
}
inline unsigned two(unsigned r,int s){
  const int d=std::clamp(s,-48,48);
  return move(move(r,d,16),d,16);
}
inline unsigned twoFine(unsigned r,int s){
  const int d=std::clamp(s,-96,96);
  return move(move(r,d,17),d,17);
}
} // namespace e101
