#include "core3.hpp"
#include "family.h"
#include "../metadata/m30.h"
namespace old {
#include "previous.hpp"
}
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool b,const char*w){req(b,w);}
#include "read.inc"
struct Orig{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t role;};
static_assert(sizeof(Orig)==14&&sizeof(N1Row)==92);
struct Event{int index;unsigned y,raw;};
struct Plan{unsigned id,scope;int pick[8];};
struct Bin{uint16_t full;int addr,kind;bool n;};
int main(int argc,char**argv){
 req(argc==10,"events banks q1rows n1 menu plan packets q2rows old_models");
 ifstream ev(argv[1],ios::binary|ios::ate),fc(argv[2],ios::binary),n1(argv[4],ios::binary),menu(argv[5]),defs(argv[6]);
 old::Bank baseline[2];baseline[0].read(string(argv[9])+"/N4_final_Wide");baseline[1].read(string(argv[9])+"/N5_final_Free");
 vector<Bank> models(2);
 for(int idx;menu>>idx;){string p;menu>>p;req(idx==int(models.size()),"bank ID");models.emplace_back();models.back().read(p);}
 vector<Plan> plan;array<set<int>,8>active;
 for(Plan t;defs>>t.id>>t.scope;){
  for(int i=0;i<8;i++){int idx;req(bool(defs>>idx)&&idx>=0&&idx<int(models.size()),"selection");t.pick[i]=idx;if(idx>=2)active[i].insert(idx);}
  plan.push_back(t);
 }
 req(plan.size()&&plan[0].id==65535&&ev&&fc&&n1,"data");
 ifstream fs[6];for(int j=2;j<=5;j++){fs[j].open(string(j<4?argv[8]:argv[3])+"/g"+to_string(j)+".dat",ios::binary);req(bool(fs[j]),"member data");}
 size_t len=ev.tellg();req(len<320ULL*1024*1024,"file size");vector<uint8_t>src(len);ev.seekg(0);ev.read((char*)src.data(),len);
 size_t pos=0;auto get=[&](int n){req(n>=0&&n<=4&&pos+n<=len,"end of file");unsigned z=0;memcpy(&z,src.data()+pos,n);pos+=n;return z;};
 vector<Event>events;vector<vector<uint16_t>>scores(8*models.size());
 vector<Bin>bins;vector<uint16_t>rows;
 ofstream out(argv[7],ios::binary),audit(string(argv[7])+".csv");int count=0;
 struct N {long long events=0,active=0,reads=0,changes=0;int peak=0;
  void observe(int reads0,unsigned r,unsigned raw){++events;active+=reads0>0;reads+=reads0;changes+=r!=raw;peak=max(peak,reads0);}
 };
 vector<array<N,8>>usage(models.size());long long regular=0;
 while(pos<len){
  verify(get(1)==255,"start");events.clear();bins.clear();
  for(auto&v:scores)v.clear();
  for(;;){
   int t=get(1);if(t==254)break;
   if(t>=1&&t<=3){pos+=t==1?48:t==2?42:32;continue;}
   if(t>=64&&t<=96){int n=t-64;events.push_back({-1,get((n+7)/8),unsigned(n)});continue;}
   verify(!t,"opcode");unsigned c=get(2),raw=get(2);Orig q;
   req(bool(fc.read((char*)&q,14))&&q.r==raw&&q.c==c&&q.role<=20,"bad raw");
   int a=q.role;unsigned g=st2::family[c&2047];Bin b{q.ref[2],0,-1,a<20};++regular;
   if(a<4){
    N1Row z;verify(bool(n1.read((char*)&z,sizeof z))&&z.code==c&&z.raw==raw,"N1");b.full=priorScore(z,a);
   }else if(a>=10&&a<=16){
    int group=a<13?4:5,h=old::W[group]+8;uint8_t x[168];verify(bool(fs[group].read((char*)x,h))&&fetch(x)==c&&fetch(x+2)==raw&&fetch(x+4)==b.full&&x[6]+(a<13?10:13)==a,"prior event");
    int reads=0;b.full=baseline[group-4].run(x,reads);
   }else if(g==6||g==14){
    int group=(g==6?2:3),h=W[group]+8;uint8_t x[168];verify(a==20&&bool(fs[group].read((char*)x,h))&&fetch(x)==c&&fetch(x+2)==raw&&fetch(x+4)==b.full&&x[6]<4,"Q2 mismatch");
    int k=4*(group-2)+x[6];b.kind=k;
    usage[1][k].observe(g==6?((x[7]&2)?6:10):18,b.full,raw);
    for(int id:active[k]){
     verify(models[id].id==group,"unexpected bank");
     int n=0;unsigned r=models[id].run(x,n);
     verify(r<512u,"row");auto&y=scores[id*8+k];b.addr=int(y.size());y.push_back(r);usage[id][k].observe(n,r,raw);
    }
   }
   events.push_back({int(bins.size()),c>>11,raw});bins.push_back(b);
  }
  rows.resize(bins.size());
  for(const Plan&pl:plan){
   Out w;
   for(const Event&e:events){
    if(e.index<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
    const auto&b=bins[e.index];unsigned r;
    if(b.kind<0)r=pl.scope==1||(pl.scope==2&&!b.n)?b.full:e.raw;
    else {int pick=pl.pick[b.kind];r=pick==0?e.raw:pick==1?b.full:scores[pick*8+b.kind][b.addr];}
    rows[e.index]=uint16_t(r);w.regular(e.y,r,nullptr);
   }
   w.finish();pricecheck::Read rd(w.buf);
   for(auto&e:events)verify((e.index<0?rd.fixed(e.raw):rd.regular(rows[e.index]))==e.y,"inverse");
   rd.end();unsigned hdr[]={pl.id,unsigned(w.buf.size())};
   out.write((char*)hdr,sizeof hdr);out.write((char*)w.buf.data(),w.buf.size());
  }
  count++;
 }
 for(int g=2;g<=5;g++)verify(fs[g].peek()==EOF,"tail");
 verify(n1.peek()==EOF&&fc.peek()==EOF&&out.good(),"unexpected data");
 audit<<"bank,part,events,applied,loads,peak,changed,regular\n";
 for(int a=0;a<8;a++)for(int j=1;j<int(models.size());j++)if(j==1||active[a].count(j)){
   const auto&n=usage[j][a];audit<<j<<","<<a<<","<<n.events<<","<<n.active<<","<<n.reads<<","<<n.peak<<","<<n.changes<<","<<regular<<"\n";
 }
 cout<<count<<" "<<plan.size()<<endl;
}
