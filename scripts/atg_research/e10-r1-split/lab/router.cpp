#include<bits/stdc++.h>
#include "E10Probability.h"
#include "family.h"
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*w){if(!ok)throw runtime_error(w);}
#include "read.inc"
struct BinData{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t id;};
static_assert(sizeof(BinData)==14);
struct Arm{unsigned mode;string choose;};
struct Ev{int index;unsigned y,raw;};
int main(int argc,char**argv){
 verify(argc==6,"events rows plan packets use");
 ifstream in(argv[1],ios::binary|ios::ate),data(argv[2],ios::binary),plan(argv[3]);
 verify(plan&&in&&data&&in.tellg()<160*1024*1024,"input");
 vector<uint8_t> buf(in.tellg());in.seekg(0);in.read((char*)buf.data(),buf.size());
 size_t pos=0;auto fetch=[&](int n){verify(n>=0&&n<=4&&pos+n<=buf.size(),"truncated");unsigned v=0;memcpy(&v,buf.data()+pos,n);pos+=n;return v;};
 vector<Arm> arms;Arm tmp;
 while(plan>>tmp.mode>>tmp.choose){
  verify(tmp.choose.size()==21&&tmp.choose.find_first_not_of("0123")==string::npos,"bad routing");arms.push_back(tmp);
 }
 verify(arms.size()>1&&arms.front().mode==65535,"anchor");
 ofstream out(argv[4],ios::binary),account(argv[5]);
 vector<array<uint64_t,5>> work(arms.size());unsigned frames=0;
 vector<Ev> stream;vector<BinData> bins;vector<uint16_t> result;
 while(pos<buf.size()){
  verify(fetch(1)==255,"start");stream.clear();bins.clear();
  for(;;){
   unsigned t=fetch(1);if(t==254)break;
   if(t>=1&&t<=3){pos+=(t==1?48:t==2?42:32);continue;}
   if(t>=64&&t<=96){unsigned n=t-64;stream.push_back({-1,fetch((n+7)/8),n});continue;}
   verify(!t,"opcode");unsigned code=fetch(2),r=fetch(2);
   BinData b;verify(bool(data.read((char*)&b,sizeof b))&&code==b.c&&r==b.r&&b.id<=20,"alignment");
   stream.push_back({int(bins.size()),code>>11,r});bins.push_back(b);
  }
  result.resize(bins.size());
  for(size_t i=0;i<arms.size();++i){
   const Arm&a=arms[i];array<e10::Moment,6> moments{};Out w;
   int samegroup=(a.mode>=1&&a.mode<=24)?int((a.mode-1)/8+1):0;
   for(auto&e:stream){
    if(e.index<0){
     for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);
     continue;
    }
    const BinData&b=bins[e.index];auto g=a.choose[b.id]-'0';unsigned r=e.raw;
    if(g){
     if(g==2&&b.slot>=0){
      auto&ctrl=moments.at(b.slot);
      r=e10::parallel(int(e.raw),ctrl.restore(b.d));
      ctrl.observe(clamp(int(b.d),-24,24),r,e.y);
      ++work[i][4];
     }else r=b.ref[g-1];
     if(samegroup)verify(g==samegroup && r==b.ref[g-1],"reference does not reproduce");
     work[i][g]++;work[i][0]+=r!=e.raw;
    }
    verify(r<512,"bad probability");result[e.index]=r;w.regular(e.y,r,nullptr);
   }
   w.finish();pricecheck::Read rd(w.buf);
   for(auto&e:stream)verify((e.index<0?rd.fixed(e.raw):rd.regular(result[e.index]))==e.y,"inverse");
   rd.end();
   unsigned header[]={a.mode,(unsigned)w.buf.size()};out.write((char*)header,sizeof header);out.write((char*)w.buf.data(),w.buf.size());
  }
  ++frames;
 }
 verify(data.peek()==EOF&&out.good(),"rows left");
 account<<"mode,changed,temporal,local,joint,feedback\n";
 for(size_t i=0;i<arms.size();++i){account<<arms[i].mode;for(auto v:work[i])account<<','<<v;account<<'\n';}
 cout<<frames<<" "<<arms.size()<<endl;
}
