#include "Trace.cpp"
#include <map>
#include <filesystem>
#include <iostream>
#include <algorithm>
#include <cstring>
using namespace std;using namespace cabacmodel;
constexpr unsigned limit=32768;
struct Point {uint16_t word; uint8_t key[32];};
struct Store {vector<Point>data;unsigned seen=0,state=1;};
struct Compact final:Visitor{
 map<unsigned,Store> set0;
 uint64_t count=0,valid=0,frames=0;
 unsigned seed;
 explicit Compact(unsigned x):seed(x){}
 void start() override {}
 void align() override{throw runtime_error("align");}
 void nonterminal() override{throw runtime_error("nonterminal");}
 void finish(uint64_t,unsigned) override{frames++;}
 void regular(const Bin&h) override{
   count++;
   if(!h.size)return;
   valid++;
   unsigned f=h.hits[0].index/64;
   auto &s=set0[f];unsigned j=s.seen++;
   if(!j)s.state=seed+73*f+833;
   if(j>=limit){
    auto &x=s.state;x^=x<<13;x^=x>>17;x^=x<<5;
    j=unsigned((uint64_t(x)*(j+1))>>32);if(j>=limit)return;
   }else s.data.emplace_back();
   auto &q=s.data[j];q.word=h.raw+512*h.truth+1024*h.size;
   for(unsigned k=0;k<h.size;k++){
    if(f+k!=h.hits[k].index/64)throw runtime_error("bad span");
    q.key[k]=h.hits[k].index%64;
   }
 }
};
int main(int argc,char**argv){
 require(argc==6,"usage");unsigned g=stoi(argv[1]);Reader r(argv[2],g);
 require(r.seed==e10weights::original(g),"weight identity");
 Sample a{"train","mix",1.,argv[2],r.input,r.seed};Compact c(stoul(argv[4]));
 visit(a,g,c);require(c.frames==stoul(argv[5]),"frame count");
 std::filesystem::create_directories(argv[3]);
 cout<<"first,events,kept,active,regular,frames\n";
 for(auto&[i,v]:c.set0){
  ofstream w(string(argv[3])+"/"+to_string(i)+".dat",ios::binary);
  for(auto&q:v.data)w.write((char*)&q,2+(q.word>>10));
  w.close();require(bool(w),"write");cout<<i<<','<<v.seen<<','<<v.data.size()<<','<<c.valid<<','<<c.count<<','<<c.frames<<'\n';
 }
}
