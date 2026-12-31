#pragma once
// Conditional survival of the quantized magnitude. Each test is at its own risk set.
namespace alive {
struct Entry {
  uint16_t k[6]{},q=0,r=0,y=0;
  void address(const uint16_t* x,unsigned g){
    unsigned h=x[56],a=x[121],b=x[122],e=a-b,s=x[14],cb=x[47]>1,mode=s*2+cb;
    unsigned phase=h<3?h:3,band=std::min(7u,unsigned(x[66])>>1);
    unsigned radial=std::min(7u,unsigned(x[68])>>3);
    unsigned high=std::min(7u,(e+1)>>1),mass=std::min(7u,(a+1)>>1);
    unsigned ex=std::min(7u,e),fill=std::min(5u,b);
    // 0. Test depth conditional on the existing, merged tail model.
    k[0]=((h*4+mode)*4+(r>>7))*4+std::min(3u,high>>1);
    // 1. Recover clipped occupation and excess separately.
    k[1]=((phase*4+mode)*6+fill)*8+(g==12?mass:high);
    // 2. How far inside the already-signalled support are we?
    k[2]=((phase*4+mode)*8+band)*8+radial;
    // 3. Orientation of the frequency within transform dimensions.
    k[3]=((phase*2+cb)*8+std::min(7u,unsigned(x[71])>>3))*8+std::min(7u,unsigned(x[72])>>3);
    // 4. Absolute high-frequency scale and DQ phase.
    k[4]=((phase*4+mode)*8+std::min(7u,unsigned(x[60]>1?bucket(x[60]-1):0)))*4+(x[57]&3);
    // 5. Residual geometry of a run relative to the coefficient group boundary.
    k[5]=((phase*4+mode)*4+std::min(3u,unsigned((x[54]-1)>>2)))*8+std::min(7u,unsigned(x[55]-1));
    (void)ex;
  }
};
static constexpr int lists=6,cells=1024;
struct Learned{
 int8_t tab[lists][cells]{};
 int step(const Entry&x,int n)const{
    int u=0;for(int j=0;j<n;j++)u+=tab[j][x.k[j]];
    return (u+(u<0?-4:4))/8;
 }
};
static Learned at[2][2][3];
inline void learn(const string&root,unsigned g){
 std::vector<Entry> data;
 for(auto &v:split(root,"fit,transfer")){
    auto file=root+"/rich/"+v.key+"/"+to_string(g)+".u16";
    if(!fs::file_size(file))continue;
    auto records=take<std::array<uint16_t,237>>(file);
    for(auto &x:records){
      Entry z;
      z.r=x[1];z.q=g==12&&x[14]?x[1]:x[2];z.y=x[236];
      z.address(x.data(),g);
      for(auto k:z.k)verify(k<cells,"overflow");
      data.push_back(z);
    }
 }
 std::ofstream log(root+"/survival"+to_string(g)+".csv");
 log<<"group,anchor,maps,index,nonzero,memory,events\n";
 for(int type=0;type<2;type++){
   // Anchor 1 uses the original row without the CP3 residual model.
   for(int budget=0;budget<3;budget++){
     const int num=budget==0?1:budget==1?2:6;
     auto &model=at[g-12][type][budget];
     std::vector<int> score(data.size());
     const double factor=16/std::log(2.)*8.;
     for(int it=0;it<4;it++)for(int j=0;j<num;j++){
       double grad[cells]{},hess[cells]{};
       for(unsigned i=0;i<data.size();i++){
          auto &u=data[i];unsigned q=type?u.r:u.q;
          unsigned slot=u.k[j];
          const double ratio=std::exp(-score[i]/factor);
          const double p=(q+.5)/((q+.5)+(511.5-q)*ratio);
          grad[slot]+=u.y-p;hess[slot]+=p*(1-p);
       }
       int change[cells]{};
       for(int k=0;k<cells;k++){
          auto &q=model.tab[j][k];
          const double prior=j==0?24.:48.;
          int update=int(std::round((grad[k]*factor-prior*q)/(hess[k]+prior)));
          change[k]=std::clamp(int(q)+update,-124,124)-q;q+=change[k];
       }
       for(unsigned i=0;i<data.size();i++)score[i]+=change[data[i].k[j]];
     }
     for(int j=0;j<num;j++){
        int end=0,nz=0;
        for(int k=0;k<cells;k++)if(model.tab[j][k]){end=k+1;nz++;}
        log<<g<<','<<type<<','<<num<<','<<j<<','<<nz<<','<<end<<','<<data.size()<<'\n';
     }
   }
 }
 std::cout<<"trained "<<g<<' '<<data.size()<<std::endl;
}
inline void init(const string&root){
  const string file=root+"/survival7.bin";
  if(fs::exists(file)&&fs::file_size(file)==sizeof(at)){
    ifstream in(file,ios::binary);in.read(reinterpret_cast<char*>(at),sizeof(at));verify(in.good(),"coefficient tables");return;
  }
  #pragma omp parallel for schedule(static)
  for(int g=12;g<=13;g++)learn(root,g);
  ofstream out(file+".part",ios::binary);out.write(reinterpret_cast<char*>(at),sizeof(at));out.close();
  fs::rename(file+".part",file);
}
inline unsigned read(const Entry&z,int g,int type,int budget){
  auto q=type?z.r:z.q;
  const int step=at[g-12][type][budget].step(z,budget==0?1:budget==1?2:6);
  return step?row(q,step):q;
}
}
