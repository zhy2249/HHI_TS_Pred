  if(isLuma(compID) && tq7::ok(tu)){
    const auto &b=tu.blocks[COMP_Y];const auto q=tu.getCoeffs(COMP_Y);
    const int w=b.width,h=b.height,n=w*h;
    static FILE*fp=std::fopen("out.bin","wb");
    static FILE*source=std::fopen("steps.dat","rb");
    if(!fp||!source)std::abort();
    static std::set<std::tuple<int,int,int,int,int>> seen;
    const int poc=tu.cs->slice->m_poc;
    if(seen.emplace(poc,b.x,b.y,w,h).second){
      static int count=0;
      if(!count && std::fread(&count,4,1,source)!=1)std::abort();
      const int hdr[]={poc,b.x,b.y,w,h,count};std::fwrite(hdr,4,6,fp);
      const auto*scan=g_scanOrder[SCAN_GROUPED_4x4][CoeffScanType::DIAG][gp_sizeIdxInfo->idxFrom(b.width)][gp_sizeIdxInfo->idxFrom(b.height)];
      TCoeff stash[1024];std::copy_n(m_tempCoeff,n,stash);
      std::vector<int16_t> diff(n*count);
      for(int i=n-1;i>=0;i--){
        const int a=scan[i].idx,l=q.at(a%w,a/w);
        if(l && int(std::fread(&diff[a*count],2,count,source))!=count)std::abort();
      }
      for(int j=-1;j<count;j++){
        for(int i=0;i<n;i++)m_tempCoeff[i]=std::clamp<int>(stash[i]+(j<0?0:diff[count*i+j]),-32768,32767);
        if(TU::getNstIdx(tu,compID))xInvLfnst(tu,compID);
        Pel out[1024];PelBuf a(out,b);xIT(tu,compID,tempCoeff,a);
        std::fwrite(out,2,n,fp);
      }
      std::copy_n(stash,n,m_tempCoeff);
    }
  }
