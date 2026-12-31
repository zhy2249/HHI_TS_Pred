namespace {
struct CaptureNJ3 {
  FILE* files[7]{};
  int len[7]{0,0,61,45,72,57,142};
  static constexpr unsigned cap[7][4]={{},{},{14000,14000,14000,0},{12000,18000,6000,0},{22000,22000,8000,0},{32000,16000,12000,12000},{14000,14000,14000,0}};
  unsigned count[7][4]{},rng[7][4]{};
  uint8_t *store[7][4]{};
  bool sample=false;
  CaptureNJ3(){
    if(auto*f=std::fopen("training.seed","rd")) {
      sample=true;
      unsigned seed=0;
      if(std::fscanf(f,"%u",&seed)!=1)std::abort();
      std::fclose(f);
      for(int i=2;i<7;i++)for(int j=0;j<4;j++)rng[i][j]=241027+seed+i*1237+j*247;
    }
    for(int i=2;i<7;i++){
      char name[]="g0.dat";name[1]=char(i+48);
      files[i]=std::fopen(name,"wb");if(!files[i])std::abort();
    }
  }
  void put(int f,unsigned t,unsigned c,unsigned raw,unsigned y,unsigned orig,unsigned flags,const uint8_t*addr){
    const unsigned rowlen=len[f]+8,n=cap[f][t];
    if(!n)std::abort();
    unsigned j=count[f][t]++;
    uint8_t buf[168];uint8_t* row=buf;
    if(sample){
      if(!store[f][t])store[f][t]=new uint8_t[rowlen*n];
      if(j>=n){
        auto&x=rng[f][t];x^=x<<13;x^=x>>17;x^=x<<5;
        j=unsigned((uint64_t(x)*(j+1))>>32);if(j>=n)return;
      }
      row=store[f][t]+j*rowlen;
    }
    const uint16_t b[3]={uint16_t(c+2048*y),uint16_t(raw),uint16_t(orig)};
    std::memcpy(row,b,6);row[6]=uint8_t(t);row[7]=uint8_t(flags);std::memcpy(row+8,addr,len[f]);
    if(!sample&&std::fwrite(row,1,rowlen,files[f])!=rowlen)std::abort();
  }
  ~CaptureNJ3(){
    auto*f=std::fopen("n.csv","w");std::fprintf(f,"f,t,count,kept\n");
    for(int i=2;i<7;i++){
      for(int j=0;j<4;j++){
        unsigned a=count[i][j],n=sample?std::min(a,cap[i][j]):a;
        if(sample&&n&&std::fwrite(store[i][j],len[i]+8,n,files[i])!=n)std::abort();
        delete[]store[i][j];
        std::fprintf(f,"%d,%d,%u,%u\n",i,j,a,n);
      }
      if(std::fclose(files[i]))std::abort();
    }
    std::fclose(f);
  }
};
}
