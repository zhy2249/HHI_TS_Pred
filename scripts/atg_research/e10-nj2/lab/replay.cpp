#include "profile.hpp"
struct Raw{unsigned v,lps;};
#include "writer.inc"
inline void verify(bool b,const char*s){validate(b,s);}
#include "read.inc"
struct BinData{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t id;};
static_assert(sizeof(BinData)==14);
struct Evt{int bin,local;unsigned y,raw;};
struct Mode{int id,span,ids[4];};
struct Ready{uint16_t row,loads;};
int main(int argc,char**argv){
 validate(argc==8,"events banks n1 tablelist modes packets summary");
 ifstream in(argv[1],ios::binary|ios::ate),data(argv[2],ios::binary),keys(argv[3],ios::binary),decks(argv[5]);auto p=parseModel(argv[4]);auto old=loadBanks((filesystem::path(argv[4]).parent_path()/"legacy.list").c_str());
 vector<Mode>arms;array<set<int>,4> needed;
 for(Mode a{};decks>>a.id>>a.span;){
  for(int j=0;j<4;j++){validate(bool(decks>>a.ids[j])&&p.at(a.ids[j]/4).bank==int(j>0),"position");needed[j].insert(a.ids[j]);}
  arms.push_back(a);
 }
 validate(arms.size()&&arms[0].id==65535&&in&&data&&keys&&in.tellg()<160*1024*1024,"inputs");
 vector<uint8_t> buf(in.tellg());in.seekg(0);in.read((char*)buf.data(),buf.size());
 size_t pos0=0;auto fetch=[&](int n){validate(n>=0&&n<=4&&pos0+n<=buf.size(),"truncated");unsigned v=0;memcpy(&v,buf.data()+pos0,n);pos0+=n;return v;};
 ofstream out(argv[6],ios::binary),acc(argv[7]);vector<array<uint64_t,7>> used(arms.size());unsigned frames=0;
 vector<Evt> stream;vector<BinData> bins;vector<uint16_t>result;vector<vector<Ready>> flags(4*p.size());
 while(pos0<buf.size()){
  validate(fetch(1)==255,"start");bins.clear();stream.clear();
  for(auto&v:flags)v.clear();
  for(;;){
   unsigned t=fetch(1);if(t==254)break;
   if(t>=1&&t<=3){pos0+=(t==1?48:t==2?42:32);continue;}
   if(t>=64&&t<=96){unsigned n=t-64;stream.push_back({-1,-1,fetch((n+7)/8),n});continue;}
   validate(!t,"opcode");unsigned code=fetch(2),r=fetch(2);
   BinData b;validate(bool(data.read((char*)&b,sizeof b))&&b.c==code&&b.r==r&&b.id<=20&&((b.id<4)==((code&2047)<25)),"alignment");
   int local=-1;
   if(b.id<4){
    Wire e{};validate(bool(keys.read((char*)&e,sizeof e))&&b.slot<0&&e.code==code&&e.raw==r&&tag(code%2048)==b.id,"key");
    for(int i:needed[b.id]){
     auto&a=p[i/4];int count,y=a.score(e,b.id,old,count);
     validate(y>=0&&y<512,"probability");
     if(a.label=="R0"||a.label=="R1")validate(y==b.ref[2]&&y==e.ref[2],"base");
     local=int(flags[i].size());flags[i].push_back({uint16_t(y),uint16_t(count)});
    }
   }
   stream.push_back({int(bins.size()),local,code>>11,r});bins.push_back(b);
  }
  result.resize(bins.size());
  for(size_t i=0;i<arms.size();++i){
   const auto&a=arms[i];Out w;
   for(const auto&e:stream){
    if(e.bin<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
    const auto&b=bins[e.bin];const int t=b.id;unsigned r=e.raw;
    if(t<4){
     auto z=flags[a.ids[t]][e.local];r=z.row;
     auto&v=used[i];v[t]+=z.loads;v[4]=max(v[4],uint64_t(z.loads));v[5]+=r!=b.ref[2];v[6]+=r!=e.raw;
    }else if((a.span==1&&t<20)||a.span==2)r=b.ref[2];
    result[e.bin]=r;w.regular(e.y,r,nullptr);
   }
   w.finish();pricecheck::Read rd(w.buf);
   for(auto&e:stream)validate((e.bin<0?rd.fixed(e.raw):rd.regular(result[e.bin]))==e.y,"inverse");
   rd.end();unsigned header[]={unsigned(a.id),unsigned(w.buf.size())};
   out.write((char*)header,sizeof header);out.write((char*)w.buf.data(),w.buf.size());
  }
  ++frames;
 }
 validate(data.peek()==EOF&&keys.peek()==EOF&&out.good(),"rows left");
 acc<<"id,s,q,h,b,peak,changed_C,changed_raw\n";
 for(size_t i=0;i<arms.size();i++){acc<<arms[i].id;for(auto v:used[i])acc<<','<<v;acc<<'\n';}
 cout<<frames<<" "<<arms.size()<<endl;
}
