#include "mix11.hpp"
using namespace mix11;
using Vector11=Template11<F11>;
constexpr int total=4*F11;
struct Cold{
 double g[total]{},M[total][total]{},loss=0,n=0;
};
struct Hot{
 int n=0,last=0;float h[2][F11]{},g[total]{},M[total][total]{};
 void flush(Cold&z){
  z.n+=n;
  for(int i=0;i<total;i++){
   z.g[i]+=g[i];g[i]=0;
   for(int j=0;j<=i;j++){z.M[i][j]+=M[i][j];M[i][j]=0;}
  }
  n=0;
 }
 void push(const Vector11&f,int q,int y,Cold&z){
  float p=prob4(q),s=y-p,a=p*(1-p);
  alignas(64)float w[total];
  for(int j=0;j<2;j++){
   float d=j?1.f/4096:1.f/64;
   for(int k=0;k<F11;k++){float m=h[j][k];w[2*j*F11+k]=m*f.f[k];w[2*j*F11+k+F11]=m*f.f[k^16];h[j][k]=(1.f-d)*m+s*f.f[k];}
  }
  for(int i=0;i<total;i++){
   g[i]+=s*w[i];
   float b=a*w[i];
   #pragma omp simd
   for(int j=0;j<=i;j++)M[i][j]+=b*w[j];
  }
  if(++n>=2048)flush(z);
 }
};
struct Sampler{
 Cold sums[T11];Hot channels[T11];int frame=0;
 void reset(){frame++;}
 void add(int t,const Event&,int y,int q,int base,const Vector11&f){
  auto&c=channels[t];auto&z=sums[t];if(c.last!=frame){memset(c.h,0,sizeof c.h);c.last=frame;}
  z.loss+=price[q][y]-price[base][y];c.push(f,q,y,z);
 }
};
int main(int argc,char**argv){
 setup();assert(argc>=3);string part=argv[1];assert(part=="train"||part=="select");auto list=files(part);
 for(int arg=2;arg<argc;arg++){
  int key=stoi(argv[arg]);double tm=omp_get_wtime();
  #pragma omp parallel for num_threads(2) schedule(dynamic)
  for(int j=0;j<int(list.size());j++){
   auto&m=list[j];auto s=make_unique<Sampler>();Flat9<false,false> p;p.boot(".");
   string name="path11/work/"+to_string(m.id)+"_"+to_string(key)+".cross";
   struct stat sb;if(stat(name.c_str(),&sb)==0 &&size_t(sb.st_size)==sizeof s->sums)continue;
   run11(p,m,key,*s);
   for(int k=0;k<T11;k++)s->channels[k].flush(s->sums[k]);
   p5::save5(name,s->sums,sizeof s->sums);
   if(j%10==0)cerr<<part<<' '<<key<<' '<<j<<' '<<omp_get_wtime()-tm<<'\n';
  }
  cerr<<part<<' '<<key<<" done "<<omp_get_wtime()-tm<<'\n';
 }
}
