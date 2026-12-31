// Diagnostic only. t[74..89] uses the previous co-located stencil, t[90..111] uses past motion.
// "other" may be absent for the first inter picture. No use of any unparsed syntax.
  if (!other || !isLuma(part.chType) || !p->m_cs || !p->m_cs->slice)return;
  static_assert(MV_FRACTIONAL_BITS_INTERNAL==4);
  int dx5[5]{},dy5[5]{};
  unsigned cover=0;
  const auto *slice5=p->m_cs->slice;
  for(int k=0;k<5;k++){
    int cx=x+((w*(k==4?2:2*(k&1)+1))>>2);
    int cy=y+((h*(k==4?2:(k&2)+1))>>2);
    if (!p->m_cs->area.Y().contains(Position(cx,cy)))return;
    const auto &info=p->m_cs->getMotionInfo(Position(cx,cy));
    if(!info.isInter || info.isIBCmot)continue;
    auto l=info.refIdx[RPL0]>=0?RPL0:RPL1;
    const int ix=info.refIdx[l];
    if(ix<0||ix>=slice5->m_numRefIdx[l])continue;
    const int base=p->m_poc-slice5->getRefPOC(l,ix);
    const int span=p->m_poc-other->m_poc;
    if(!base||!span||std::abs(base)>2048||std::abs(span)>2048)continue;
    auto scale5=[&](int mv){
      int64_t num=int64_t(mv)*span,den=int64_t(base)*16;
      if(den<0){den=-den;num=-num;}
      int64_t q=(num+(num>=0?den/2:-den/2))/den;
      return int(std::clamp<int64_t>(q,-256,256));
    };
    dx5[k]=scale5(info.mv[l].getHor());dy5[k]=scale5(info.mv[l].getVer());
    cover+=int(bool(dx5[k]||dy5[k]));
  }
  const auto get5=[](const auto&buf,int u,int v){
    return int(buf.buf[std::clamp(v,0,int(buf.height)-1)*buf.stride+std::clamp(u,0,int(buf.width)-1)]);
  };
  struct Moments5{
    unsigned sad=0,peak=0;int dc=0;
    int low=65535,high=-65535;
    void push(int d){
      sad+=std::abs(d);peak=std::max(peak,unsigned(std::abs(d)));
      dc+=d;low=std::min(low,d);high=std::max(high,d);
    }
    unsigned spread()const{return unsigned(high-low);}
    unsigned balance()const{return sad-unsigned(std::abs(dc));}
  };
  Moments5 cold,local,along,centre,source;
  int dif[16]{};unsigned variation=0,texture=0,edge0=0,edge1=0,close=0;
  for(int j=0;j<4;j++)for(int i=0;i<4;i++){
     const int sx=x+((w*(2*i+1))>>3),sy=y+((h*(2*j+1))>>3);
     const int g=(i>>1)+2*(j>>1);
     const int u=dx5[g],v0=dy5[g],s=get5(v,sx,sy),s1=get5(b1,sx,sy);
     const int f=s-s1,idx=4*j+i;
     dif[idx]=f;
     if(i)edge0+=std::abs(f-dif[idx-1]);
     if(j)edge1+=std::abs(f-dif[idx-4]);
     close+=unsigned(std::abs(f)<=2);
     int held=get5(v,sx+u,sy+v0);
     local.push(s-get5(b1,sx+u,sy+v0));
     centre.push(s-get5(b1,sx+dx5[4],sy+dy5[4]));
     along.push(held-get5(b1,sx+2*u,sy+2*v0));
     source.push(held-s);
     variation+=std::abs(s-int(t[0]));
     texture+=std::abs(s1-int(t[0]));
     cold.push(f);
  }
  auto bits5=[](unsigned p5){return Atg83::bits(p5);};
  auto q5=[&](unsigned p5){return 6*bits5(p5)+160-qcode;};
  auto cmp5=[&](unsigned a5,unsigned b5){return 32+bits5(a5)-bits5(b5);};
  t[74]=cold.spread();t[75]=cold.balance();t[76]=std::abs(cold.dc);t[77]=close;
  t[78]=variation;t[79]=texture;t[80]=edge0;t[81]=edge1;
  t[82]=q5(edge0+edge1)+3*a0;t[83]=q5(cold.balance())+3*a0;
  t[84]=cmp5(cold.sad,cold.balance());t[85]=cmp5(edge0+edge1,variation);
  t[86]=cmp5(cold.spread(),cold.peak);t[87]=cmp5(variation,texture);
  t[88]=q5(variation)+3*a0;t[89]=cmp5(variation,cold.sad);
  t[90]=local.sad;t[91]=centre.sad;t[92]=along.sad;t[93]=source.sad;
  t[94]=local.peak;t[95]=along.peak;t[96]=local.balance();t[97]=along.balance();
  t[98]=local.spread();t[99]=along.spread();t[100]=cover;
  const unsigned best=std::min({local.sad,centre.sad,cold.sad});
  t[101]=cmp5(local.sad,cold.sad);t[102]=cmp5(along.sad,cold.sad);t[103]=cmp5(centre.sad,local.sad);
  t[104]=cmp5(source.sad,cold.sad);t[105]=cmp5(best,variation);
  t[106]=q5(local.sad)+3*a0;t[107]=q5(along.sad)+3*a0;t[108]=q5(best);
  t[109]=q5(best)+3*a0;t[110]=cmp5(local.peak,cold.peak);t[111]=cmp5(along.sad,local.sad);
