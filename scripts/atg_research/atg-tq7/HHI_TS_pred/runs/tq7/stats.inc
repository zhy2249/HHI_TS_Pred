void TrQuant::tq7Observe(TransformUnit &tu,const CPelBuf &pred,const CPelBuf &res,const std::vector<Pel>*lut)
{
  if(!tq7::ok(tu)) return;
  const auto &b=tu.blocks[COMP_Y]; int h=b.height,w=b.width,n=w*h;
  const auto q=tu.getCoeffs(COMP_Y);
  const int t=tq7::unit(tu.cu->qp);
  static FILE*fp=std::fopen("fields.dat","wb");if(!fp)std::abort();
  const int m=8,nf=3*m;
  int32_t hdr[8]={tu.cs->slice->m_poc,b.x,b.y,w,h,t,int(tu.lastPos[COMP_Y]),nf};
  std::fwrite(hdr,4,8,fp);
  Pel z[1024],raw[1024],signals[m][1024]={},buf[1024];
  for(int y=0,i=0;y<h;y++)for(int x=0;x<w;x++,i++){
    const int p=int(pred.at(x,y));
    raw[i]=res.at(x,y);
    z[i]=raw[i]+(lut?(*lut)[std::clamp(p,0,1023)]:p);
  }
  std::fwrite(z,2,n,fp);std::fwrite(raw,2,n,fp);
  for(int y=0,i=0;y<h;++y)for(int x=0;x<w;++x,++i){
    const int nx[8]={-1,1,0,0,-1,1,-1,1},ny[8]={0,0,-1,1,-1,-1,1,1};
    for(int s=0;s<8;s++){
      const int u=x+nx[s],v=y+ny[s];
      if(u<0||v<0||u>=w||v>=h)continue;
      const int j=v*w+u,d=z[j]-z[i],a=raw[j]-raw[i];
      int r=s<4?0:3;
      signals[r][i]+=tq7::pulse(d,t);
      signals[r+1][i]+=tq7::pulse(d,3*t);
      signals[r+2][i]+=std::clamp(d,-6*t,6*t);
      if(s<4) {
        signals[6][i]+=tq7::pulse(a,2*t);
        signals[7][i]+=std::clamp(a,-6*t,6*t);
      }
    }
  }
  const bool secondary=TU::getNstIdx(tu,COMP_Y) && !TU::isNSPTAllowed(w,h);
  TCoeff saved[1024],orig[1024]; std::copy_n(m_tempCoeff,n,saved);
  for(int c=0;c<m;c++){
    for(int i=0;i<n;i++)buf[i]=signals[c][i]*4;
    std::fwrite(buf,2,n,fp);
    CoeffBuf a(m_tempCoeff,b);a.fill(0);
    xT(tu,COMP_Y,CPelBuf(buf,b),a,w,h);
    if(secondary)xFwdLfnst(tu,COMP_Y,m_tempCoeff);
    std::copy_n(m_tempCoeff,n,orig);
    for(int r=0;r<2;r++){
      for(int i=0;i<n;i++){
        const int x=std::abs(q.at(i%w,i/w));
        m_tempCoeff[i]=(r==0?x==1:x>1)?std::clamp<int>(orig[i],-32767,32767):0;
      }
      if(secondary)xInvLfnst(tu,COMP_Y);
      PelBuf response(buf,b);xIT(tu,COMP_Y,a,response);
      std::fwrite(buf,2,n,fp);
    }
  }
  std::copy_n(saved,n,m_tempCoeff);
}
