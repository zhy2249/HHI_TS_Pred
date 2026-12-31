#include "Trace.cpp"
#include "Training.h"
#include "Zero.h"
#include "E10Probability.h"
#include "family.h"
#include <iostream>
#include <iomanip>
#include <sstream>
#include <algorithm>
#include <cstring>
#include <cmath>
#include <map>
using namespace std;
using namespace cabacmodel;
struct Raw{unsigned v,lps;};
#include "writer.inc"
static void verify(bool t,const char*s){if(!t)throw runtime_error(s);}
#include "read.inc"
struct Ev{unsigned y;int family,n;uint16_t r[70];};
struct Stats{long long events=0,hits=0,applied=0,cal=0,changed=0,tests=0;int peak=0;};
struct Arm{
 int id,scope;
 Scores w;
 array<e10::Moment,6> state{};
 Stats counts[20];
 int predict(unsigned group,const Bin&b,int d,int g,unsigned comparisons){
  auto &s=counts[g];s.events++;
  if(!(scope&(1<<g))||!b.size)return b.raw;
  bool plain=id==66||id==67;bool only=id==68;
  s.hits+=only?0:b.size;s.applied++;s.tests+=only?0:comparisons;
  s.peak=max(s.peak,only?0:int(b.size));
  unsigned r=b.raw;
  if(group==1)r=e10::oddsRow(r,clamp(48+d,0,96));
  else if(group==3)r=e10::oddsRow(r,clamp(194+d,0,384)>>2);
  else{
    if(only)d=0;
    bool active=b.slot>=0&&!plain;
    r=e10::parallel(r,active?state[b.slot].restore(d):d);
    if(active){state[b.slot].observe(clamp(d,-24,24),r,b.truth);s.cal++;}
  }
  if(r>511)throw runtime_error("invalid W1 row");
  s.changed+=r!=b.raw;
  return r;
 }
};
struct Engine final:Visitor{
 unsigned group;vector<uint8_t> trace;size_t pos=0;vector<Ev> vals;ofstream file;
 vector<Arm> arms;int ng=0,own[354]{},sowner[6]{},frames=0;
 int residue[71][354]{};
 const Scores base;
 Engine(unsigned gg,const string&trace0,const string&plan,const string&dest,const string&dir):group(gg),file(dest,ios::binary),base(Model().weights(gg)){
  ifstream v(trace0,ios::ate|ios::binary);verify(bool(v),"trace");
  trace.resize(v.tellg());v.seekg(0);v.read((char*)trace.data(),trace.size());verify(bool(v),"read");
  ifstream fs(dir+"/../metadata/"+to_string(group)+"_families.txt");
  for(unsigned j=0;j<tables(group);j++)verify(bool(fs>>own[j]),"family index");
  fill_n(sowner,6,-1);
  ifstream masks(dir+"/../metadata/"+to_string(group)+"_restriction.txt");
  int id,scope;
  while(masks>>id)for(unsigned j=0;j<tables(group);j++)verify(bool(masks>>residue[id][j]),"keep");
  ifstream opts(plan);
  while(opts>>id>>scope){
   Arm a{};a.id=id;a.scope=scope;
   if(id>=50&&id!=66&&id!=68){
    auto path=dir+"/"+to_string(group)+"_"+to_string(id==67?58:id)+".inl";
    a.w=Model::read(path).weights(group);
    for(unsigned j=0;j<tables(group);j++)for(int b=0;b<64;b++){
     int mask=residue[id==67?58:id][j];
     verify(a.w[64*j+b]==a.w[64*j+(b&mask)],"address restriction");
    }
   }
   arms.push_back(move(a));
  }
  ng=int(arms.size());verify(ng>0&&ng<70,"arms");
 }
 uint32_t fetch(unsigned bytes){
  if(pos+bytes>trace.size()||bytes>4)throw runtime_error("truncated");
  uint32_t u=0;memcpy(&u,trace.data()+pos,bytes);pos+=bytes;return u;
 }
 unsigned epbits=0;
 void start()override{
  verify(fetch(1)==255,"reset");epbits=0;
  for(auto &a:arms)a.state={};vals.clear();
 }
 void align()override{throw runtime_error("alignment unsupported");}
 void nonterminal()override{throw runtime_error("stop unsupported");}
 void next(){
  for(;;){
   unsigned t=fetch(1);
   if(t==1||t==2||t==3){pos+=(t==1?48:t==2?42:32);continue;}
   if(t>=64&&t<=96){
    int n=t-64;
    vals.emplace_back();auto&e=vals.back();e.family=64;e.n=n;e.y=fetch((n+7)/8);epbits+=n;continue;
   }
   --pos;return;
  }
 }
 void regular(const Bin&b)override{
  next();verify(fetch(1)==0,"regular tag");
  unsigned v=fetch(2),raw=fetch(2),c=v&2047;
  verify(c<1362&&raw==b.raw&&b.truth==(v>>11),"different input path");
  int g=st2::family[c];
  if(b.slot>=0){
   int&f=sowner[b.slot];if(f<0)f=g;verify(f==g,"mixed feedback slot");
  }
  vals.emplace_back();auto&e=vals.back();e.y=b.truth;e.family=g;e.r[0]=raw;
  int d0=b.bias;
  for(unsigned j=0;j<b.size;j++){
   auto&i=b.hits[j];verify(own[i.index/64]==g,"cross-family score");
   d0+=int(i.scale)*int(base[i.index]);
  }
  for(int i=0;i<ng;i++){
   Arm &a=arms[i];int d=d0,comparisons=6*b.size;
   if(!a.w.empty()&&(a.scope>>g&1)){
    d=b.bias;comparisons=0;
    for(unsigned j=0;j<b.size;j++){
     auto&h=b.hits[j];d+=int(h.scale)*int(a.w[h.index]);
     comparisons+=__builtin_popcount(unsigned(residue[a.id==67?58:a.id][h.index/64]));
    }
   }
   e.r[i+1]=a.predict(group,b,d,g,comparisons);
   if(a.id==0&&e.r[i+1]!=b.predicted)throw runtime_error("not M1");
  }
 }
 void finish(uint64_t n,unsigned bytes)override{
  next();verify(fetch(1)==254&&epbits==n,"end");
  for(int i=0;i<=ng;i++){
   Out w;
   for(auto &e:vals)if(e.family==64){for(int j=e.n-1;j>=0;j--)w.bypass((e.y>>j)&1);}
     else w.regular(e.y,e.r[i],nullptr);
   w.finish();
   verify(i||w.buf.size()==bytes,"baseline");
   pricecheck::Read check(w.buf);
   for(const auto&e:vals)if(e.family==64){if(check.fixed(e.n)!=e.y)throw runtime_error("ep");}
    else if(check.regular(e.r[i])!=e.y)throw runtime_error("reg");
   check.end();
   unsigned head[2]={i?unsigned(arms[i-1].id):255u,unsigned(w.buf.size())};
   file.write((char*)head,sizeof head);file.write((char*)w.buf.data(),w.buf.size());
  }
  frames++;
 }
 void output(string dst){
  verify(pos==trace.size()&&bool(file),"not done");
  ofstream out(dst);out<<"id,family,regular,applied,changed,feedback,reads,comparisons,max_reads\n";
  for(const auto &a:arms)for(int g=0;g<20;g++){
    auto&s=a.counts[g];
    out<<a.id<<','<<g<<','<<s.events<<','<<s.applied<<','<<s.changed<<','<<s.cal<<','<<s.hits<<','<<s.tests<<','<<s.peak<<'\n';
  }
  cout<<"verified "<<frames<<" frames "<<ng+1<<" profiles slots";
  for(auto i:sowner)cout<<" "<<i;cout<<endl;
 }
};
int main(int argc,char**argv){
 verify(argc==8,"group cmt trace plan output csv models");
 unsigned group=stoi(argv[1]);Engine e(group,argv[3],argv[4],argv[5],argv[7]);
 cabacmodel::Reader scan(argv[2],group);
 verify(scan.seed==e10weights::original(group),"seed");
 Sample sample{"test","test",1.,argv[2],scan.input,scan.seed};
 visit(sample,group,e);e.output(argv[6]);
}
