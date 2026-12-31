// Estimation uses only the public, pre-update history of regular decisions.
// Intervening EP words are represented by their length, not future labels.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <tuple>
using namespace std;
struct Raw{uint16_t ctx,state,range;uint8_t lps,x;};
struct Record { uint16_t c,s;uint8_t x,g,stage,id; };
struct Case {string name; int id; double bits; vector<Record> a;};
vector<Case> dataset(const string& path) {
  vector<Case> result;
  ifstream f(path+"/split.txt");
  string name;int id,frames;
  while(f>>name>>id>>frames){
    if(id>1)continue;
    Case c{name,id,0,{}};
    for(int i=0;i<frames;i++){
      auto base=path+"/windows/"+name+"/"+to_string(i);
      c.bits+=8*double(ifstream(base+".rbsp",ios::binary|ios::ate).tellg());
      ifstream in(base+".ev",ios::binary);
      if(!in)throw runtime_error(base);
      Raw h;
      int n=0,g=0;
      while(in.read((char*)&h,8)){
        if(h.ctx>=65534){++g;continue;}
        c.a.push_back({h.ctx,h.state,h.x,uint8_t(min(g,255)),uint8_t(min(n,255)),uint8_t(i==0)});
        n++;g=0;
      }
    }
    result.push_back(move(c));
  }
  return result;
}
struct Stats{double g=0,h=0;};
inline double clip(double x,double m){return max(-m,min(m,x));}
using Table=unordered_map<uint32_t,Stats>;
struct Test{
  Table s;
  double sum=0;
  double bits=0;
  int wins=0;
};
double nats(double p,int x,double w) {return x*w-log1p(p*expm1(w));}
int main(int argc,char**argv) {
  if(argc!=2)throw runtime_error("screen root");
  auto cases=dataset(argv[1]);
  const vector<string> names={"c","prev","prev_y","prev_y_gap","prev2","prev3","prev4","prev6","prev8","prev12","prev16",
                             "bin4","bin8","prev_y_prev2","prev_class","dif1","state_log","run","recent8","hot","previous32","joint4","cprev2gap"};
  vector<Test> tests(names.size());
  for(auto& data:cases)if(data.id==0) {
    auto& a=data.a;int run=0;uint32_t x=0,hot=0;
    for(int j=0;j<int(a.size());j++){
      const Record v=a[j];
      if(v.stage==0)run=0,x=hot=0;
      if(!v.stage)continue;
      double p=(v.s+.5)/32768;
      auto record=[&](int k,int code) {
        auto& t=tests[k].s[(uint32_t(v.c)<<20)+code];
        t.g+=v.x-p;t.h+=p*(1-p);
      };
      auto lag=[&](int l)->int{return v.stage>=l?a[j-l].c*2+a[j-l].x:2724;};
      int b=lag(1);
      x=x*2+(b&1);
      hot=hot*2+((a[j-1].s>=16384)!=(b&1));
      run=b/2==v.c?run+1:0;
      record(0,0); record(1,b/2); record(2,b); record(3,b*2+(v.g>0));
      int k=4;
      for(int l:{2,3,4,6,8,12,16})record(k++,lag(l));
      record(11,x&15);record(12,x&255);
      record(13,(uint32_t(b)*3072+lag(2))*197u%1048573u);
      record(14,b/32);record(15,min(40,max(-40,b/2-v.c))+40);
      record(16,v.s/2048);record(17,min(run,7));
      record(18,__builtin_popcount(x&255));
      record(19,hot&15);record(20,lag(32));
      record(21,b/2*16+(x&15));record(22,2*lag(2)+(v.g>0));
    }
  }
  for(auto& t:tests)for(auto& [k,h]:t.s) h.g=copysign(log1p(abs(h.g)/(h.h+16)),h.g);
  vector<double> scratch(tests.size());
  for(auto& data:cases)if(data.id==1){
    auto& a=data.a;int run=0;uint32_t x=0,hot=0;
    fill(scratch.begin(),scratch.end(),0);
    for(int j=0;j<int(a.size());j++){
      const Record v=a[j];
      if(v.stage==0)run=0,x=hot=0;
      if(!v.stage)continue;
      double p=(v.s+.5)/32768;
      auto record=[&](int k,int code){
        auto& t=tests[k].s;auto it=t.find((uint32_t(v.c)<<20)+code);
        if(it!=t.end())scratch[k]+=nats(p,v.x,it->second.g);
      };
      auto lag=[&](int l)->int{return v.stage>=l?a[j-l].c*2+a[j-l].x:2724;};
      int b=lag(1);
      x=x*2+(b&1);hot=hot*2+((a[j-1].s>=16384)!=(b&1));
      run=b/2==v.c?run+1:0;
      record(0,0);record(1,b/2);record(2,b);record(3,b*2+(v.g>0));
      int k=4;
      for(int l:{2,3,4,6,8,12,16})record(k++,lag(l));
      record(11,x&15);record(12,x&255);
      record(13,(uint32_t(b)*3072+lag(2))*197u%1048573u);
      record(14,b/32);record(15,min(40,max(-40,b/2-v.c))+40);
      record(16,v.s/2048);record(17,min(run,7));
      record(18,__builtin_popcount(x&255));
      record(19,hot&15);record(20,lag(32));
      record(21,b/2*16+(x&15));record(22,2*lag(2)+(v.g>0));
    }
    for(size_t k=0;k<tests.size();k++){
      auto& u=tests[k];u.sum+=scratch[k]/log(2);u.bits+=data.bits;u.wins+=scratch[k]>0;
    }
  }
  for(size_t k=0;k<tests.size();k++){
    auto& u=tests[k];cout<<names[k]<<" "<<u.s.size()<<" "<<u.sum<<" "<<-u.sum/u.bits*100<<" "<<u.wins<<"\n";
  }
}
