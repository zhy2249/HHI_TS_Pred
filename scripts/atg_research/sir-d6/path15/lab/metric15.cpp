#include "prism13.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
using Full15=prism13::Compact;
static constexpr double L15=M_LN2/262144.;
struct Row15{
 int16_t d[16],x[16],anchor[16],status,motion;
 uint16_t q,id,a[16];
 uint8_t k[16],group,y;
 bool active;
 void set(Full15&p,int r,int t){
  auto&f=p.word;auto&net=p.net;
  id=f.id;group=f.group;y=t;q=r;
  auto v=net.expand(baseRead+id);for(int j=1;j<4;j++)v=_mm256_add_epi16(v,net.expand(baseRead+f.out(j)));
  if(f.kind)v=_mm256_add_epi16(v,p.projected);
  int z=clamp(p.correction,-16,16);
  auto w=_mm256_cvtepi8_epi16(_mm_loadu_si128((const __m128i*)net.move[96+f.group]));
  v=_mm256_add_epi16(v,_mm256_mulhrs_epi16(_mm256_mullo_epi16(w,_mm256_set1_epi16(z)),_mm256_set1_epi16(2944)));
  _mm256_storeu_si256((__m256i*)d,v);
  _mm256_storeu_si256((__m256i*)x,p.xx);
  for(int i=0;i<12;i++)a[i]=f.in(i);
  for(int i=0;i<4;i++)a[12+i]=baseRead+f.out(i);
  active=abs(p.stage)<48;status=f.kind==1&&t&&p.hist.part<7?-1:code6(id,t);
  if(status<0)return;
  assert(status<Keep&&(!discard(id)||t==0));
  int m=keyRow(4,f,t),drive=p.value9(t);
  motion=abs(drive)<128&&active;
  alignas(32)int16_t b[16];_mm256_store_si256((__m256i*)b,p.feed);
  for(int j=0;j<16;j++){
   int mult=int(nibble(net.code,m*16+j))-5;
   k[j]=uint8_t((abs(int(b[j]))<6000?mult:0)+5);
   int c=fix3::roundi(clamp(int(b[j]),-6000,6000)*mult,2);
   int u=fix3::roundi(drive*net.move[2*f.group+y][j],3);
   int v=p.state.h[j]+c-u;
   assert(v>=-32768&&v<32768);
   anchor[j]=int16_t(v);
  }
 }
};
constexpr int C=16,D=80;
struct Mass15{
 double M[Events][D][D]{};
 double V[baseWrite][C][C]{};
 uint64_t n=0,paths=0,touched=0,sampled=0,dropped=0,ids[Events][3]{};
 void reverse(const vector<Row15>&seq,const PackedWeights<false,false>&net){
  alignas(32)double O[C][C]{};
  for(int h=int(seq.size())-1;h>=0;--h){
   auto&u=seq[h];int t=u.id;
   double d[C],c[C]{},a[C],v[C],oc[C]{},b[C]{},X[C],m[C]{};
   bool end=u.status>=0;
   double p=prob4(u.q),w=p*(1-p);
   n++;paths+=end;ids[t][0]++;dropped+=!u.active;
   // Always propagate the future. Subsample only the large per-key sufficient matrices.
   bool sample=(uint32_t(n)*2654435761u>>29)==0;
   if(end)ids[t][1+u.y]++;
   for(int j=0;j<C;j++){
    d[j]=u.active?u.d[j]*L15:0;
    v[j]=u.active?u.x[j]*L15:0;
    if(end){
     int tag=net.stateCode[u.status*16+j]>>4;
     static const int steps[16]={0,2,4,8,16,32,64,128,192,224,240,248,252,254,255,0};
     a[j]=steps[tag]/256.;X[j]=u.anchor[j]/256.;
     c[j]=u.motion?8.*(1.-a[j])*net.move[2*u.group+u.y][j]:0.;
     m[j]=(1.-a[j])*(int(u.k[j])-5)*.25;
    }else a[j]=1.;
   }
   double curv=w;
   if(end)for(int j=0;j<C;j++){
    double y=0;
    #pragma omp simd reduction(+:y)
    for(int k=0;k<C;k++)y+=O[j][k]*c[k];
    oc[j]=y;b[j]=a[j]*y;curv+=y*c[j];
   }
   if(sample){
    sampled++;touched+=end;auto&q=M[t];
    alignas(32)double A[C][C],B[C][C];
    int off=16+32*int(u.y);
    for(int j=0;j<C;j++){
     #pragma omp simd
     for(int k=0;k<C;k++){
      B[j][k]=curv*v[j]*v[k];q[j][k]+=B[j][k];
      A[j][k]=curv*d[j]*d[k]-m[j]*oc[j]*d[k]-d[j]*oc[k]*m[k]+m[j]*O[j][k]*m[k];
      if(end){
       q[j][off+k]+=v[j]*oc[k];q[j][off+16+k]+=v[j]*oc[k]*X[k];
       q[off+j][off+k]+=O[j][k];q[off+j][off+16+k]+=O[j][k]*X[k];
       q[off+16+j][off+16+k]+=X[j]*O[j][k]*X[k];
      }
     }
    }
    for(int l=0;l<16;l++){
     auto&Z=V[u.a[l]];auto&D0=l<12?A:B;
     for(int j=0;j<C;j++){
      #pragma omp simd
      for(int k=0;k<C;k++)Z[j][k]+=D0[j][k];
     }
    }
   }
   for(int j=0;j<C;j++){
    double z=curv*d[j]+b[j];
    #pragma omp simd
    for(int k=0;k<C;k++)O[j][k]=O[j][k]*a[j]*a[k]+z*d[k]+d[j]*b[k];
   }
  }
 }
};
int main(){
 setup();auto all=files("train");assert(all.size()==77);
 auto bank=make_unique<Mass15[]>(2);vector<string>txt(all.size());
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int lane=0;lane<2;lane++){
  Full15 p;p.prepare(".");auto&m0=bank[lane];vector<Row15>v;
  for(int j=lane;j<int(all.size());j+=2){
   auto&m=all[j];Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));
   ostringstream nm;nm<<"path4/work/signs/"<<setfill('0')<<setw(3)<<m.id<<"/phase.bin";Prepared sign;sign.load12(nm.str(),x,s);
   size_t r=0,i=0;uint64_t actual=0,parent=0;double cost=0;
   auto n0=m0.n;
   for(size_t t=0;t<x.n;t++){
    auto e=x[t];int y=e.y;e.y^=1;auto&z=s[t];
    if(z.flag&32){m0.reverse(v,p.net);v.clear();p.reset();}
    if(i<nodes.size()&&nodes[i].at==t)p.begin(nodes[i++]);
    if(e.role==37&&(z.line==4160||z.line==4648))sign.v.at(r++).feed(p);
    int q=p.query(e,z);
    if(!p.word.pass())v.emplace_back().set(p,q,y);
    actual=11400714819323198485ULL*actual+q;cost+=price[q][y];
    parent=11400714819323198485ULL*parent+p.row;
    p.commit(y);
   }
   m0.reverse(v,p.net);v.clear();
   assert(i==nodes.size()&&r==sign.v.size()&&m0.n-n0==x.n-r);
   ostringstream f;f<<setprecision(16)<<m.id<<','<<x.n<<','<<m0.n-n0<<','<<r<<','<<cost<<','<<actual<<','<<parent<<'\n';txt[j]=f.str();
   if(j%8==0)cerr<<j<<" / "<<all.size()<<endl;
  }
  auto out="path15/work/fit"+to_string(lane);
  p5::save5(out+".M",m0.M,sizeof m0.M);p5::save5(out+".V",m0.V,sizeof m0.V);p5::save5(out+".count",m0.ids,sizeof m0.ids);
 }
 string s="i,n,active,ep_direct,bits,hash,internal\n";for(auto&a:txt)s+=a;
 p5::save5("path15/tables/fitting.csv",s.data(),s.size());for(auto&j:{0,1})cout<<bank[j].n<<' '<<bank[j].paths<<' '<<bank[j].sampled<<' '<<bank[j].touched<<' '<<bank[j].dropped<<endl;
}
