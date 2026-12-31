#include "events25.hpp"
#include "stem25.hpp"
namespace stem25{
struct Law{
 int16_t w[2][64];int16_t slope,shift;
 int dot(int a,const Coordinates&c)const{
  int s=0;for(int i=0;i<56;i++)s+=c.z[i]*w[a][i];
  return (s+(1<<(shift-1)))>>shift;
 }
};
struct Test:Full{
 const Law*law=nullptr;unsigned mode=0;
 Coordinates c;bool tail=false;
 int level=0,step=0,first=0,contrast=0,firstStage=0,last=0;
 int query(const Event&e,const Side&s){
  int k=substage(e,s);
  tail=law&&k>=2;
  if(!tail){
   bool inferred=!hist.ongoing;int q=Full::query(e,s);
   if(k==1){c.fix(*this,e.u,q,s,inferred);first=amount;contrast=secondary;firstStage=stage;}
   return q;
  }
  j++;assert(hist.ongoing&&word.kind==1);
  if(k==2){level=law->dot(0,c);step=law->dot(1,c);}
  else level+=step;
  raw=e.u;role=t=e.role;word.id=e.c;word.group=e.role;hist.part=k;token=net.alias[e.c];
  int value=clamp(level+fix3::scaleof(e.u)*law->slope,-96*256,96*256);
  int rounded=(value+128)>>8;
  row=unit24::interval(e.u,rounded);
  int final=forecast11::project11(row,value-256*rounded);
  amount=mode&1?0:first;secondary=mode&2?0:contrast;
  stage=mode&4?firstStage:clamp((value-amount*64-256*filter.shift+128)>>8,-48,48);
  if(mode&32)stage=0;
  word.key[5]=e.extra.recency;
  return record=(mode&128)?e.u:final;
 }
 void commit(int y){
  if(!tail){Full::commit(y);return;}
  if(!y||hist.part==7){
   if(mode&8)feed=_mm256_add_epi16(same,_mm256_add_epi16(net.expand(word.in(5)),net.expand(17*64+pack(reg,hist.part))));
   else if(mode&16)feed=same;
  }
  if(!(mode&64))joined24::ArcCore<18>::commit(y);
  else hist.finish(row,y);
  filter.write(row,record,y,hist.ongoing);
  edge.push<0>(t,record,y);
 }
};
void run(string tag){
 ifstream in("path25/work/pool.i16",ios::binary|ios::ate);size_t sz=in.tellg();vector<Law>laws(sz/sizeof(Law));assert(sz==laws.size()*sizeof(Law));in.seekg(0);in.read((char*)laws.data(),sz);assert(in);
 vector<pair<int,int>> plan={{-1,0}};
 if(tag=="slim"){
  for(int i:{0,1,2,3,5,6,7,8,9,10,11,13,14,15,16,17,18,21,24,27})plan.push_back({i,8});
 }else if(tag=="tune"){
  for(int i:{6,14,21})for(int v:{0,1,2,3,4,8,11,12,16,35,64,128})plan.push_back({i,v});
 }else abort();
 auto list=files("select");vector<string>output(list.size());double begin=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Source d(m,"select");ostringstream text;text<<setprecision(17);
  for(auto [model,mode]:plan){
   Test v;v.init(d);v.mode=mode;v.law=model<0?nullptr:&laws[model];
   int f=0;Measure w;double main=0,term=0,early=0;int64_t n=0;
   auto h=d.visit(v,[&](auto&u,const Event&e,const Side&s,int t,int q,int y){
    if(f!=t){if(f)w.flush();f=t;}
    w.post(q,y,f==1,e.role==37);
    int k=substage(e,s);if(k<0)return;
    if(k<2)early+=price[q][y];else{main+=price[q][y];if(!y||k==7)term+=price[q][y];n++;}
   });w.flush();assert(h==w.digest&&v.j==d.x.n);
   text<<m.id<<','<<model<<','<<mode<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<n<<','<<main<<','<<term<<','<<early<<','<<h<<'\n';
  }
  output[i]=text.str();if(i%4==0)cerr<<tag<<" "<<m.id<<" "<<omp_get_wtime()-begin<<endl;
 }
 string out="i,model,mode,payload,cost,first,n,suffix,terminal,early,digest\n";for(auto&v:output)out+=v;
 store25(tag,out);
}
}
int main(int argc,char**argv){setup();for(int j=1;j<argc;j++)stem25::run(argv[j]);}
