from core import *
n1=p/'e10-n1'
prior=(n1/'lab/fitb.cpp').read_text()
q='''#include <bits/stdc++.h>
using namespace std;
constexpr int DIM=62,Bins=256;
int task,Trees,Depth;
int owner(int idx){return idx<2?0:1<<((idx-2)/12);}
inline void ensure(bool b,const string&s){if(!b)throw runtime_error(s);}
struct Vector {uint8_t x[DIM];};
struct Record{uint16_t c,r;uint8_t y,g,k,active;Vector x;};
static_assert(sizeof(Record)==70);
'''+prior[prior.index('struct Node {'):prior.index('constexpr int N=')]
q+='''constexpr int N=137;
struct Sample{Vector x;uint16_t r;uint8_t y,mask,stream;};
static vector<Sample> sampleSet[4];
static int totals[N][4],tickets[N][4];static bool ra[N];
mutex loglock;
void collect(){
 ifstream ls("../metadata/train"+to_string(task)+".lst");
 string file;int i=0,z;
 while(ls>>file>>z){
  ensure(i<N,"wrong sample count");ra[i]=z;
  for(int g=0;g<4;g++)ls>>totals[i][g];
  ifstream f(file,ios::binary);ensure(bool(f),"missing trace");
  Record t;
  while(f.read((char*)&t,sizeof t)){
   ensure(t.k<4&&t.r<=511&&t.g==task&&t.y<=1,"bad record");
   sampleSet[t.k].push_back(Sample{t.x,t.r,t.y,uint8_t(t.active|32),uint8_t(i)});
   ++tickets[i][t.k];
  }
  ensure(!f.gcount(),"end");
  for(int g=0;g<4;g++)ensure(tickets[i][g]==min(totals[i][g],4096),"count");
  ++i;
 }
 ensure(i==N,"expected 137");
}
'''
q+=prior[prior.index('struct Cell{'):prior.index('int main(){')]
q=q.replace('if(owner(j)?!(owner(j)&m):(false))continue;', '''const int src=owner(j);
   if(src&&!(src&m))continue;
   if(task==6 && src && src<8 && src!=(1<<g))continue;
   if(task==3 && g==3 && src==4)continue;''')
q=q.replace('if(size<2)continue;', 'if(size<2)continue;').replace('ofstream out("../models/"+to_string(m)', 'ofstream out("../models/"+to_string(task)+"_"+to_string(m)').replace("out<<a.cut<<", "out<<int(a.cut)<<")
q=q.replace('mass[ra[j]]+=factor[j];ids.push_back(i);','mass[ra[j]]+=factor[j];ids.push_back(i);')
q+='''
int main(int argc,char**argv){
 ensure(argc==2,"task");
 task=stoi(argv[1]);Trees=task==5?5:10;Depth=task==5?3:4;
 collect();
 int kmax=task==2?1:task==3||task==5?4:3;
 vector<Data> bank;for(int g=0;g<kmax;g++)bank.emplace_back(g);
 vector<pair<int,int>> jobs;
 int mx=task<=3?15:31;
 for(int m=mx;m>=1;m--)for(int g=0;g<kmax;g++){
  if(task==3&&g==3&&m!=15)continue;
  if(task==6&&!(m&((1<<g)|8|16)))continue;
  jobs.push_back({m,g});
 }
 for(int g=0;g<kmax;g++)if(task!=3||g!=3)jobs.push_back({32,g});
 atomic<int> next{0};
 auto worker=[&](){
  for(;;){
   unsigned ix=next++;if(ix>=jobs.size())return;
   auto [m,g]=jobs[ix];
   Fit f(bank[g],m);
   lock_guard<mutex> guard(loglock);
   cerr<<time(nullptr)<<" "<<task<<" "<<m<<" "<<g<<" "<<sampleSet[g].size()<<" "<<f.ids.size()<<" "<<f.trees<<" "<<f.nodes.size()<<endl;
  }
 };
 thread th(worker);worker();th.join();
}
'''
put(lab/'fit.cpp',q)

