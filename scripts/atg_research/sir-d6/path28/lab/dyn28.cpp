#include "dynamic28.hpp"
namespace quick28{
struct Learn {
 Net net{},m{},v{},grad[2]{};
 Workspace tmp[2];Gauge aux[2]{};
 void init(){
  ifstream wt("path28/work/heads.i16",ios::binary);wt.seekg(28*384*32*2);
  ifstream st("path28/work/evolution.i16",ios::binary);st.seekg(3*384*2*sizeof(Trans));
  for(auto&d:net){
   int16_t rw[32];wt.read((char*)rw,sizeof rw);
   for(int j=0;j<16;j++)d.r[j]=rw[j]*(M_LN2/64.);
   for(int j=0;j<8;j++)d.obs[j]=rw[j+16]*(M_LN2/64.);
   for(int y=0;y<2;y++){
    Trans t;st.read((char*)&t,sizeof t);
    for(int j=0;j<16;j++){d.a[y][j]=t.a[0][j]/256.f;d.b[y][j]=t.a[1][j]/512.f;}
   }
  }
  assert(wt&&st);
 }
 void update(int time,float rate){
  static const int n=384*120;
  float*p=reinterpret_cast<float*>(net.data()),*a=(float*)m.data(),*b=(float*)v.data(),*u=(float*)grad[0].data(),*z=(float*)grad[1].data();
  float adjust=rate*sqrtf(1-powf(.99f,time))/(1-powf(.88f,time));
  for(int i=0;i<n;i++){
   auto q=i%120;
   float limit=q<16?1.35f:q<48?.99609375f:q<80?3.96875f:q<112?1.85f:1.35f;
   float bottom=q>=16&&q<48?0.f:-limit;
   float step=q<16?.33f:q<48?.50f:q<80?1.f:q<112?.42f:.36f;
   float g=std::clamp(u[i]+z[i],-80.f,80.f);
   u[i]=z[i]=0;
   a[i]=.88f*a[i]+.12f*g;b[i]=.99f*b[i]+.01f*g*g;
   p[i]=std::clamp(p[i]+step*adjust*a[i]/(sqrtf(b[i])+.0001f),bottom,limit);
  }
 }
};
template<int drive>void run(const Samples&t,const Samples&d,int epochs,float real,string name){
 auto w=make_unique<Learn>();w->init();
 auto order=vector<int>(t.chunks.size());iota(order.begin(),order.end(),0);mt19937 gen(9287);
 int ticks=0,epoch=0;double start=omp_get_wtime();
 constexpr int mini=32;
 auto test=[&](int id){
  Gauge g;
  for(int j=0;j<d.chunks.size();j+=7)batch<drive,false>(w->net,w->grad[0],d.chunks[j],w->tmp[0],real,g);
  float peak=0;
  for(auto&q:w->net)for(int j=0;j<16;j++){assert(isfinite(q.r[j]));peak=max(peak,abs(q.r[j]));}
  cerr<<name<<" "<<id<<" "<<g.n<<" "<<g.ce/g.den*100<<" "<<g.dist/g.den*100<<" "<<peak<<" "<<omp_get_wtime()-start<<endl;
  p5::save5("path28/work/"+name+"_"+to_string(id)+".nn",w->net.data(),sizeof(Net));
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
     float lr=.0040f*(.05f+.95f*(.5f+.5f*cosf(M_PI*f)));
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
  int t=stoi(argv[k]);
  switch(t){
   case 0:run<0>(train,dev,4,.20,"plain");break;
   case 1:run<1>(train,dev,4,.20,"power");break;
   case 2:run<2>(train,dev,4,.20,"base");break;
   case 3:run<3>(train,dev,4,.20,"mix");break;
   case 4:run<4>(train,dev,4,.20,"quality");break;
   case 5:run<0>(train,dev,4,.05,"teacher");break;
  }
 }
}
