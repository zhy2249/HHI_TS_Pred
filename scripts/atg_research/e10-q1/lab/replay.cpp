#include "core3.hpp"
#include "family.h"
#include "../metadata/m30.h"
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool b,const char*w){req(b,w);}
#include "read.inc"
struct Orig{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t role;};
static_assert(sizeof(Orig)==14&&sizeof(N1Row)==92);
struct Event{int index,idx;unsigned y,raw;};
struct Score{uint16_t r,loads;};
struct Plan{unsigned id,mask;int pick[21];};
int main(int argc,char**argv){
 req(argc==8,"events banks folder n1 menu plan packets");
 ifstream ev(argv[1],ios::binary|ios::ate),fc(argv[2],ios::binary),n1(argv[4],ios::binary),menu(argv[5]),defs(argv[6]);
 vector<Bank> models(3);
 for(int idx;menu>>idx;){string p;menu>>p;req(idx==int(models.size()),"bank ID");models.emplace_back();models.back().read(p);}
 vector<Plan> plan;array<set<int>,21>active;
 for(Plan t;defs>>t.id>>t.mask;){
   for(int i=0;i<21;i++){int idx;req(bool(defs>>idx)&&idx>=0&&idx<int(models.size()),"selection");t.pick[i]=idx;if(idx>=3)active[i].insert(idx);}
   plan.push_back(t);
 }
 req(plan.size()&&plan[0].id==65535&&ev&&fc&&n1,"data");
 ifstream fs[7];for(int i=2;i<=6;i++){fs[i].open(string(argv[3])+"/g"+to_string(i)+".dat",ios::binary);req(bool(fs[i]),"member data");}
 size_t len=ev.tellg();req(len<320ULL*1024*1024,"file size");vector<uint8_t>src(len);ev.seekg(0);ev.read((char*)src.data(),len);
 size_t pos=0;auto get=[&](int n){req(n>=0&&n<=4&&pos+n<=len,"end of file");unsigned z=0;memcpy(&z,src.data()+pos,n);pos+=n;return z;};
 vector<Event>events;vector<vector<Score>>tables(21*models.size());
 struct Bin{unsigned r,atom,m30,family;};vector<Bin>bins;vector<uint16_t>rows;
 ofstream out(argv[7],ios::binary),audit(string(argv[7])+".csv");int count=0;
 uint64_t work[21]{};vector<array<uint64_t,21>>usage(models.size());vector<array<int,21>>peak(models.size());
 while(pos<len){
  verify(get(1)==255,"start");events.clear();bins.clear();
  for(auto&v:tables)v.clear();
  for(;;){
   int t=get(1);if(t==254)break;
   if(t>=1&&t<=3){pos+=t==1?48:t==2?42:32;continue;}
   if(t>=64&&t<=96){int n=t-64;events.push_back({-1,-1,get((n+7)/8),unsigned(n)});continue;}
   verify(!t,"opcode");unsigned c=get(2),raw=get(2);Orig q;
   req(bool(fc.read((char*)&q,14))&&q.r==raw&&q.c==c&&q.role<=20,"bad raw");
   int a=q.role;Bin b{q.ref[2],unsigned(a),0,st2::family[c&2047]};int ix=0;++work[a];
   if(a<4){
    N1Row z;verify(bool(n1.read((char*)&z,sizeof z))&&z.code==c&&z.raw==raw,"N1");b.m30=priorScore(z,a);usage[1][a]+=a?26:30;peak[1][a]=a?26:30;
   }else if(a<20){
    int g=a<7?2:a<10?3:a<13?4:a<17?5:6;
    int h=W[g]+8;uint8_t x[168];verify(bool(fs[g].read((char*)x,h))&&fetch(x)==c&&fetch(x+2)==raw&&fetch(x+4)==b.r&&x[6]+firstatom[g]==a,"event mismatch");
    int lim=g==6?(a==17?26:22):((x[7]&2)&&g==5?4:(x[7]&2)&&g==4?10:budget[g]);
    usage[1][a]+=lim;peak[1][a]=max(peak[1][a],lim);
    for(int id:active[a]){
     req(models[id].id==g,"wrong table");int n;int r=models[id].run(x,n);
     req(r>=0&&r<512,"invalid row");
     auto&z=tables[id*21+a];ix=int(z.size());
     z.push_back({uint16_t(r),uint16_t(n)});
     usage[id][a]+=n;peak[id][a]=max(peak[id][a],n);
    }
   }
   events.push_back({int(bins.size()),ix,c>>11,raw});bins.push_back(b);
  }
  rows.resize(bins.size());
  for(const Plan&pl:plan){
   Out w;
   for(const Event&e:events){
    if(e.index<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
    const auto&b=bins[e.index];int u=pl.pick[b.atom];
    if(b.atom==20 && !(pl.mask&(1u<<b.family))) u=0;
    unsigned r=u==0?e.raw:u==1?b.r:u==2?b.m30:tables[u*21+b.atom][e.idx].r;
    rows[e.index]=uint16_t(r);w.regular(e.y,r,nullptr);
   }
   w.finish();pricecheck::Read rd(w.buf);
   for(auto&e:events)verify((e.index<0?rd.fixed(e.raw):rd.regular(rows[e.index]))==e.y,"inverse");
   rd.end();unsigned hdr[]={pl.id,unsigned(w.buf.size())};
   out.write((char*)hdr,sizeof hdr);out.write((char*)w.buf.data(),w.buf.size());
  }
  count++;
 }
 for(int g=2;g<7;g++)verify(fs[g].peek()==EOF,"tail");
 verify(n1.peek()==EOF&&fc.peek()==EOF&&out.good(),"unexpected data");
 audit<<"id,atom,events,loads,peak\n";
 for(int a=0;a<21;a++)for(int j=0;j<int(models.size());j++)if(j<2||active[a].count(j))audit<<j<<","<<a<<","<<work[a]<<","<<usage[j][a]<<","<<peak[j][a]<<"\n";
 cout<<count<<" "<<plan.size()<<endl;
}
