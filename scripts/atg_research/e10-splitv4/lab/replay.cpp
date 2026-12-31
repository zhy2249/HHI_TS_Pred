#include <bits/stdc++.h>
#define JVET_BJUT_ATG_N1 227
#include "N1Input.h"
namespace n1 {
#include "N1Tables.inl"
}
using namespace std;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*s){if(!ok)throw runtime_error(s);}
#include "read.inc"
struct Record{uint8_t active,y;uint16_t r;uint8_t x[224];};
static_assert(sizeof(Record)==228);
struct Event{unsigned y;int c;unsigned raw;int idx;};
struct Rate{int64_t regular=0,active=0,change=0,tests=0,trees=0;unsigned maxT=0;double nll=0;};
int main(int argc,char**argv){
 verify(argc==5,"need ST2 Current, N1, payload, rates");
 ifstream full(argv[1],ios::binary|ios::ate),n1in(argv[2],ios::binary);
 verify(full&&n1in&&full.tellg()<180*1024*1024,"input");
 vector<uint8_t> stream(full.tellg());full.seekg(0);full.read((char*)stream.data(),stream.size());
 size_t pos=0;
 auto take=[&](unsigned n){uint32_t v=0;verify(pos+n<=stream.size()&&n<=4,"read");memcpy(&v,stream.data()+pos,n);pos+=n;return v;};
 ofstream payload(argv[3],ios::binary),stats(argv[4]);
 vector<Event> events;vector<n1::Input> data;
 int frames=0;int64_t regs=0,eps=0;
 vector<unsigned> modes{0};for(unsigned k=1;k<=640;k++)if(n1::valid(k)) modes.push_back(k);
 static Rate prices[641][4]{};static double bySource[641][4][32]{};static unsigned visits[4][32]{};
 while(pos<stream.size()){
   verify(take(1)==255,"frame");events.clear();data.clear();uint64_t prior=0;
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
       verify(s.x[0]==c&&s.r==r&&s.y==y&&s.x[1]==r/2,"N1 order");
       if(c<10){
         for(int j=0;j<4;j++){
          unsigned t=uint16_t(prior>>(j*16));verify(s.x[160+6*j]==min(255u,t>>1) && s.x[162+6*j]==min(255u,t),"history");
         }
         verify(s.x[220]==(r&1),"state");
       }
       idx=data.size();data.emplace_back();auto&v=data.back();v.active=s.active;memcpy(v.x,s.x,224);
     }
     events.push_back({y,c,r,idx});prior=(prior<<16)|(2+2*c+y);
   }
   vector<unsigned> rows(data.size());
   for(unsigned i:modes){
     Out w;
     for(auto &e:events){
       if(e.c<0){for(int j=int(e.raw)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
       if(e.idx<0){w.regular(e.y,e.raw,nullptr);continue;}
       auto &v=data[e.idx];v.mode=i;
       int f=(e.c>=10)+(e.c>=16)+(e.c>=21);
       auto &z=prices[i][f];++z.regular;
       unsigned tests=0,reads=0,row=e.raw;
       if(i){
        row=n1::evaluate<true>(i,f,v.x,e.raw,tests,reads);
        z.active+=reads>0;z.trees+=reads;
       }
       z.change+=row!=e.raw;z.tests+=tests;z.maxT=max(z.maxT,tests);
       rows[e.idx]=row;
       double cost=w.regular(e.y,row,nullptr);z.nll+=cost;
       verify(v.active<32,"availability");
       if(!i)++visits[f][v.active];
       bySource[i][f][v.active]+=cost;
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
 verify(n1in.peek()==EOF&&bool(payload),"unconsumed");
 stats<<"mask,kind,regular,active,change,tests,max_checks,score_reads,range_cost,reg_total,ep_total\n";
 for(unsigned i:modes)for(int j=0;j<4;++j){auto &z=prices[i][j];stats<<i<<','<<j<<','<<z.regular<<','<<z.active<<','<<z.change<<','<<z.tests<<','<<z.maxT<<','<<z.trees<<','<<setprecision(15)<<z.nll<<','<<regs<<','<<eps<<'\n';}
 ofstream breakdown("availability.csv");
 breakdown<<"mode,kind,active_mask,bins,cur_bits,trial_bits\n"<<setprecision(15);
 for(unsigned i:modes)for(unsigned j=0;j<4;++j){
  double sum=0;
  for(unsigned h=0;h<32;++h)if(visits[j][h]){
    sum+=bySource[i][j][h];
    breakdown<<i<<','<<j<<','<<h<<','<<visits[j][h]<<','<<bySource[0][j][h]<<','<<bySource[i][j][h]<<'\n';
  }
  verify(abs(sum-prices[i][j].nll)<1e-5,"cost partition");
 }
 verify(bool(breakdown),"availability output");
 cout<<"verified "<<frames<<" frames, 101 arms"<<endl;
}
