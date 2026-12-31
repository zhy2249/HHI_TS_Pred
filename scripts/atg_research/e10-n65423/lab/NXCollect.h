struct Obs {
 uint16_t c,raw;
 uint8_t y,g,k,active,x[D];
};
static_assert(sizeof(Obs)==70);
struct Sink {
 FILE* files[7]{};
 bool sampled=false;
 unsigned counts[7][4]{},seeds[7][4]{};
 Obs *points[7][4]{};
 static constexpr unsigned budget=4096;
 Sink(){
  if(auto f=std::fopen("reservoir.flag","r")){sampled=true;std::fclose(f);}
  for(int g=2;g<=6;g++){
   char name[]="n0.dat";name[1]=char('0'+g);
   files[g]=std::fopen(name,"wb");if(!files[g])std::abort();
   for(int i=0;i<4;i++)seeds[g][i]=0x2ad033u+73u*g+859u*i;
  }
 }
 void add(const Obs&r){
  auto g=r.g,k=r.k;
  unsigned n=counts[g][k]++;
  if(!sampled){
   if(std::fwrite(&r,sizeof r,1,files[g])!=1)std::abort();
   return;
  }
  Obs*&p=points[g][k];
  if(!n)p=new Obs[budget];
  if(n>=budget){
   auto &s=seeds[g][k];s^=s<<13;s^=s>>17;s^=s<<5;
   n=unsigned((uint64_t(s)*(n+1))>>32);
  }
  if(n<budget)p[n]=r;
 }
 ~Sink(){
  auto csv=std::fopen("population.csv","w");if(!csv)std::abort();
  std::fprintf(csv,"task,kind,n,kept\n");
  for(int g=2;g<=6;g++){
   for(int i=0;i<4;i++){
    unsigned a=counts[g][i],k=sampled?std::min(a,budget):a;
    if(sampled&&k&&std::fwrite(points[g][i],sizeof(Obs),k,files[g])!=k)std::abort();
    std::fprintf(csv,"%d,%d,%u,%u\n",g,i,a,k);
    delete[] points[g][i];
   }
   if(std::fclose(files[g]))std::abort();
  }
  std::fclose(csv);
 }
};
inline void record(Input &v,unsigned c,unsigned r,unsigned y){
 static Sink sink;
 Obs rec{uint16_t(c),uint16_t(r),uint8_t(y),uint8_t(v.family),uint8_t(v.kind),uint8_t(v.available),{}};
 std::memcpy(rec.x,v.x,D);sink.add(rec);
}
