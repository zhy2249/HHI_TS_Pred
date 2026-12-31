#include <bits/stdc++.h>
#define JVET_BJUT_ATG_E10 3
#include "prefix.inc"
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*s){if(!ok)throw runtime_error(s);}
#include "read.inc"
struct Record{uint16_t y,x[253];};
static_assert(sizeof(Record)==508);
struct Table{int col[6],cut[6],v[64];};
struct Score{
 int bias=0;vector<Table> list;
 unsigned eval(const uint16_t*x,unsigned r)const{
  int d=bias;
  for(const auto&t:list){
    int j=0;for(int l=0;l<6;l++)j|=(int(x[t.col[l]]<=t.cut[l])<<l);
    d+=t.v[j];
  }
  return e10::oddsRow(r,clamp(194+d,0,384)>>2);
 }
};
struct Arm{int n=0;Score score[4];};
static Arm arm[251];
struct Event{unsigned y;int c;unsigned raw;int idx;};
struct Rate{int64_t regular=0,active=0,change=0,tests=0,trees=0;unsigned maxT=0;double nll=0;};
int main(int argc,char**argv){
 verify(argc==7,"need ST2 Current, N1, payload, rates");
 ifstream full(argv[1],ios::binary|ios::ate),n1in(argv[2],ios::binary);
 verify(full&&n1in&&full.tellg()<180*1024*1024,"input");
 vector<uint8_t> stream(full.tellg());full.seekg(0);full.read((char*)stream.data(),stream.size());
 size_t pos=0;
 auto take=[&](unsigned n){uint32_t v=0;verify(pos+n<=stream.size()&&n<=4,"read");memcpy(&v,stream.data()+pos,n);pos+=n;return v;};
 ofstream payload(argv[3],ios::binary),stats(argv[4]);
 vector<Event> events;vector<Record> data,shortData; ifstream two(argv[6],ios::binary);
 int frames=0;int64_t regs=0,eps=0;
 vector<unsigned> modes{0};
 ifstream models(argv[5]);unsigned k;
 while(models>>k){
  verify(k&&k<251,"id");modes.push_back(k);
  auto&u=arm[k];models>>u.n;verify(u.n==2||u.n==4,"number");
  for(int i=0;i<u.n;i++){
   int len;auto&t=u.score[i];models>>len>>t.bias;
   t.list.resize(len);for(auto&v:t.list){
    for(int j=0;j<6;j++)models>>v.col[j]>>v.cut[j];
    for(int&j:v.v)models>>j;
   }
   verify(bool(models),"file");
  }
 }
 static Rate prices[251][4]{};
 while(pos<stream.size()){
   verify(take(1)==255,"frame");events.clear();data.clear();shortData.clear();uint64_t prior=0;
   for(;;){
     unsigned tag=take(1);
     if(tag==254)break;
     if(tag>=1&&tag<=3){pos+=tag==1?48:tag==2?42:32;continue;}
     if(tag>=64&&tag<=96){
       unsigned len=tag-64;
       events.push_back({take((len+7)/8),-1,len,-1});eps+=len;continue;
     }
     verify(!tag,"tag");unsigned packed=take(2),y=packed>>11,r=take(2);int c=packed&2047;
     verify(c<1362&&r<512&&y<2,"symbol");int idx=-1;regs++;
     if(c<25){
       Record s;verify(bool(n1in.read((char*)&s,sizeof s)),"short N1");
       verify(s.x[0]==c&&s.x[1]==r&&s.y==y,"event");
       verify(s.x[16]==(prior&65535),"history");
       Record low;verify(bool(two.read((char*)&low,sizeof low)),"short R2");
       for(int j=0;j<253;j++)if(j<183||j>214)verify(low.x[j]==s.x[j],"non-grid fields");
       verify(low.y==s.y,"truth");
       idx=data.size();data.push_back(s);shortData.push_back(low);
   }
     events.push_back({y,c,r,idx});prior=(prior<<16)|(2+2*c+y);
   }
   vector<unsigned> rows(data.size());
   for(unsigned i:modes){
     Out w;
     for(auto &e:events){
       if(e.c<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
       if(e.idx<0){w.regular(e.y,e.raw,nullptr);continue;}
       auto &v=(i>=36 && i<=38)?shortData[e.idx]:data[e.idx];
       int f=(e.c>=10)+(e.c>=16)+(e.c>=21);
       auto &z=prices[i][f];++z.regular;
       unsigned tests=0,reads=0,row=e.raw;
       if(i){
        auto&t=arm[i].score[arm[i].n==4?f:int(f>0)];
        row=t.eval(v.x,e.raw);reads=t.list.size();tests=6*reads;
        z.active+=reads>0;z.trees+=reads;
       }
       z.change+=row!=e.raw;z.tests+=tests;z.maxT=max(z.maxT,tests);
       rows[e.idx]=row;
       double cost=w.regular(e.y,row,nullptr);z.nll+=cost;
     }
     w.finish();
     pricecheck::Read decoder(w.buf);
     for(auto &e:events){
       unsigned y=e.c<0?decoder.fixed(e.raw):decoder.regular(e.idx<0?e.raw:rows[e.idx]);
       verify(y==e.y,"inverse");
     }
     decoder.end();
     unsigned header[]={i?i:255u,unsigned(w.buf.size())};
     payload.write((char*)header,sizeof(header));payload.write((char*)w.buf.data(),w.buf.size());
   }
   frames++;
 }
 verify(n1in.peek()==EOF && two.peek()==EOF&&bool(payload),"unconsumed");
 stats<<"mask,kind,regular,active,change,tests,max_checks,score_reads,range_cost,reg_total,ep_total\n";
 for(unsigned i:modes)for(int j=0;j<4;++j){auto &z=prices[i][j];stats<<i<<','<<j<<','<<z.regular<<','<<z.active<<','<<z.change<<','<<z.tests<<','<<z.maxT<<','<<z.trees<<','<<setprecision(15)<<z.nll<<','<<regs<<','<<eps<<'\n';}
 cout<<"verified "<<frames<<" frames, "<<modes.size()<<" arms"<<endl;
}
