#include <bits/stdc++.h>
#include "family.h"
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*s){if(!ok)throw runtime_error(s);}
#include "read.inc"
struct Row {uint16_t packed,raw,id,prob[3],checks[3];};
static_assert(sizeof(Row)==18);
struct Event {int task;unsigned r,y;int index;};
struct Usage{int64_t count=0,tests=0,changed=0;int peak=0;double old=0,now=0;};
int selected(int c){
 int g=st2::family[c];return g<2?1:g==2?2:g<6?6:g==9?3:g==10?4:g==13?5:0;
}
int main(int argc,char**argv){
 verify(argc==5,"events scores packed work");
 ifstream fp(argv[1],ios::binary|ios::ate),in(argv[2],ios::binary);
 verify(fp&&in&&fp.tellg()<180*1024*1024,"input");
 vector<uint8_t> stream(fp.tellg());fp.seekg(0);fp.read((char*)stream.data(),stream.size());
 size_t pos=0;
 auto take=[&](unsigned n){uint32_t v=0;verify(n<=4&&pos+n<=stream.size(),"truncated");memcpy(&v,stream.data()+pos,n);pos+=n;return v;};
 ofstream data(argv[3],ios::binary),stats(argv[4]);
 vector<Event> events;vector<Row> scores;int frames=0;int64_t reg=0,ep=0;
 Usage totals[3][14]{};
 vector<unsigned> tags{255};for(unsigned v=2;v<=4;v++)for(unsigned s=1;s<=7;s++)tags.push_back(v*10+s);
 while(pos<stream.size()){
  verify(take(1)==255,"start");events.clear();scores.clear();
  for(;;){
   unsigned tag=take(1);
   if(tag==254)break;
   if(tag>=1&&tag<=3){pos+=tag==1?48:tag==2?42:32;continue;}
   if(tag>=64&&tag<=96){
    unsigned len=tag-64;events.push_back({-1,len,take((len+7)/8),-1});ep+=len;continue;
   }
   verify(!tag,"opcode");unsigned a=take(2),c=a&2047,y=a>>11,r=take(2);
   verify(c<1362&&r<512&&y<2,"symbol");reg++;
   int t=selected(c),i=-1;
   if(t){
    Row v;verify(bool(in.read((char*)&v,sizeof v)),"missing");
    verify(v.packed==a&&v.raw==r&&v.id<14,"unaligned");
    i=scores.size();scores.push_back(v);
    for(int j=0;j<3;j++){
     auto&u=totals[j][v.id];u.count++;u.changed+=r!=v.prob[j];u.tests+=v.checks[j];
     u.peak=max(u.peak,int(v.checks[j]));
    }
   }
   events.push_back({t,r,y,i});
  }
  for(unsigned tag:tags){
   Out s;
   int z=int(tag/10)-2,t=tag%10;
   auto row=[&](const Event&e){return (tag!=255&&e.task&&(t==7||t==e.task))?unsigned(scores[e.index].prob[z]):e.r;};
   for(auto&e:events){
    if(e.task<0){for(int b=int(e.r)-1;b>=0;b--)s.bypass((e.y>>b)&1);continue;}
    double bits=s.regular(e.y,row(e),nullptr);
    if(e.task&&tag==255)for(int j=0;j<3;j++)totals[j][scores[e.index].id].old+=bits;
    if(e.task&&t==7)totals[z][scores[e.index].id].now+=bits;
   }
   s.finish();pricecheck::Read d(s.buf);
   for(auto&e:events)verify((e.task<0?d.fixed(e.r):d.regular(row(e)))==e.y,"bad inverse");
   d.end();unsigned head[]={tag,unsigned(s.buf.size())};
   data.write((char*)head,sizeof head);data.write((char*)s.buf.data(),s.buf.size());
  }
  ++frames;
 }
 verify(in.peek()==EOF&&bool(data),"trailing");
 stats<<"level,bank,count,tests,peak,changed,base_cost,model_cost,total,ep\n";
 for(int i=0;i<3;i++)for(int j=0;j<14;j++){
  auto&z=totals[i][j];stats<<i+2<<','<<j<<','<<z.count<<','<<z.tests<<','<<z.peak<<','<<z.changed<<','<<setprecision(16)<<z.old<<','<<z.now<<','<<reg<<','<<ep<<'\n';
 }
 cout<<"checked "<<frames<<" frames 22 streams"<<endl;
}
