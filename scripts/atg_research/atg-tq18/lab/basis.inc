#if JVET_BJUT_TQ18 == 2
#include "TQ18.h"
namespace tq18 {
// The two integer contractions match TQ16. Max |M|=176, n<=32, input <=16 bits.
// Sign prediction retains the original normalized border templates in both directions.
inline int scale(int x, int shift) { return (x + (1 << (shift-1))) >> shift; }

inline void forward(tq16::Atom atom, const Pel* residual, TCoeff* buf, TCoeff* dst, int w, int h)
{
  const int16_t *H=tq16::matrix(atom,w,false), *V=tq16::matrix(atom,h,true);
  CHECK(!H || !V || !residual,"TQ18 D0 unavailable analysis matrix");
  const int sx=floorLog2(w)+1,sy=floorLog2(h)+6;
  for(int y=0;y<h;++y)
    for(int k=0;k<w;++k)
    {
      int sum=0;
      for(int x=0;x<w;++x)sum+=residual[y*w+x]*H[k*w+x];
      buf[k*h+y]=scale(sum,sx);
    }
  for(int x=0;x<w;++x)
    for(int k=0;k<h;++k)
    {
      int sum=0;
      for(int y=0;y<h;++y)sum+=buf[x*h+y]*V[k*h+y];
      dst[k*w+x]=scale(sum,sy);
    }
}

inline void inverse(tq16::Atom atom, const TCoeff* src, TCoeff* buf, PelBuf &dst)
{
  const int w=dst.width,h=dst.height;
  const int16_t *H=tq16::matrix(atom,w,false), *V=tq16::matrix(atom,h,true);
  CHECK(!H || !V,"TQ18 D0 unavailable synthesis matrix");
  for(int y=0;y<h;++y)
  {
    int sum[32]={};
    for(int k=0;k<h;++k)
      for(int x=0;x<w;++x)sum[x]+=src[k*w+x]*V[k*h+y];
    for(int x=0;x<w;++x)buf[y*w+x]=Clip3(-32768,32767,scale(sum[x],7));
  }
  for(int y=0;y<h;++y)
  {
    int sum[32]={};
    for(int k=0;k<w;++k)
      for(int x=0;x<w;++x)sum[x]+=buf[y*w+k]*H[k*w+x];
    for(int x=0;x<w;++x)dst.at(x,y)=Pel(Clip3(-32768,32767,scale(sum[x],10)));
  }
}
} // namespace tq18
#endif
