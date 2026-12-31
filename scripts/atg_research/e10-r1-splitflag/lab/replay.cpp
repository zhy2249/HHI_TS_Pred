#include "score.h"
struct Raw{unsigned v,lps;};
#include "writer.inc"
#include "read.inc"
struct BinData{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t id;};
static_assert(sizeof(BinData)==14);
struct Ev{int index;unsigned y,raw;};
int main(int argc,char**argv){
 verify(argc==7,"events rows sf plan packets summary");
 ifstream in(argv[1],ios::binary|ios::ate),data(argv[2],ios::binary),keys(argv[3],ios::binary);
 auto arms=methods(argv[4]);verify(in&&data&&keys&&in.tellg()<160*1024*1024,"inputs");
 vector<uint8_t> buf(in.tellg());in.seekg(0);in.read((char*)buf.data(),buf.size());
 size_t pos=0;auto fetch=[&](int n){verify(n>=0&&n<=4&&pos+n<=buf.size(),"truncated");unsigned v=0;memcpy(&v,buf.data()+pos,n);pos+=n;return v;};
 ofstream out(argv[5],ios::binary),acc(argv[6]);vector<array<uint64_t,5>> used(arms.size());unsigned frames=0;
 vector<Ev> stream;vector<BinData> bins;vector<uint16_t>result;vector<array<uint8_t,82>> flags;
 while(pos<buf.size()){
  verify(fetch(1)==255,"start");bins.clear();flags.clear();stream.clear();
  for(;;){
   unsigned t=fetch(1);if(t==254)break;
   if(t>=1&&t<=3){pos+=(t==1?48:t==2?42:32);continue;}
   if(t>=64&&t<=96){unsigned n=t-64;stream.push_back({-1,fetch((n+7)/8),n});continue;}
   verify(!t,"opcode");unsigned code=fetch(2),r=fetch(2);
   BinData b;verify(bool(data.read((char*)&b,sizeof b))&&b.c==code&&b.r==r&&b.id<=20&&((b.id==0)==((code&2047)<10)),"alignment");
   if(!b.id){flags.emplace_back();verify(bool(keys.read((char*)flags.back().data(),82))&&b.slot<0,"split");}
   stream.push_back({int(bins.size()),code>>11,r});bins.push_back(b);
  }
  result.resize(bins.size());
  for(size_t i=0;i<arms.size();++i){
   const Bank&a=arms[i];array<e10::Moment,6> moments{};Out w;unsigned f=0;
   for(const auto&e:stream){
    if(e.index<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
    const auto&b=bins[e.index];const int t=b.id;unsigned r=e.raw;
    if(!t){
     auto key=flags.at(f++).data();r=a.value(r,key);
     if(a.ref>=1&&a.ref<=3)verify(r==b.ref[a.ref-1],"reference mismatch");
     uint64_t hits=(key[0]!=255?a.sets[0].size():0)+a.sets[2].size();
     for(int j:a.sets[1])hits+=key[j]!=255;
     auto&z=used[i];++z[0];z[1]+=hits;z[2]=max(z[2],hits);z[3]+=r!=b.ref[2];z[4]+=r!=e.raw;
    }else if((a.scope==1&&t<4)||(a.scope>=2&&t<20)||a.scope==3){
     if((a.scope==4&&t>=13&&t<17)||(a.scope==5&&t>=10&&t<17)){
      if(b.slot<0)r=b.ref[1];else{
       auto &ctrl=moments.at(b.slot);r=e10::parallel(int(e.raw),ctrl.restore(b.d));
       ctrl.observe(clamp(int(b.d),-24,24),r,e.y);
       verify(r==b.ref[1],"unrelated W1 state");
      }
     }else r=b.ref[2];
    }
    verify(r<512,"row");result[e.index]=r;w.regular(e.y,r,nullptr);
   }
   w.finish();pricecheck::Read rd(w.buf);
   for(auto&e:stream)verify((e.index<0?rd.fixed(e.raw):rd.regular(result[e.index]))==e.y,"inverse");
   rd.end();unsigned header[]={unsigned(a.id),unsigned(w.buf.size())};
   out.write((char*)header,sizeof header);out.write((char*)w.buf.data(),w.buf.size());
  }
  ++frames;
 }
 verify(data.peek()==EOF&&keys.peek()==EOF&&out.good(),"rows left");
 acc<<"id,events,reads,peak,changed_vs_C,changed_vs_raw\n";
 for(size_t i=0;i<arms.size();i++){acc<<arms[i].id;for(auto v:used[i])acc<<','<<v;acc<<'\n';}
 cout<<frames<<" "<<arms.size()<<endl;
}
