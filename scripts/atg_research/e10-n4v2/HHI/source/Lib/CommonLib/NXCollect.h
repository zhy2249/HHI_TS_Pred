struct Obs{
 uint16_t c,r;uint8_t y,k,x[D];
};
static_assert(sizeof(Obs)==168);
struct Recorder{
 static constexpr unsigned capacity=8192;
 bool fit=false;unsigned pop[3]{},seed[3]={1175287,1340987,856410};
 Obs samples[3][capacity]{};
 FILE*f;
 Recorder(){
  if(auto*flag=std::fopen("fit","r")){fit=true;std::fclose(flag);}
  f=std::fopen("n4.dat","wb");if(!f)std::abort();
 }
 void dump(const Obs&v){if(std::fwrite(&v,sizeof v,1,f)!=1)std::abort();}
 void add(const Obs&v){
  unsigned k=v.k,n=pop[k]++;
  if(!fit){dump(v);return;}
  if(n>=capacity){auto&s=seed[k];s^=s<<13;s^=s>>17;s^=s<<5;
   n=unsigned(uint64_t(s)*(n+1)>>32);}
  if(n<capacity)samples[k][n]=v;
 }
 ~Recorder(){
  FILE*q=std::fopen("counts.csv","w");if(!q)std::abort();
  std::fprintf(q,"kind,events,kept\n");
  for(unsigned k=0;k<3;k++){
   const unsigned n=fit?std::min(capacity,pop[k]):pop[k];
   if(fit)for(unsigned i=0;i<n;i++)dump(samples[k][i]);
   std::fprintf(q,"%u,%u,%u\n",k,pop[k],n);
  }
  if(std::fclose(q)||std::fclose(f))std::abort();
 }
};
static void record(const Input&v,unsigned c,unsigned raw,unsigned y){
 static Recorder sink;
 Obs a{uint16_t(c),uint16_t(raw),uint8_t(y),uint8_t(v.kind),{}};
 std::memcpy(a.x,v.x,D);
 if(v.kind==0)std::memset(a.x+C,0,32);
 sink.add(a);
}
