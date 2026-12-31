#include "label28.hpp"
#include "wire30.hpp"
#include "packednode33.hpp"
#include "packedfold33.hpp"
#include "joint29.hpp"
namespace check33 {
using namespace quick28;
struct Visible{
 struct Block{
  int lw=0,lh=0,depth=0,phase=0,mode=0,plane=0,qp=0,inter=0,lw0=0,lh0=0,aw0=0,ah0=0,legal=0,
      x=0,y=0,step=0,state=0,nz=0,kind=0;
 }a;
 struct Meta{int support[2],pieces[2],highest[2];} evidence{};
 int spectra[4]{};
 void init(const Event&e,const Side&b){
  auto v=e.extra;auto*t=b.val;
  a.lw=e.lw;a.lh=e.lh;a.depth=e.depth;a.phase=e.phase;a.mode=e.mode;a.plane=e.plane;
  a.qp=64+2*(v.quality&31);a.inter=v.quality>>5;
  auto space=[&](int want,int&u,int&w){
   u=want?1:0;w=want?3+a.lw+a.lh-want:0;
  };
  space(v.sp>>3,a.lw0,a.lh0);space(v.sp&7,a.aw0,a.ah0);
  a.legal=v.legal;
  evidence.support[0]=2*(v.occupied>>3);evidence.pieces[0]=v.occupied&7;
  evidence.highest[0]=v.fr>>3;evidence.highest[1]=v.fr&7;
  if(which(e)>=0){
   a.x=t[2]+1;a.y=t[3]+1;a.step=t[6];a.state=t[7];a.nz=t[8]+1;a.kind=t[12];
   spectra[2]=t[14];spectra[3]=t[15];
  }
 }
};
template<int N,int B,bool A>struct Tester{
 united30::Reader<N,B,A> original;
 packednode33::Reader<N,B,A> cache;
 packedfold33::Reader<N,B,A> direct;
 void init(string label,uint64_t in,uint64_t out){
  original.load("path30/work/"+label+".bin",in);
  cache.load("path33/work/"+label+".bin",out);direct.load("path33/work/"+label+".bin",out);
  for(int i=0;i<N;i++){
   int w=i<4?128:64;
   for(int j=0;j<w;j++){
    delta30::Key k{};k.v[i]=j;
    auto want=original.book.term[k.id(i)];
    if(want!=direct.book.term[direct.book.index(i,j)]||want!=cache.book.term[cache.book.index(i,j)])abort();
   }
  }
 }
 struct Compare{
  typename united30::Reader<N,B,A>::Model before;
  typename packednode33::Reader<N,B,A>::Model node;
  typename packedfold33::Reader<N,B,A>::Model fold;
  Measure payload;
  int starts=0,regular=0;
  void enter(const Visible&p,const Tester&m,bool frame){
   if(frame){if(starts)payload.flush();starts++;before.reset();node.reset();fold.reset();}
   node.enter(p,m.cache);
  }
  inline void check(const Tester&m,const Event&e,const Side&s,const Visible&p,int total,int contrast){
   if(e.role==37){payload.post(512,e.y,!e.seq,true);return;}
   int r=e.role;delta30::Key k{};
   if constexpr(N>4)k.common(e.u,e.lw,e.lh,e.depth,e.phase,e.mode,e.plane,e.extra.quality,0,0,0,0);
   if(which(e)>=0){
    auto*t=s.val;k.coefficient(t[2],t[3],t[6],t[7],t[8],t[12],t[14],t[15]);
   }else k.coding(e.extra.sp,e.extra.occupied,e.extra.fr,e.extra.legal);
   auto z=united30::source<N>(p,r,e.u,e.extra.quality);
   for(int j=0;j<N;j++)assert(z.v[j]==k.v[j]);
   auto b=m.original.book.template read<0>(k);
   auto w=node.observe(p,m.cache,r,e.u);
   auto t=m.direct.book.template read<1>(k);assert(!memcmp(&b,&w,16)&&!memcmp(&b,&t,16));
   typename decltype(before)::Temporary a1;
   typename decltype(node)::Temporary a2;
   typename decltype(fold)::Temporary a3;
   int q=before.predict(a1,r,m.original,e.c,k,e.u,total,contrast,e.extra.quality,e.lw,e.lh,e.depth);
   unsigned packed=uint32_t(total+32768)+(uint32_t(contrast+32768)<<16);
   int c=node.fast(a2,r,m.cache,e.c,p,e.u,packed,total);
   int d=fold.template predict<1>(a3,r,m.direct,e.c,k,e.u,total,contrast,e.extra.quality,e.lw,e.lh,e.depth);
   assert(c==q&&d==q);
   before.commit(a1,r,m.original.fixed.get(e.c),e.y,total);
   node.commit(a2,r,m.cache.fixed.get(e.c),e.y,total);
   fold.commit(a3,r,m.direct.fixed.get(e.c),e.y,total);
   assert(!memcmp(&before.h,&node.h,16)&&!memcmp(&before.h,&fold.h,16));
   assert(!memcmp(&before.live[r],&node.live[r],16)&&!memcmp(&before.live[r],&fold.live[r],16));
   regular++;payload.post(q,e.y,!e.seq,false);
  }
  void finish(ostringstream&o,int i,const string&label){
   payload.flush();o<<i<<','<<label<<','<<regular<<','<<starts<<','<<payload.digest<<','<<payload.total<<','<<sizeof(Tester::original)<<','<<sizeof(Tester::cache)<<','<<sizeof(before)<<','<<sizeof(node)<<'\n';
  }
 };
};
void run(string part,char**argv){
 setup();pull29::load();
 using Slim=Tester<4,4,false>;using Byte=Tester<4,8,false>;using Open=Tester<8,4,true>;
 Slim a;Byte b;Open c;
 a.init("Slim30",stoull(argv[2]),stoull(argv[3]));b.init("Byte30",stoull(argv[4]),stoull(argv[5]));c.init("Open30",stoull(argv[6]),stoull(argv[7]));
 auto records=files(part);vector<string>out(records.size());double time=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<records.size();i++){
  auto&m=records[i];::Input x(m);Extra s(m);run16::Tape table;
  table.load(".",m,x,"path16/work/keys/"+pad(m.id));
  Slim::Compare alpha;Byte::Compare beta;Open::Compare gamma;
  int last=-1;uint64_t remembered=~0ull;int n=0;
  for(int j=0;j<x.n;j++){
   auto&e=x[j];Visible p;p.init(e,s[j]);
   bool fresh=e.seq!=last;last=e.seq;
   uint64_t key=0;for(unsigned v:{unsigned(e.lw),unsigned(e.lh),unsigned(e.depth),unsigned(e.extra.quality),unsigned(e.extra.sp),unsigned(e.extra.occupied),unsigned(e.extra.fr),unsigned(e.extra.legal)})key=key*256+v;
   if(fresh||key!=remembered){alpha.enter(p,a,fresh);beta.enter(p,b,fresh);gamma.enter(p,c,fresh);remembered=key;n++;}
   int sum=0,diff=0;
   if(e.role!=37){
    int g=st2::family[e.c];auto&r=pull29::maps[4*g+prior16::task(g,e.role)];
    auto*k=(prior16::obtain[g]?table.data->extra:table.data->kept).v.data()+table.offset[j];
    for(int h=0;h<r.n;h++)if(k[h]!=255){
     int q=r.add[h]+r.mul[h]*table.model[0][r.idx[h]][k[h]];sum+=q;diff+=r.sign[h]*q;
    }
    sum=clamp(sum,-192,192);diff=clamp(diff,-192,192);
   }
   alpha.check(a,e,s[j],p,sum,diff);beta.check(b,e,s[j],p,sum,diff);gamma.check(c,e,s[j],p,sum,diff);
  }
  ostringstream o;alpha.finish(o,m.id,"Slim30");beta.finish(o,m.id,"Byte30");gamma.finish(o,m.id,"Open30");out[i]=o.str();
  if(i%8==0)cerr<<part<<' '<<i<<' '<<omp_get_wtime()-time<<endl;
 }
 string z="i,label,n,frames,digest,payload,oldModel,newModel,oldState,newState\n";
 for(auto&s:out)z+=s;
 p5::save5("path33/tables/proof_"+part+".csv",z.data(),z.size());
}
}
int main(int argc,char**argv){assert(argc==8);check33::run(argv[1],argv);}
