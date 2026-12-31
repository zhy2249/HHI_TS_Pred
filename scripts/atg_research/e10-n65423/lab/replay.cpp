#include <bits/stdc++.h>
#include "NXInput.h"
#include "family.h"
namespace nx {
#include "NXScore.h"
}
using namespace std;
struct Obs{uint16_t c,r;uint8_t y,g,k,active,x[62];};
static_assert(sizeof(Obs)==70);
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool ok,const char*s){if(!ok)throw runtime_error(s);}
#include "read.inc"
struct Ev{unsigned y;int c;unsigned r;int idx;};
struct Rate{int64_t regular=0,active=0,change=0,tests=0,trees=0;unsigned maxT=0;double nll=0;};
int taskof(int c){
 int g=st2::family[c];
 if(g==2)return 2;
 if(g==3||g==4||g==5)return 6;
 if(g==8||g==9)return 3;
 if(g==10)return 4;
 if(g==13)return 5;
 return 0;
}
int main(int argc,char**argv){
 verify(argc==6,"input: group, ST2 Current, NX, payload, work");
 int group=stoi(argv[1]);
 ifstream full(argv[2],ios::binary|ios::ate),in(argv[3],ios::binary);
 verify(full&&in&&full.tellg()<180*1024*1024,"input");
 vector<uint8_t> stream(full.tellg());full.seekg(0);full.read((char*)stream.data(),stream.size());
 size_t pos=0;
 auto take=[&](unsigned n){uint32_t v=0;verify(pos+n<=stream.size()&&n<=4,"read");memcpy(&v,stream.data()+pos,n);pos+=n;return v;};
 ofstream payload(argv[4],ios::binary),stats(argv[5]);
 vector<Ev> events;vector<Obs> data;int frames=0;int64_t regs=0,eps=0;
 Rate prices[35][4]{};
 vector<unsigned> masks{0};for(int i=1;i<=(group<=3?15:31);i++)masks.push_back(i);
 masks.push_back(32);if(group==3){masks.push_back(33);masks.push_back(34);}
 while(pos<stream.size()){
   verify(take(1)==255,"frame");events.clear();data.clear();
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
     if(taskof(c)==group){
       Obs s;verify(bool(in.read((char*)&s,sizeof s)),"short event trace");
       if(!(s.g==group&&s.c==c&&s.r==r&&s.y==y&&s.x[1]==r/2&&s.k<4)){
        cerr<<"group "<<group<<" context "<<c<<" found "<<s.c<<" frame "<<frames<<" index "<<data.size()<<endl;throw runtime_error("event order");
       }
       idx=data.size();data.push_back(s);
     }
     events.push_back({y,c,r,idx});
   }
   vector<unsigned> rows(data.size());
   for(unsigned i:masks){
     Out w;
     for(auto &e:events){
       if(e.c<0){for(int j=int(e.r)-1;j>=0;--j)w.bypass((e.y>>j)&1);continue;}
       if(e.idx<0){w.regular(e.y,e.r,nullptr);continue;}
       const auto &v=data[e.idx];
       auto &z=prices[i][v.k];++z.regular;
       unsigned tests=0,leaves=0,row=e.r;
       if(i)row=nx::evaluate<true>(group,i,v.k,v.active,v.x,e.r,tests,leaves);
       z.active+=leaves>0;z.trees+=leaves;
       z.change+=row!=e.r;z.tests+=tests;z.maxT=max(z.maxT,tests);
       rows[e.idx]=row;z.nll+=w.regular(e.y,row,nullptr);
     }
     w.finish();
     pricecheck::Read decoder(w.buf);
     for(auto &e:events){
       unsigned y=e.c<0?decoder.fixed(e.r):decoder.regular(e.idx<0?e.r:rows[e.idx]);
       verify(y==e.y,"inverse");
     }
     decoder.end();
     unsigned header[]={i?i:255u,unsigned(w.buf.size())};
     payload.write((char*)header,sizeof(header));payload.write((char*)w.buf.data(),w.buf.size());
   }
   frames++;
 }
 verify(in.peek()==EOF&&bool(payload),"unconsumed");
 stats<<"mask,kind,regular,active,change,tests,max_checks,leaf_reads,range_cost,reg_total,ep_total\n";
 for(auto i:masks)for(int j=0;j<4;++j){auto &z=prices[i][j];stats<<i<<','<<j<<','<<z.regular<<','<<z.active<<','<<z.change<<','<<z.tests<<','<<z.maxT<<','<<z.trees<<','<<setprecision(15)<<z.nll<<','<<regs<<','<<eps<<'\n';}
 cout<<"verified "<<frames<<" frames, "<<masks.size()<<" arms"<<endl;
}
