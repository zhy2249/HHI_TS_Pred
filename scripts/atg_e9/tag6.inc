// One byte per 4x4 luma support. Store only after the entire CU has been parsed.
inline uint8_t leafLabel(const CodingUnit&cu)
{
  unsigned area=std::min(15u,Atg83::bits(cu.Y().width)+Atg83::bits(cu.Y().height)-1u);
  if(cu.skip)return uint8_t(16*area);
  if(CU::isPLT(cu)||!cu.firstTU)return uint8_t(16*area+1u);
  unsigned fill;
  const unsigned b=Atg83::spanOf(cu,fill);
  const unsigned intra=CU::isIntra(cu)||CU::isIBC(cu);
  const unsigned code=b ? 4u+intra*6u+std::min(5u,(b-1)>>1)
                        : intra?3u:Atg83::residual(cu)?2u:1u;
  return uint8_t(16*area+code);
}
struct Map6 {
  int poc=-99999;
  int stride=0,lines=0;
  std::vector<uint8_t> cells;
  void init(const Picture&pic){
    poc=pic.m_poc;
    stride=(pic.getPicWidthInLumaSamples()+3)/4;
    lines=(pic.getPicHeightInLumaSamples()+3)/4;
    cells.assign(size_t(stride)*lines,0);
  }
  void store(const CodingUnit&cu){
    const auto &q=cu.Y();
    const uint8_t label=leafLabel(cu);
    unsigned lo=unsigned(q.x)>>2,hi=std::min(unsigned(stride),(unsigned(q.x)+q.width+3)>>2);
    for(unsigned v=unsigned(q.y)>>2;v<std::min(unsigned(lines),(unsigned(q.y)+q.height+3)>>2);++v)
       if(lo<hi)std::fill(cells.begin()+size_t(v)*stride+lo,cells.begin()+size_t(v)*stride+hi,label);
  }
  unsigned get(int x,int y)const{
    if(x<0||y<0||x/4>=stride||y/4>=lines)return 0;
    return cells[size_t(y/4)*stride+x/4];
  }
};
inline void queryLabels(const Map6&map,const CompArea&q,uint16_t *t)
{
  unsigned minA=16,maxA=0,sumA=0,small=0,large=0,ia=0,skip=0,active=0,full=0;
  unsigned cnt=0,peak=0,total=0,ax[4]{},bx[4]{};
  const unsigned now=Atg83::bits(q.width)+Atg83::bits(q.height)-1;
  for(unsigned k=0;k<5;k++){
    int cx=q.x+((q.width*(k==4?2:2*(k&1)+1))>>2);
    int cy=q.y+((q.height*(k==4?2:(k&2)+1))>>2);
    unsigned key=map.get(cx,cy),area=key>>4,cls=key&15;
    if (!area)continue;
    unsigned freq=cls<4?0:1+((cls-4)%6);
    minA=std::min(minA,area);maxA=std::max(maxA,area);
    sumA+=area;small+=area<now;large+=area>now;++cnt;
    ia+=cls==3||cls>=10;skip+=cls==0;active+=cls>=4;full+=freq>=3;
    peak=std::max(peak,freq);total+=freq;
    if(k<4){ax[k]=area;bx[k]=freq;}
    else{
       t[74]=area;t[75]=32+now-area;
       t[89]=cls;t[90]=freq;t[91]=32+2*freq-area;t[92]=area+2*freq;
    }
  }
  if(!cnt)return;
  auto gap=[](unsigned x,unsigned y){return unsigned(std::abs(int(x)-int(y)));};
  t[76]=minA;t[77]=maxA;t[78]=maxA-minA;t[79]=sumA;
  t[80]=32+now-minA;t[81]=32+now-maxA;t[82]=96+now*cnt-sumA;
  t[83]=small;t[84]=large;
  t[85]=gap(ax[0]+ax[1],ax[2]+ax[3]);t[86]=gap(ax[0]+ax[2],ax[1]+ax[3]);
  t[87]=t[85]>t[86];t[88]=cnt;
  t[93]=ia;t[94]=skip;t[95]=active;t[96]=full;
  t[97]=peak;t[98]=total;t[99]=96+total*2-sumA;
  t[100]=gap(bx[0]+bx[1],bx[2]+bx[3]);t[101]=gap(bx[0]+bx[2],bx[1]+bx[3]);
  t[102]=t[100]>t[101];t[103]=32+peak-t[90];
  t[104]=32+t[90]*cnt-total;t[105]=peak+now;
}
inline thread_local std::unordered_map<const Picture*,Map6> store6;
inline void capture(const CodingUnit &cu)
{
  if(!cu.Y().valid()||!isLuma(cu.chType))return;
  auto *pic=cu.cs->picture;
  auto &m=store6[pic];
  if(m.poc!=pic->m_poc)m.init(*pic);
  m.store(cu);
}
inline void query6(const CodingStructure&cs,const Partitioner&part,uint16_t *t)
{
  auto &sl=*cs.slice;
  if(sl.isIntra()||!sl.m_numRefIdx[RPL0]||!isLuma(part.chType))return;
  const auto *p=sl.getRefPic(RPL0,0);
  if(!p||p->isRefScaled(cs.pps))return;
  auto it=store6.find(p);
  if(it!=store6.end()&&it->second.poc==p->m_poc)
     queryLabels(it->second,part.currArea().Y(),t);
}
