// Included in TsTemporal after its native history and integer price definitions.
class TransitionObservation
{
  FILE *output;
  static int compare(int a, int b) { return int(a>b)-int(a<b); }
public:
  TransitionObservation()
  {
    const char *fd=std::getenv("HHI_R81_FD");
    CHECK(!fd,"missing transition observation output");
    output=fdopen(dup(std::atoi(fd)),"wb");
    CHECK(!output,"invalid transition output");
  }
  ~TransitionObservation() { std::fclose(output); }
  void record(const Sites &region, unsigned nativeBand, unsigned parent, unsigned selected, unsigned value)
  {
    const auto &slice=*active.cs->slice;
    const auto &pic=*active.cs->picture;
    const History *older=nullptr;
    if(active.prior && !slice.isIntra() && !slice.isIRAP())
      for(unsigned l=0;l<2;++l)
        for(int i=0;i<slice.m_numRefIdx[l];++i)
        {
          const auto *ref=slice.getRefPic(RefPicList(l),i);
          if(!ref || ref->m_layerId!=pic.m_layerId || ref->m_poc!=pic.m_poc-2)continue;
          const auto &h=ref->temporalAmplitude;
          if(h.complete && h.poc==ref->m_poc && h.width==active.current->width && h.height==active.current->height)
          {
            CHECK(older && older!=&h,"ambiguous same-layer second reference");
            older=&h;
          }
        }
    int z=0,a=0,b=0,o=0,first=0,past=0,trend=0;
    if(older)
    {
      for(unsigned y=region.y;y<region.Y;++y)
        for(unsigned x=region.x;x<region.X;++x)
        {
          const bool recent=active.prior->level.at(y*active.prior->stride+x)!=0;
          const bool old=older->level.at(y*older->stride+x)!=0;
          z+=!recent && !old; a+=recent && !old; b+=!recent && old; o+=recent && old;
        }
      first=a+o; past=b+o;
      const int n=z+a+b+o;
      CHECK(n<=0 || n>1024 || unsigned(n)!=region.size(),"unexpected C/E gate area");
      CHECK(nativeBand!=unsigned(first==0?0:first==n?4:2*first<n?1:2*first==n?2:3),"native R69 occupancy disagrees");
      trend=compare(first,past)*compare((2*o+1)*(n-past+1),(2*a+1)*(past+1));
    }
    const std::array<int32_t,16> event={pic.m_poc,int(region.size()),int(older!=nullptr),z,a,b,o,first,past,trend,
        int(nativeBand),int(parent),int(selected),int(value),int(Price::at(selected,value)),int(Price::at(parent,value))};
    CHECK(std::fwrite(event.data(),sizeof(int32_t),event.size(),output)!=event.size(),"transition observer pipe closed");
  }
};
inline thread_local TransitionObservation transitionObservation;
