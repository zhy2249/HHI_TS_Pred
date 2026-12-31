#include "dual_int.hpp"
#include "view9.hpp"
using namespace future9;
struct Row{
 int16_t v[16],x[16];int16_t id;
 int8_t y;uint8_t t;
 uint16_t q;bool moving=true;
 inline void set(Device&p,int r,int truth){
  auto&a=p.word;auto&net=p.net;
  auto d=net.expand(baseRead+a.id);
  for(int k=1;k<(p.branch==7?3:4);k++)d=_mm256_add_epi16(d,net.expand(baseRead+a.out(k)));
  if(a.kind)d=_mm256_add_epi16(d,p.projected);
  _mm256_storeu_si256((__m256i*)v,d);q=r;y=truth;t=2*a.group+y;
  if(p.branch==3||p.branch==4||p.branch==6||p.branch==7){
   int z=clamp(fix3::scaleof(a.r)-fix3::scaleof(p.raw_input),-16,16);
   for(int j=0;j<16;j++){
    int f=net.move[2*a.group][j],s=net.move[2*a.group+1][j];
    int mix=p.branch>=5?2*net.move[96+a.group][j]:p.branch==4?s-f:-f-s;
    int a0=23*mix*z+256;v[j]+=a0>=0?a0/512:-((-a0+511)/512);
   }
  }
  id=a.kind==1&&y&&p.hist.part<7?-1:code6(a.id,y);
  if(id<0)return;
  int drive=p.value9(y);moving=abs(drive)<128&&abs(p.stage)<48;
  auto bank=keyRow(4,a,y);alignas(32)int16_t B[16];_mm256_store_si256((__m256i*)B,p.feed);
  for(int j=0;j<16;j++){
   int u=fix3::roundi(clamp(int(B[j]),-6000,6000)*(int(nibble(net.code,bank*16+j))-5),2);
   x[j]=p.state.h[j]+u-fix3::roundi(drive*net.move[t][j],3);
  }
 }
};
struct Moment{
 Cost gram[2][Keep][16]{};
 uint64_t events=0,total=0,moving=0;
 double maxEntry=0;
 void reverse(const vector<Row>&v,const edge7::DualNet&net){
  double Q[16][16]{},bare[16]{};
  for(int n=int(v.size())-1;n>=0;n--){
   auto&u=v[n];events++;
   double p=prob4(u.q),w=p*(1-p);
   double a[16],c[16],d[16],z[16],g=0;
   for(int j=0;j<16;j++)d[j]=future9::unit*u.v[j];
   if(u.id>=0){
    total++;moving+=u.moving;
    for(int k=0;k<16;k++){
     double x=u.x[k]/256.;
     gram[0][u.id][k].push(bare[k],x,0.);
     gram[1][u.id][k].push(Q[k][k],x,0.);
     a[k]=View::gate(net,u.id,k)/256.;
     c[k]=u.moving?((1.-a[k])*net.move[u.t][k])/32.:0.;
     bare[k]*=a[k]*a[k];maxEntry=max(maxEntry,Q[k][k]);
    }
    for(int i=0;i<16;i++){
     double x=0;
     #pragma omp simd reduction(+:x)
     for(int j=0;j<16;j++)x+=Q[i][j]*c[j];
     g+=x*c[i];z[i]=a[i]*x;
    }
    for(int i=0;i<16;i++){
     double tr=z[i]+d[i]*(w+g);
     #pragma omp simd
     for(int j=0;j<16;j++)Q[i][j]=a[i]*a[j]*Q[i][j]+d[i]*z[j]+d[j]*tr;
    }
   }else{
    for(int i=0;i<16;i++)
     for(int j=0;j<16;j++)Q[i][j]+=d[i]*w*d[j];
   }
   for(int i=0;i<16;i++)bare[i]+=w*d[i]*d[i];
  }
 }
};
int main(int argc,char**argv){
 setup();assert(argc==3);int which=stoi(argv[1]);string name=argv[2];
 auto a=files("train");auto bank=make_unique<Moment[]>(2);
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int c=0;c<2;c++){
  Device p;p.boot(".","path9/work/"+name+".int",which,128);vector<Row>v;
  for(size_t j=c;j<a.size();j+=2){
   auto&m=a[j];Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));size_t k=0;
   for(size_t i=0;i<x.n;i++){
    if(s[i].flag&32){bank[c].reverse(v,p.net);v.clear();p.reset();}
    if(k<nodes.size()&&nodes[k].at==i)p.begin(nodes[k++]);
    auto e=x[i];int y=e.y;e.y^=1;int r=p.query(e,s[i]);
    if(!p.word.pass()){v.emplace_back();v.back().set(p,r,y);}
    p.commit(y);
   }
   bank[c].reverse(v,p.net);v.clear();assert(k==nodes.size());
   if(j%12==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 for(int t=0;t<2;t++){
  auto&b=bank[t];
  cout<<b.events<<' '<<b.total<<' '<<b.moving<<' '<<b.maxEntry<<endl;
  p5::save5("path9/work/"+name+to_string(t)+".gram",b.gram,sizeof b.gram);
 }
}
