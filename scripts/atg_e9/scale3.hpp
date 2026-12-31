#pragma once
// Finite support, QP and motion relative features. Slot 44..51 and 57..61 are free only in S3.
template<class U> inline void projectScale(U *p)
{
  if (!p[32]) return;
  unsigned a=p[36]-(p[1]?32u-__builtin_clz(unsigned(p[1])):0u);
  unsigned spread=p[72], motion=p[68];
  p[44]=p[32]+3*a;
  p[45]=p[33]+3*a;
  p[46]=p[34]+3*a;
  p[47]=p[35]+3*a;
  p[48]=p[33]+6*spread;
  p[49]=p[33]+6*motion;
  p[50]=p[34]+256-int(p[33])-6*int(spread);
  p[51]=p[35]+256-int(p[33])-6*int(motion);
  p[57]=64+p[70]-p[71];
  p[58]=64+motion-spread;
  p[59]=p[32]+6*spread;
  p[60]=p[34]+6*spread;
  p[61]=p[34]+256-int(p[35]);
}
