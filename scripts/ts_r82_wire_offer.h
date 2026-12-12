// Independent byte-grid calculation inside a normal R69 reader. The active
// R69 entropy decoder keeps its own partition while two shadow encoders run.
struct PairedSupport
{
  unsigned selected=0,alternative=0;
  uint64_t gates=0,eligible=0,changed=0;
  int64_t fractional=0;
  void before(unsigned id,unsigned base,const Sites &region)
  {
    selected=alternative=base;
    if(!active.prior)return;
    const auto &slice=*active.cs->slice;
    const auto &pic=*active.cs->picture;
    const History *earlier=nullptr;
    for(unsigned l=0;l<2;++l)for(int i=0;i<slice.m_numRefIdx[l];++i)
    {
      const auto *p=slice.getRefPic(RefPicList(l),i);
      if(!p || p->m_layerId!=pic.m_layerId || p->m_poc!=pic.m_poc-2)continue;
      const auto &g=p->temporalAmplitude;
      if(g.complete && g.poc==p->m_poc && g.width==active.current->width && g.height==active.current->height)earlier=&g;
    }
    if(!earlier)return;
    int difference=0;
    for(unsigned y=region.y;y<region.Y;++y)for(unsigned x=region.x;x<region.X;++x)
      difference+=int(active.prior->level[y*active.prior->stride+x]!=0)-int(earlier->level[y*earlier->stride+x]!=0);
    if(difference==0)return;
    ++eligible;
    const unsigned yes=(difference>0?71u:64u)*(2*base+1);
    const unsigned no=(difference>0?64u:94u)*(1023-2*base);
    alternative=std::min(511u,512*yes/(yes+no));
    if(alternative!=base)
    {
      ++changed;
      TsWire::trace.offer(28,id,64*base+32,64*alternative+32);
    }
  }
  void after(unsigned bit)
  {
    ++gates;fractional+=Price::at(alternative,bit)-Price::at(selected,bit);
  }
  ~PairedSupport()
  {
    std::fprintf(stderr,"R82_PAID %llu %llu %llu %lld\n",(unsigned long long)gates,(unsigned long long)eligible,
                 (unsigned long long)changed,(long long)fractional);
  }
};
inline thread_local PairedSupport supportPrice;
