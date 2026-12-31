#include "measure18.hpp"
#include "plain31.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool x,const char*msg){if(!x)throw runtime_error(msg);}
#include "read.inc"
namespace bits31{
struct Totals{double cost=0;uint64_t digest=0,num=0,bits=0;};
using namespace plain31;
template<int N>void one(int code,const ::Input&f,const Extra&s,int first,int end,ofstream&pack,Totals&stat){
 Carry<N==0?1:N>a{},b{};a.reset();b.reset();
 Out w;vector<uint16_t> row(end-first);
 auto predict=[&](auto&bank,auto&pending,const Event&e,int j){
  if(e.role==37)return 512;
  if constexpr(N==0)return int(e.u);
  plain31::Local v{};
  if constexpr(N>=2){
   assert(bool(which(e)>=0)==plain31::coeff(e.c));
   if(plain31::coeff(e.c)){const auto*x=s[j].val;v=Local::bin(x[2],x[3],x[14],x[15],x[6],x[7]);}
   else {v=Local::structure(min<int>(e.lw,8),min<int>(e.lh,8),e.extra.legal);v.scan=(e.extra.sp>>4)*4+((e.extra.sp>>1)&3);}
  }
  return int(bank.read(pending,e.c,e.u,v));
 };
 for(int j=first;j<end;j++){
  auto&e=f[j];typename decltype(a)::Pending meta{};
  int q=predict(a,meta,e,j);row[j-first]=q;assert(q>=0&&q<=512);
  int y=e.y;
  if(q==512){w.bypass(y);stat.num++;}else{w.regular(y,q,nullptr);if constexpr(N)a.update(meta,y);}
  stat.cost+=price[q][y];stat.digest=stat.digest*11400714819323198485ULL+unsigned(q);
 }
 w.finish();pricecheck::Read rd(w.buf);
 for(int j=first;j<end;j++){
  auto e=f[j];e.y^=1;typename decltype(a)::Pending meta{};
  int q=predict(b,meta,e,j);assert(q==row[j-first]);int y=q==512?rd.bypass():rd.regular(q);
  assert(y==int(f[j].y));if constexpr(N)if(q!=512)b.update(meta,y);
 }
 assert(!memcmp(&a,&b,sizeof a));rd.end();uint32_t head[]={unsigned(code),unsigned(w.buf.size())};
 pack.write((char*)head,sizeof head);pack.write((char*)w.buf.data(),w.buf.size());stat.bits+=8*w.buf.size();
}
}
int main(int argc,char**argv){
 assert(argc==4);setup();Meta m;ifstream ls(argv[1]);while(m.next(ls)&&m.id!=stoi(argv[2])){}assert(ls);
 ::Input f(m);Extra s(m);
 int id[]={65535,0xd731,0xd732,0xd733};bits31::Totals z[4];
 string dest=argv[3];ofstream pack(dest+".pack",ios::binary);unsigned frames=0;
 for(unsigned i=0;i<f.n;){
  int j=i+1;while(j<f.n&&f[j].seq==f[i].seq)j++;
  assert(frames==f[i].seq&&bool(s[i].flag&32));frames++;
  bits31::one<0>(id[0],f,s,i,j,pack,z[0]);bits31::one<1>(id[1],f,s,i,j,pack,z[1]);
  bits31::one<2>(id[2],f,s,i,j,pack,z[2]);bits31::one<4>(id[3],f,s,i,j,pack,z[3]);
  i=j;
 }
 pack.close();assert(int(frames)==m.frames&&pack);
 ofstream file(dest+".csv");file<<"id,n,frames,nominal,payload,digest,ep,converted\n"<<setprecision(16);
 for(int k=0;k<4;k++)file<<id[k]<<','<<f.n<<','<<frames<<','<<z[k].cost<<','<<z[k].bits<<','<<z[k].digest<<','<<z[k].num<<",0\n";
}
