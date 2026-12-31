  if(isLuma(compID) && tq7::ok(tu)){
    const auto &b=tu.blocks[COMP_Y];const auto q=tu.getCoeffs(COMP_Y);
    const int w=b.width,h=b.height,n=w*h;
    int hdr[]={tu.cs->slice->m_poc,b.x,b.y,w,h};
    static FILE*fp=std::fopen("band.bin","wb");if(!fp)std::abort();
    std::fwrite(hdr,4,5,fp);
    TCoeff stash[1024];Pel v[1024];std::copy_n(m_tempCoeff,n,stash);
    for(int i=0;i<n;i++)if(std::abs(q.at(i%w,i/w))!=1)m_tempCoeff[i]=0;
    if(TU::getNstIdx(tu,COMP_Y))xInvLfnst(tu,COMP_Y);
    PelBuf a(v,b);xIT(tu,COMP_Y,tempCoeff,a);
    std::fwrite(v,2,n,fp);
    std::copy_n(stash,n,m_tempCoeff);
  }
