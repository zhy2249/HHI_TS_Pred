from thirtyfour import *
def gen(save=True):
 d=(lab30/'flex30.hpp').read_text().replace('#include "key30.hpp"','#include "orbit34.hpp"')
 line='   key.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);'
 assert d.count(line)==1
 d=d.replace(line,line+'\n   orbit34::describe(key,t[2],t[3],t[4],t[5],t[8],t[12]);')
 d=d.replace('const string prefix="path30/work/";','const string prefix="path34/work/";')
 c=(lab30/'retrain30.cpp').read_text().replace('"flex30.hpp"','"train34.hpp"')
 c=c[:c.index('template<int kind,int news,int mask>void fit')]
 c+=r'''
struct Original{uint8_t a,b,c;};
using Backup=vector<vector<Original>>;
void prepare(Data&d,Backup&q){
 q.resize(d.samples.size());
 for(int i=0;i<d.samples.size();i++){
  q[i].reserve(d.samples[i].size());
  for(auto&v:d.samples[i])q[i].push_back({v.key.v[2],v.key.v[3],v.key.v[4]});
 }
}
void start(Data&data,const Backup&b,Learn&net,int mode){
 ifstream f("path30/work/G2r3m15e6.f32",ios::binary);f.read((char*)&net.m,sizeof(Matrix));assert(f&&f.peek()==EOF);
 int hist[2][64][64]{};
 for(int k=0;k<data.samples.size();k++){
  auto&seq=data.samples[k];
  for(int i=0;i<seq.size();i++){
   auto&key=seq[i].key;auto u=b[k][i];key.v[2]=u.a;key.v[3]=u.b;key.v[4]=u.c;orbit34::map(key,mode);
   if(key.v[0]<64)continue;
   hist[0][key.v[2]-64][u.a-64]++;hist[1][key.v[3]-64][u.b-64]++;
  }
 }
 if(mode==0||mode==8)return;
 auto old=net.m;
 for(int j=0;j<2;j++){
  int a=320+128*j;
  if((!j&&mode==5)||(j&&mode!=2&&mode!=3&&mode!=5))continue;
  for(int i=0;i<64;i++){
   int n=0;double sum[8]={};
   for(int k=0;k<64;k++)if(hist[j][i][k]){
    int cnt=hist[j][i][k];n+=cnt;
    for(int m=0;m<8;m++)sum[m]+=double(cnt)*old.z[a+k].x[m];
   }
   for(int m=0;m<8;m++)net.m.z[a+i].x[m]=sum[m]/max(n,1);
  }
 }
}
template<int mask>void fit(Data&data,const Backup&b,int mode){
 auto net=make_unique<Learn>();start(data,b,*net,mode);
 string label="R"+to_string(mode);
 double t0=omp_get_wtime();
 for(int j0=0;j0<2;j0++){
  memset(net->g,0,sizeof net->g);net->avg={};net->power={};
  int epochs=4;
  vector<int>order(data.tiles.size());iota(order.begin(),order.end(),0);mt19937 rng(30712);int tick=0;
  for(int i=0;i<epochs;i++){
   shuffle(order.begin(),order.end(),rng);
   constexpr int mini=32;
   #pragma omp parallel num_threads(2)
   {
    int id=omp_get_thread_num();assert(omp_get_num_threads()==2);
    for(int j=0;j<order.size();j+=mini){
     for(int k=j+id;k<min(int(order.size()),j+mini);k+=2)work<2,3,mask>(data.tiles[order[k]],j0?net->q:net->m,net->g[id],net->temp[id],.20f);
     #pragma omp barrier
     #pragma omp single
     {
      float progress=(i+float(j)/order.size())/epochs;
      float lr=(j0?.00125f:.0032f)*(.525f+.475f*cosf(M_PI*progress));
      net->update(++tick,lr,2);if(j0)net->pack(8);
     }
    }
   }
  }
  net->pack(8);
  p5::save5(prefix+label+"p"+to_string(j0)+".f32",&net->q,sizeof net->q);
  cerr<<label<<" "<<j0<<" "<<omp_get_wtime()-t0<<endl;
 }
}
}
int main(int argc,char**argv){
 using namespace delta30;
 setup();pull29::load();delta30::Data data;data.init();Backup b;prepare(data,b);
 for(int j=1;j<argc;j++){int v=stoi(argv[j]);assert(v>=0&&v<=8);if(v==8)fit<31>(data,b,v);else fit<15>(data,b,v);}
}
'''
 for k,v in [('train34.hpp',d),('retrain34.cpp',c)]:
  if save:put(lab34/k,v)
  assert (lab34/k).read_text()==v
if __name__=='__main__':gen()
