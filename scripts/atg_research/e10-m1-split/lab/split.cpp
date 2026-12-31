// Direct decomposition of frozen M1 lookup tables. Standalone verifier, no learning.
#include "Trace.cpp"
#include "Model.h"
#include "E10Probability.h"
#include "family.h"
#include <iostream>
#include <algorithm>
#include <cstring>
#include <array>
using namespace std;
using namespace cabacmodel;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool t,const char*s){if(!t)throw runtime_error(s);}
#include "read.inc"
constexpr int owner[20]={1,1,2,6,6,6,7,7,7,3,4,7,7,5,7,7,7,7,7,7};
struct Unit{
 array<e10::Moment,6> st{};
 array<int,354> offset{};
 Scores flat;
 Unit(){offset.fill(-1);}
 void install(int j,const Scores&w){
  verify(offset.at(j)==-1,"duplicate table");
  offset[j]=int(flat.size());flat.insert(flat.end(),w.begin()+64*j,w.begin()+64*(j+1));
 }
 int score(const Bin&b)const{
  int d=b.bias;
  for(unsigned j=0;j<b.size;j++){
   const auto&h=b.hits[j];int i=offset.at(h.index/64);verify(i>=0,"other block");
   d+=int(h.scale)*int(flat.at(i+(h.index&63)));
  }
  return d;
 }
 unsigned map(int group,int d,const Bin&b){
  if(!b.size)return b.raw;
  if(group==1)return e10::oddsRow(b.raw,clamp(48+d,0,96));
  if(group==3)return e10::oddsRow(b.raw,clamp(194+d,0,384)>>2);
  auto r=e10::parallel(b.raw,b.slot>=0?st.at(b.slot).restore(d):d);
  if(b.slot>=0) st.at(b.slot).observe(clamp(d,-24,24),r,b.truth);
  return r;
 }
};
bool equalstate(const e10::Moment&a,const e10::Moment&b){return a.b==b.b&&a.w==b.w&&a.sum==b.sum&&a.dot==b.dot&&a.n==b.n;}
struct Stats{uint64_t events=0,applied=0,changed=0,hits=0,fb=0,peak=0;};
struct Symbol{int family;unsigned raw,y,flat,part,split;};
struct Profile{int id;unsigned mask,route;};
struct Check final:Visitor{
 const unsigned g;const Scores w;
 Unit whole;array<Unit,20> one;array<Unit,8> seven;
 array<Stats,20> stat{};
 array<int,6>slot;
 vector<Profile> profiles;
 vector<Symbol> syms;
 vector<uint8_t> trace;
 unsigned ep=0;size_t cursor=0;int frames=0;ofstream packed;
 Check(unsigned v,const string& file,const string&families,const string&plan,const string&out):g(v),w(Model().weights(v)),packed(out,ios::binary){
  ifstream f(file,ios::binary|ios::ate);verify(f&&f.tellg()<160*1024*1024,"bad events file");trace.resize(f.tellg());
  f.seekg(0);verify(bool(f.read((char*)trace.data(),trace.size())),"short events input");
  ifstream fm(families);verify(w.size()==64*tables(g),"model length");
  for(unsigned j=0;j<tables(g);j++){
   int h;verify(bool(fm>>h)&&h>=0&&h<20,"family");one[h].install(j,w);seven[owner[h]].install(j,w);whole.install(j,w);
  }
  int x;verify(!(fm>>x),"trailing family");
  slot.fill(-1);ifstream p(plan);
  Profile q;while(p>>q.id>>q.mask>>q.route)profiles.push_back(q);
  verify(profiles.size()>3&&profiles[0].id==255,"plan");
 }
 unsigned get(int n){
  unsigned v=0;verify(n>=0&&n<=4&&cursor+n<=trace.size(),"trace end");memcpy(&v,&trace[cursor],n);cursor+=n;return v;
 }
 void start()override{
  verify(get(1)==255,"start");syms.clear();ep=0;whole.st={};
  for(auto&v:one)v.st={};for(auto&v:seven)v.st={};
 }
 void align()override{throw runtime_error("align unsupported");}
 void nonterminal()override{throw runtime_error("premature termination");}
 void more(){
  for(;;){
   unsigned t=get(1);
   if(t==1||t==2||t==3){cursor+=t==1?48:t==2?42:32;continue;}
   if(t>=64&&t<=96){
    unsigned n=t-64;syms.push_back({-1,n,get((n+7)/8),0,0,0});ep+=n;continue;
   }
   --cursor;return;
  }
 }
 void regular(const Bin&b)override{
  more();verify(get(1)==0,"tag");
  unsigned word=get(2),r=get(2),c=word&2047;
  verify(c<1362&&r==b.raw&&(word>>11)==b.truth,"misaligned CMT/ST2 path");
  int family=st2::family[c],k=owner[family];
  if(b.slot>=0){
   int&s=slot.at(b.slot);if(s<0)s=family;verify(s==family,"feedback shared across families");
  }
  int a=whole.score(b),u=one[family].score(b),v=seven[k].score(b);
  verify(a==u&&u==v,"score differs");
  unsigned all=whole.map(g,a,b),x=one[family].map(g,u,b),z=seven[k].map(g,v,b);
  verify(all==b.predicted&&all==x&&x==z&&all<512,"probability mismatch");
  if(b.slot>=0){
   int j=b.slot;
   verify(equalstate(whole.st[j],one[family].st[j])&&equalstate(whole.st[j],seven[k].st[j]),"feedback state differs");
  }
  auto&h=stat[family];++h.events;h.applied+=b.size!=0;h.changed+=all!=r;h.hits+=b.size;h.fb+=b.slot>=0;h.peak=max<uint64_t>(h.peak,b.size);
  syms.push_back({family,r,b.truth,all,x,z});
 }
 void finish(uint64_t n,unsigned bytes)override{
  more();verify(get(1)==254&&ep==n,"frame end");
  for(auto m:profiles){
   auto row=[&](const Symbol&e){return !(m.mask>>e.family&1)?e.raw:m.route==1?e.part:m.route==2?e.split:e.flat;};
   Out w;
   for(auto&e:syms){
    if(e.family==-1){for(int i=int(e.raw)-1;i>=0;i--)w.bypass((e.y>>i)&1);}
    else w.regular(e.y,row(e),nullptr);
   }
   w.finish();
   if(m.id==255)verify(bytes==w.buf.size(),"Current size");
   pricecheck::Read d(w.buf);
   for(auto&e:syms)verify((e.family==-1?d.fixed(e.raw):d.regular(row(e)))==e.y,"integer inverse error");
   d.end();unsigned meta[]={unsigned(m.id),unsigned(w.buf.size())};
   packed.write((const char*)meta,sizeof(meta));packed.write((const char*)w.buf.data(),w.buf.size());
  }
  ++frames;
 }
 void dump(const string&fn){
  verify(cursor==trace.size()&&packed.good(),"trailing trace");
  ofstream out(fn);out<<"family,part,tables,events,applied,changed,hits,feedback,peak\n";
  for(int j=0;j<20;j++){
   auto &s=stat[j];out<<j<<','<<owner[j]<<','<<one[j].flat.size()/64<<','<<s.events<<','<<s.applied<<','<<s.changed<<','<<s.hits<<','<<s.fb<<','<<s.peak<<'\n';
  }
  cout<<"passed "<<frames<<" frames "<<profiles.size()<<" streams slots";
  for(int j:slot)cout<<" "<<j;cout<<endl;
 }
};
int main(int argc,char**argv){
 verify(argc==8,"group cmt events families spec payload costs");
 int g=stoi(argv[1]);Check engine(g,argv[3],argv[4],argv[5],argv[6]);
 Reader header(argv[2],g);verify(header.seed==e10weights::original(g),"unexpected weights");
 Sample p{"test","test",1.,argv[2],header.input,header.seed};visit(p,g,engine);engine.dump(argv[7]);
}

