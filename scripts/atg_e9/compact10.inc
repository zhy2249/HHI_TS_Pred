// A source-restricted alternative to sampleBase. No reference motion state is consulted.
// Tag support: 74 to 105. One-reference rows: 0,1,12,32,36,44. Two-reference rows add
// 4,6,19..24,34,35,38,39,41,46,47,61. No other entries are read by the low-cost tables.
template<bool Pair> inline void sparseSample(const CodingStructure &cs,const Partitioner &part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra()||!sl.m_numRefIdx[RPL0])return;
  const auto *p=sl.getRefPic(RPL0,0);
  if(!p || p->isRefScaled(cs.pps))return;
  const auto v=p->getRecoBuf(COMP_Y);
  const auto &q=part.currArea().Y();
  const int x=q.x,y=q.y,w=q.width,h=q.height;
  if(x<0||y<0||x+w>int(v.width)||y+h>int(v.height))return;
  const auto *other=sl.m_numRefIdx[RPL0]>1 ? sl.getRefPic(RPL0,1):nullptr;
  if(other && other->isRefScaled(cs.pps))other=nullptr;
  const auto second=other?other->getRecoBuf(COMP_Y):CPelBuf(v);
  if(v.width!=second.width||v.height!=second.height)return;
  unsigned sum=0,lo=65535,hi=0,dmax=0,delta=0,partSum[4]{};
  for(int j=0;j<4;++j){
    const int sy=y+((h*(2*j+1))>>3);
    const auto *line=v.buf+sy*v.stride;
    for(int i=0;i<4;++i){
      const int sx=x+((w*(2*i+1))>>3);
      unsigned z=unsigned(line[sx]);
      sum+=z;
      lo=std::min(lo,z);
      hi=std::max(hi,z);
      if(Pair){
        const unsigned d=unsigned(std::abs(int(z)-second.buf[sy*second.stride+sx]));
        delta+=d; dmax=std::max(dmax,d);
        partSum[(i>>1)+2*(j>>1)]+=d;
      }
    }
  }
  using Atg83::bits;
  const unsigned area=bits(w)+bits(h);
  const unsigned adj=160-unsigned(std::clamp(sl.m_iSliceQp+64,0,159));
  t[0]=sum/16;
  t[1]=hi-lo;
  t[12]=bits(std::abs(sl.m_poc-p->m_poc));
  t[32]=6*bits(hi-lo)+adj;
  t[36]=area+bits(hi-lo);
  t[44]=t[32]+3*area;
  if(Pair){
    const unsigned high=*std::max_element(partSum,partSum+4),low=*std::min_element(partSum,partSum+4);
    t[4]=dmax;
    t[6]=delta;
    t[19]=high; t[20]=low; t[21]=high-low;
    t[22]=std::abs(int(partSum[0]+partSum[1])-int(partSum[2]+partSum[3]));
    t[23]=std::abs(int(partSum[0]+partSum[2])-int(partSum[1]+partSum[3]));
    t[24]=t[23]>t[22];
    t[34]=6*bits(dmax)+adj;
    t[35]=6*bits(delta)+adj;
    t[38]=area+bits(delta);
    t[39]=32+bits(hi-lo)-bits(delta);
    t[41]=32+bits(dmax)-bits(hi-lo);
    t[46]=t[34]+3*area;
    t[47]=t[35]+3*area;
    t[61]=t[34]+256-int(t[35]);
  }
}
inline void compactSample(const CodingStructure &cs,const Partitioner &part,uint16_t *t,unsigned tier)
{
  std::fill_n(t,106,uint16_t(0));
  query6(cs,part,t);
  if(tier==4||tier==6)sparseSample<false>(cs,part,t);
  if(tier==7||tier==8)sparseSample<true>(cs,part,t);
}
