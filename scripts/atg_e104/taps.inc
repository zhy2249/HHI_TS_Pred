// One already available contact, then the lower median of the remaining segment.
// Exact moments if the remaining segment is homogeneous. Never examines pixels.
template<class E>
inline void taps(E &e,unsigned edge,const CodingUnit *u,const CodingStructure &cs,const Partitioner &part){
  if(!u)return;
  const auto ch=part.chType;
  const auto &rect=part.currArea().block(ch);
  const Position base=rect.pos();
  const int len=edge?rect.width:rect.height,thick=edge?rect.height:rect.width;
  const auto &k=u->block(ch);
  const int span=edge?k.width:k.height,from=edge?k.x-rect.x:k.y-rect.y;
  const int end=std::min(len,from+span);
  if(end<=0)return;
  e.offset[edge]=1+unsigned(from<0)+2*unsigned(from+span>len);
  e.cover[edge]=1+8*end/len;
  unsigned fill0=0;
  const unsigned band0=spanOf(*u,fill0);
  (edge?e.bandA:e.bandL)=band0;
  (edge?e.fillA:e.fillL)=fill0;
  auto mark=[&](int j){
    if(j*2==len)e.half[edge]=1;
    if(j*4==len||j*4==3*len)e.flags[edge]=1;
  };
  mark(end);
  e.pieces[edge]=1;
  unsigned intensity=end*band0,weight=end*fill0,act=residual(*u)?end:0;
  unsigned fine=((edge?k.height:k.width)<thick)?end:0,skip=u->skip?end:0,high=band0;
  unsigned strong=band0>=4?end:0;
  if(end<len){
    const int t=end+(len-end-1)/2;
    const Position p=edge?base.offset(t,-1):base.offset(-1,t);
    const auto *v=cs.getCURestricted(p,base,cs.slice->m_independentSliceIdx,cs.pps->getTileIdx(part.currArea().lumaPos()),ch);
    if(v){
      const auto &b=v->block(ch);
      const int at=edge?b.x-rect.x:b.y-rect.y;
      const int stop=std::min(len,at+int(edge?b.width:b.height));
      if(at>=end&&at<=t&&stop>t){
        mark(at);mark(stop);
        e.pieces[edge]=2+int(at>end)+int(stop<len);
        unsigned fill=0;
        const unsigned band=spanOf(*v,fill);
        const unsigned rem=len-end;
        intensity+=rem*band;weight+=rem*fill;high=std::max(high,band);
        if(band>=4)strong+=rem;
        if((edge?b.height:b.width)<thick)fine+=rem;
        if(v->skip)skip+=rem;
        if(residual(*v))act+=rem;
      }
    }
  }
  e.peaks[edge]=intensity/len;e.mean[edge]=weight/len;e.highest[edge]=high;e.strong[edge]=8*strong/len;
  e.thin[edge]=1+8*skip/len;e.support[edge]=1+8*act/len;e.narrow[edge]=1+8*fine/len;
}
