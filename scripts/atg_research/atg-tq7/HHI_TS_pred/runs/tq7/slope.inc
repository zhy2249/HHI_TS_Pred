  if(isLuma(compID) && tq7::ok(tu)){
    const auto &b=tu.blocks[COMP_Y];const auto q=tu.getCoeffs(COMP_Y);
    const int w=b.width,h=b.height,n=w*h;
    static FILE*fp=std::fopen("slope.bin","wb");
    static FILE*source=std::fopen("errors.bin","rb");
    if(!fp||!source)std::abort();
    static std::set<std::tuple<int,int,int,int,int>> seen;
    const int poc=tu.cs->slice->m_poc;
    if(seen.emplace(poc,b.x,b.y,w,h).second){
      const bool sqrt=TU::needsSqrt2Scale(tu,compID);
      const int qp=cQP.Qp(false)+1;
      const int scale=g_invQuantScales[sqrt?1:0][qp%6];
      const int tr=getTransformShift(10,b.size(),tu.cs->sps->getMaxLog2TrDynamicRange(ChannelType::LUMA))-(sqrt?1:0);
      const int sh=IQUANT_SHIFT+1-qp/6-tr;
      int hdr[]={poc,b.x,b.y,w,h,scale,sh,tr};
      std::fwrite(hdr,4,8,fp);
      TCoeff stash[1024],fwd[2][1024];
      Pel e[1024];std::copy_n(m_tempCoeff,n,stash);
      for(int j=0;j<2;j++){
        if(std::fread(e,2,n,source)!=size_t(n))std::abort();
        tempCoeff.fill(0);
        xT(tu,COMP_Y,CPelBuf(e,b),tempCoeff,w,h);
        if(TU::getNstIdx(tu,COMP_Y)&&!TU::isNSPTAllowed(w,h))xFwdLfnst(tu,COMP_Y,m_tempCoeff);
        std::copy_n(m_tempCoeff,n,fwd[j]);
      }
      std::copy_n(stash,n,m_tempCoeff);
      const auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)];
      int count=0;
      for(int i=0;i<n;i++)count+=q.at(i%w,i/w)!=0;
      std::fwrite(&count,4,1,fp);
      int state=0,prev=-1,cnt=0;
      for(int i=n-1;i>=0;i--){
        int a=scan[i].idx,l=q.at(a%w,a/w);
        if(l){
          int sg=l<0?-1:1;
          int out[]={a,i,std::abs(l)*2-(state&1),state,sg*stash[a],sg*fwd[0][a],sg*fwd[1][a],prev<0?0:prev-i,cnt,sg};
          std::fwrite(out,4,10,fp);cnt++;prev=i;
        }
        state=(g_stateTransTab[1]>>((state<<3)+((l&1)<<2)))&15;
      }
    }
  }
