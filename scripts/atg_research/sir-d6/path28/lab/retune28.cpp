#include "cost28.hpp"
namespace quick28{
struct Learn {
 Net net{},m{},v{},grad[2]{};
 Workspace tmp[2];Gauge aux[2]{};
 int classes=0,dim=0,tied=0,observe=8;
 void init(string name){
  ifstream in("path28/work/"+name+".start",ios::binary);
  int hdr[4];in.read((char*)hdr,sizeof hdr);classes=hdr[0];dim=hdr[1];tied=hdr[2];observe=hdr[3];
  assert(in&&classes<=384&&(dim==8||dim==16));
  in.read((char*)group28,sizeof group28);
  in.read((char*)net.data(),sizeof(Params)*classes);
  assert(in&&in.peek()==EOF);for(auto k:group28)assert(k<classes);
 }
 void update(int time,float rate){
  int n=classes*120;
  if(tied){
   for(int j=0;j<2;j++)for(int i=0;i<classes;i++)for(int k=0;k<dim;k++){
    Params&r=grad[j][i];r.a[0][k]+=r.a[1][k];r.k[0][k]+=r.k[1][k];
   }
  }
  float*p=reinterpret_cast<float*>(net.data()),*a=(float*)m.data(),*b=(float*)v.data(),*u=(float*)grad[0].data(),*z=(float*)grad[1].data();
  float adjust=rate*sqrtf(1-powf(.99f,time))/(1-powf(.88f,time));
  for(int i=0;i<n;i++){
   auto q=i%120;
   if((q<112&&q%16>=dim)||q>=112+observe||(tied&&((q>=32&&q<48)||(q>=96&&q<112)))){u[i]=z[i]=0;continue;}
   float limit=q<16?1.35f:q<48?.99609375f:q<80?3.96875f:q<112?1.85f:1.35f;
   float bottom=q>=16&&q<48?0.f:-limit;
   float step=q<16?.33f:q<48?.50f:q<80?1.f:q<112?.42f:.36f;
   float g=std::clamp(u[i]+z[i],-80.f,80.f);
   u[i]=z[i]=0;
   a[i]=.88f*a[i]+.12f*g;b[i]=.99f*b[i]+.01f*g*g;
   p[i]=std::clamp(p[i]+step*adjust*a[i]/(sqrtf(b[i])+.0001f),bottom,limit);
  }
  if(tied)for(int i=0;i<classes;i++){
   memcpy(net[i].a[1],net[i].a[0],64);memcpy(net[i].k[1],net[i].k[0],64);
  }
 }
};
template<int drive>void run(const Samples&t,const Samples&d,int epochs,float real,string name){
 auto w=make_unique<Learn>();w->init(name);
 auto order=vector<int>(t.chunks.size());iota(order.begin(),order.end(),0);mt19937 gen(9287);
 int ticks=0,epoch=0;double start=omp_get_wtime();
 constexpr int mini=32;
 auto test=[&](int id){
  Gauge g;
  for(int j=0;j<d.chunks.size();j+=7)batch<drive,false>(w->net,w->grad[0],d.chunks[j],w->tmp[0],real,g);
  float peak=0;
  for(auto&q:w->net)for(int j=0;j<16;j++){assert(isfinite(q.r[j]));peak=max(peak,abs(q.r[j]));}
  cerr<<name<<" "<<id<<" "<<g.n<<" "<<g.ce/g.den*100<<" "<<g.dist/g.den*100<<" "<<peak<<" "<<omp_get_wtime()-start<<endl;
  p5::save5("path28/work/"+name+"_"+to_string(id)+".nn",w->net.data(),sizeof(Params)*w->classes);
 };
 test(0);
 for(int i=0;i<epochs;i++){
  shuffle(order.begin(),order.end(),gen);
  #pragma omp parallel num_threads(2)
  {
   int id=omp_get_thread_num();
   for(int j=0;j<order.size();j+=mini){
    for(int k=j+id;k<min(int(order.size()),j+mini);k+=2)batch<drive,true>(w->net,w->grad[id],t.chunks[order[k]],w->tmp[id],real,w->aux[id]);
    #pragma omp barrier
    #pragma omp single
    {
     float f=(float(i)+float(j)/order.size())/epochs;
     float lr=.0035f*(.05f+.95f*(.5f+.5f*cosf(M_PI*f)));
     w->update(++ticks,lr);
    }
   }
  }
  test(i+1);
 }
}
}
int main(int argc,char**argv){
 using namespace quick28;setup();Samples train,dev;train.load("train");dev.load("select");
 for(int k=1;k<argc;k++){
  run<1>(train,dev,5,.20f,argv[k]);
 }
}
