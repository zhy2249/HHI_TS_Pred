  if(isLuma(compID) && tq7::ok(tu)){
    static FILE*fp=std::fopen("edges.bin","wb");if(!fp)std::abort();
    const int w=area.width,h=area.height;
    int hdr[]={tu.cs->slice->m_poc,area.x,area.y,w,h,numPredSigns,numel,int(first),int(CU::isIntra(*tu.cu)),int(tu.cu->qp)};
    std::fwrite(hdr,4,10,fp);
    for(const auto &pt:sprdPos){
      int pos=pt.y*w+pt.x;
      std::fwrite(&pos,4,1,fp);
    }
    for(int k=first;k<int(first)+numel;k++){
      bool top=k>=h/2;int a=top?2*(k-h/2):2*(h/2-1-k);
      const bool ok=top?area.y!=0:area.x!=0;
      const auto fx=[&](int x){return int(fwdLUT?(*fwdLUT)[std::clamp(x,0,1023)]:x);};
      int v[14]={predResiBorder[k],resiBorder[k]};
      for(int j=0;j<numPredSigns;j++)v[2+j]=scaledSignPredTemplate[j*borderSize+k];
      for(int j=0;j<2;++j){
        auto pr=predBuf.buf+(top?a+j:(a+j)*predBuf.stride);auto pb=recoBuf.buf+(top?a+j:(a+j)*recoBuf.stride);
        v[6+j*4+0]=ok?int(pb[top?-2*recoBuf.stride:-2]):defaultVal;
        v[6+j*4+1]=ok?int(pb[top?-recoBuf.stride:-1]):defaultVal;
        v[6+j*4+2]=fx(pr[0]);
        v[6+j*4+3]=fx(pr[top?predBuf.stride:1]);
      }
      std::fwrite(v,4,14,fp);
    }
  }
