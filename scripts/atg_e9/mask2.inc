  // Locally normalised contrast and activity. All values are available on entry to the node.
  auto log2p=[](unsigned v){return Atg83::bits(v);};
  const unsigned a0=log2p(w)+log2p(h);
  const unsigned qcode=unsigned(std::clamp(sl.m_iSliceQp+64,0,159));
  const unsigned rng=hi-lo;
  t[32]=6*log2p(rng)+160-qcode;
  t[33]=6*log2p(dx+dy)+160-qcode;
  t[34]=6*log2p(dmax)+160-qcode;
  t[35]=6*log2p(delta)+160-qcode;
  t[36]=a0+log2p(rng);
  t[37]=a0+log2p(dx+dy);
  t[38]=a0+log2p(delta);
  t[39]=32+log2p(rng)-log2p(delta);
  t[40]=32+log2p(rng)-log2p(dx+dy);
  t[41]=32+log2p(dmax)-log2p(rng);
  t[42]=32+log2p(peak)-log2p(dmax);
  t[43]=32+log2p(curv)-log2p(dx+dy);
  if (!p->m_cs || !p->m_cs->slice || !isLuma(part.chType))return;
  unsigned minDepth=255,maxDepth=0,depSum=0,nMotion=0,isIBC=0,bi=0,lic=0,bcw=0;
  unsigned maxMotion=0,motionSum=0,refChange=0;
  int xlo=0x7fffffff,ylo=0x7fffffff,xhi=-0x7fffffff,yhi=-0x7fffffff;
  for(int j=0;j<5;j++){
    int px=x+((w*(j==4?2:2*(j&1)+1))>>2);
    int py=y+((h*(j==4?2:(j&2)+1))>>2);
    const Position pos(px,py);
    if(!p->m_cs->area.Y().contains(pos))return;
    if(sl.m_sps->m_tempPartPredEnabledFlag){
       auto d=p->m_cs->getQtDepthInfo(pos);
       unsigned dep=2*d.qtDepth+d.mttDepth;
       minDepth=std::min(minDepth,dep);maxDepth=std::max(maxDepth,dep);depSum+=dep;
       if(j==4){
          t[44]=d.minQtDepth;t[45]=d.qtDepth;t[46]=d.maxBtDepth;t[47]=d.mttDepth;
          t[48]=dep;t[49]=a0+dep;t[50]=32+int(d.qtDepth)-int(part.currQtDepth);
          t[51]=32+int(d.mttDepth)-int(part.currBtDepth);
       }
    }
    const MotionInfo &info=p->m_cs->getMotionInfo(pos);
    if(info.isIBCmot){++isIBC;continue;}
    if(!info.isInter)continue;
    ++nMotion;bi+=info.interDir==3;lic+=info.usesLIC;bcw+=info.bcwIdx!=0;
    auto idx=info.refIdx[RPL0]>=0 ? RPL0:RPL1;
    if(info.refIdx[idx]<0)continue;
    int mvx=info.mv[idx].getHor(),mvy=info.mv[idx].getVer();
    unsigned mag=unsigned(std::abs(mvx)+std::abs(mvy));
    xlo=std::min(xlo,mvx);xhi=std::max(xhi,mvx);
    ylo=std::min(ylo,mvy);yhi=std::max(yhi,mvy);
    maxMotion=std::max(maxMotion,mag);motionSum+=mag;
    refChange+=info.refIdx[idx]>0;
    if(j==4){
       t[52]=log2p(mag)+1;t[53]=log2p(std::abs(mvx));t[54]=log2p(std::abs(mvy));
       t[55]=info.interDir;t[56]=info.refIdx[idx]+1;
    }
  }
  if(minDepth!=255){t[57]=minDepth;t[58]=maxDepth;t[59]=maxDepth-minDepth;t[60]=depSum;t[61]=depSum+5*a0;}
  t[62]=nMotion;t[63]=bi;t[64]=isIBC;t[65]=lic;t[66]=bcw;t[67]=refChange;
  t[68]=log2p(maxMotion);t[69]=log2p(motionSum);
  if(xhi>=xlo){
    t[70]=log2p(xhi-xlo);t[71]=log2p(yhi-ylo);t[72]=log2p((xhi-xlo)+(yhi-ylo));
    t[73]=log2p((xhi-xlo)+(yhi-ylo))+a0;
  }

