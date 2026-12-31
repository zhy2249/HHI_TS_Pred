#include "Trace.cpp"
#include "Model.h"
#include "E10Probability.h"
#include "family.h"
#include <iostream>
#include <set>
#include <vector>
#include <cstring>
#include <bits/stdc++.h>
using namespace std;
using namespace cabacmodel;
static void verify(bool ok,const char*what){if(!ok)throw runtime_error(what);}
#include "units.h"
struct BinData{uint16_t c,r,ref[3];int16_t d;int8_t slot;uint8_t id;};
static_assert(sizeof(BinData)==14);
struct X{uint16_t c,raw;uint8_t y,g,k,active,x[62];};
static_assert(sizeof(X)==70);
struct Summary{long long n=0,hit=0,reads=0,changed=0,feedback=0;unsigned peak=0;set<unsigned> used;};
struct Gen:Visitor{
 vector<BinData> bins;vector<size_t> off;size_t i=0;int g=0,outcome=0;ifstream n5;
 Summary st[3][21];
 array<e10::Moment,6> state{};
 int owners[6]={-1,-1,-1,-1,-1,-1};
 vector<int> belongs;Scores w;
 Gen(const string& name):n5(name,ios::binary){verify(bool(n5),"N5 trace");}
 void start()override{if(g==1)off.push_back(bins.size());else verify(i==off.at(outcome),"offset");outcome++;state={};}
 void align()override{throw runtime_error("alignment");}
 void nonterminal()override{throw runtime_error("termination");}
 void regular(const Bin&b)override{
  if(g==1)bins.push_back(BinData{});
  auto&x=bins.at(i++);if(g==1){x.c=b.truth;x.r=b.raw;}else verify(x.c==b.truth&&x.r==b.raw,"different bins");
  int d=b.bias;
  for(unsigned t=0;t<b.size;t++){
   auto v=b.hits[t];verify(v.index<w.size(),"index");d+=v.scale*w[v.index];
  }
  if(g==1)x.ref[0]=b.size?e10::oddsRow(b.raw,clamp(d+48,0,96)):b.raw;
  else if(g==3)x.ref[2]=b.size?e10::oddsRow(b.raw,clamp(d+194,0,384)>>2):b.raw;
  else{
   verify(d>=INT16_MIN&&d<=INT16_MAX,"delta");
   x.d=int16_t(d);x.slot=b.slot;
   int row=b.size?e10::parallel(b.raw,b.slot<0?d:state.at(b.slot).restore(d)):b.raw;
   verify(row>=0&&row<512,"row");x.ref[1]=row;
   if(b.slot>=0)state[b.slot].observe(clamp(d,-24,24),row,b.truth);
   if(!b.size)verify(!b.bias&&b.slot<0&&e10::parallel(b.raw,d)==int(b.raw),"empty");
  }
 }
 void finish(uint64_t,unsigned)override{}
 void load(int group,const string&cmt,const string&fn,const string&own){
  g=group;i=0;outcome=0;
  Reader h(cmt,g);verify(h.seed==e10weights::original(g),"input header");
  w=Model::read(fn).weights(g);
  verify(w.size()==64*tables(g),"weights");
  Sample s{"test","test",1.,cmt,h.input,h.seed};
  visit(s,g,*this);verify(i==bins.size()&&unsigned(outcome)==off.size(),"size");
  ifstream fm(own);belongs.resize(tables(g));
  for(auto &j:belongs)verify(bool(fm>>j),"owners");
 }
 void align_events(const string&fn){
  ifstream ev(fn,ios::binary);auto take=[&](int n){unsigned v=0;verify(bool(ev.read((char*)&v,n)),"event trace");return v;};
  size_t ix=0;
  for(auto s:off){
   verify(s==ix&&take(1)==255,"start");
   for(;;){
    unsigned t=take(1);if(t==254)break;
    if(t>=1&&t<=3){ev.seekg(t==1?48:t==2?42:32,ios::cur);continue;}
    if(t>=64&&t<=96){take((t-64+7)/8);continue;}
    verify(t==0,"tag");unsigned a=take(2),r=take(2),c=a&2047,y=a>>11;
    BinData&b=bins.at(ix++);verify(c<1362&&y==b.c&&r==b.r,"ctx/y/r");b.c=a;
    unsigned kind=0;
    if(st2::family[c]==13){
     X z;verify(bool(n5.read((char*)&z,sizeof z))&&z.c==c&&z.raw==r&&z.y==y&&z.g==5&&z.k<=3,"N5 mismatch");kind=z.k;
    }
    b.id=partid(c,kind);
    if(b.slot>=0){int&k=owners[b.slot];if(k<0)k=st2::family[c];verify(k==st2::family[c],"mixed slots");}
   }
  }
  verify(ix==bins.size()&&ev.peek()==EOF&&n5.peek()==EOF,"trailing events");
 }
};
struct Count:Visitor{
 Gen&x;int j;size_t i=0;
 Count(Gen&v,int group):x(v),j(group){}
 void regular(const Bin&b)override{
  auto&r=x.bins.at(i++);auto&z=x.st[j-1][r.id];z.n++;z.hit+=b.size!=0;z.reads+=b.size;
  z.changed+=r.ref[j-1]!=b.raw;z.peak=max(z.peak,b.size);z.feedback+=b.slot>=0;
  for(unsigned k=0;k<b.size;k++){int n=b.hits[k].index/64;verify(x.belongs[n]==st2::family[r.c&2047],"table crossed family");z.used.insert(n);}
 }
 void start()override{}void nonterminal()override{}void align()override{}void finish(uint64_t,unsigned)override{}
};
int main(int argc,char**argv){
 verify(argc==14,"arguments");
 Gen x(argv[2]);for(int j=1;j<=3;j++)x.load(j,argv[3+j],argv[6+j],argv[9+j]);
 x.align_events(argv[1]);ofstream f(argv[3],ios::binary);f.write((char*)x.bins.data(),x.bins.size()*sizeof(BinData));verify(bool(f),"write");
 ofstream usage(argv[13]);usage<<"group,atom,events,applied,changed,tables_read,peak,feedback,used\n";
 for(int j=1;j<=3;j++){
  ifstream fm(argv[9+j]);x.belongs.resize(tables(j));for(auto&t:x.belongs)verify(bool(fm>>t),"metadata");
  Reader h(argv[3+j],j);Sample s{"test","test",1.,argv[3+j],h.input,h.seed};
  Count z(x,j);visit(s,j,z);
  for(int i=0;i<=20;i++){
   const auto &u=x.st[j-1][i];usage<<j<<','<<i<<','<<u.n<<','<<u.hit<<','<<u.changed<<','<<u.reads<<','<<u.peak<<','<<u.feedback<<',';
   for(auto k:u.used)usage<<k<<" ";
   usage<<'\n';
  }
 }
 cout<<x.bins.size()<<" "<<x.off.size();for(auto q:x.owners)cout<<" "<<q;cout<<endl;
}
