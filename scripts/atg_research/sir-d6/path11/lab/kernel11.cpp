#include "mom11.hpp"
using namespace fit11;
namespace r11{
constexpr int L=56,NK=5;
using V=float[L];
struct View {
 V a{};
 void read(Flat9<false,false>&p,const Event&e,int q){
  Phi11 t;t.read(p,e,q);
  for(int j=0;j<L;j++)a[j]=clamp(t.f[j],-3.f,3.f);
 }
};
struct Fit {
 double score[L]{},curv[L][L]{};
 double n=0,windows=0;
};
struct alignas(64) Partial {
 float score[L]{},curv[L][L]{};int n=0;
 void flush(Fit&z){
  if(!n)return;
  z.n+=n;z.windows++;
  for(int i=0;i<L;i++){
   z.score[i]+=score[i];score[i]=0;
   for(int j=0;j<=i;j++){z.curv[i][j]+=curv[i][j];curv[i][j]=0;}
  }
  n=0;
 }
 void add(const View&f,float*p,float dec,float g,float h,Fit&z){
  alignas(64) V v;
  float u=1.f-dec;
  #pragma omp simd
  for(int j=0;j<L;j++){
   v[j]=f.a[j]*p[j];p[j]=u*p[j]+f.a[j]*g;
   score[j]+=v[j]*g;
  }
  for(int k=0;k<L;k++){
   float t=h*v[k];
   #pragma omp simd
   for(int j=0;j<=k;j++)curv[k][j]+=t*v[j];
  }
  if(++n==2048)flush(z);
 }
};
struct Cal {
 alignas(64)V hist[NK][49]{};
 Partial b[NK][49];Fit d[NK][49];
 void add(const View&u,int t,int q,int y){
  float p=prob4(q),g=y-p,h=p*(1-p);
  for(int h0=0;h0<NK;h0++)b[h0][t].add(u,hist[h0][t],ldexpf(1.f,-(3+3*h0)),g,h,d[h0][t]);
 }
 void flush(string file){
  for(int j=0;j<NK;j++)for(int t=0;t<49;t++)b[j][t].flush(d[j][t]);
  p5::save5(file,d,sizeof d);
 }
};
void produce(const Meta&m,string&txt){
 auto a=make_unique<Cal>();
 auto nodes=node5::readnode(node5::nnfile(m.id));Flat9<false,false> p;p.boot(".");
 int f=0;size_t ptr=0;long c=0;
 load11(m,[&](const Event&e,const Side&b,const Stamp11&q,int tag,int y,size_t i){
  if(b.flag&32){p.reset();f++;memset(a->hist,0,sizeof a->hist);}
  if(ptr<nodes.size()&&nodes[ptr].at==i)p.begin(nodes[ptr++]);
  int r=p.query(e,b);assert(r==q.row&&tag==p.t);
  if(!p.word.pass()){
   View v;v.read(p,e,r);a->add(v,tag,r,y);c++;
  }
  p.commit(y);
 });
 assert(m.frames==f&&ptr==nodes.size());a->flush("path11/work/"+to_string(m.id)+".fit");
 txt=to_string(m.id)+","+to_string(c)+"\n";
}
}
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);vector<string>s(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto fn="path11/work/"+to_string(list[i].id)+".fit";
  struct stat sb;
  if(stat(fn.c_str(),&sb)||sb.st_size!=long(sizeof(r11::Fit)*49*r11::NK))r11::produce(list[i],s[i]);
  else{
   auto v=get7<r11::Fit>(fn,49*r11::NK);int n=0;for(int j=0;j<49;j++)n+=int(v[j].n);
   s[i]=to_string(list[i].id)+","+to_string(n)+"\n";
  }
  if(i%5==0)cerr<<i<<' '<<omp_get_wtime()<<endl;
 }
 string b="i,active\n";for(auto&v:s)b+=v;
 p5::save5("path11/tables/filter_"+part+".csv",b.data(),b.size());
}
