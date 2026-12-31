from core import *
cm=proj/'source/Lib/CommonLib'
src=root.parent/'e10-st2/lab'
inputs=rd(meta/'inputs.json')
assert sha(meta/'catalog.csv')==sha(root.parent/'e10-ma1/metadata/catalog.csv')
lst=[];allq=[]
for k,q in inputs.items():
 ok=rd(root/'traces'/k/'ok.json')
 f=root/'traces'/k/'n1.dat'
 assert sha(f)==ok['digest']and ok['length']%132==0 and ok['md5']==int(q['frames'])
 if q['role']=='fit':lst.append(f'../traces/{k}/n1.dat '+q['config']+'\n')
 allq.append(dict(case=k,role=q['role'],source=q['sha256'],config=q['config'],seq=q['seq'],start=q['start'],frames=q['frames'],qp=q['qp'],n1=ok['length']//132,trace=ok['digest'],frames_ok=ok['md5'],kib=ok['kib']))
assert len(lst)==32 and len(allq)==55
write(tables/'traces.csv',allq);put(meta/'train.lst',''.join(lst))
head='''#include <bits/stdc++.h>
using namespace std;
constexpr int DIM=128, Trees=16, Depth=5, Bins=256;
inline unsigned owner(int i){return i<2?0:i<26?1:i<48?2:i<68?4:i<108?8:16;}
inline void ensure(bool ok,string m){if(!ok)throw runtime_error(m);}
struct Vector{uint8_t x[DIM];};
struct Record{uint8_t active,y;uint16_t r;Vector x;};
static_assert(sizeof(Record)==132);
inline int family(int c){return (c>=10)+(c>=16)+(c>=21);}
'''+(src/'features.h').read_text().split('struct Node {')[0][-0:0]+'''struct Node {'''+(src/'features.h').read_text().split('struct Node {')[1].split('return d;')[0].replace('uint16_t cut','uint8_t cut').replace('sizeof(Node)==4','sizeof(Node)==3').replace('0..99','0..127')+'return d;\n}\n'
# x127 may be used for ordered splits only (255 means terminal).
body=(src/'fit.cpp').read_text();body=body[body.index('constexpr int N='):body.index('int main(){')]
body=body[:body.index('  parse(path')]+'''  ifstream file(path,ios::binary);ensure(bool(file),"source");Record e;
  while(file.read((char*)&e,sizeof(e))){
   const int g=family(e.x.x[0]);ensure(g<4&&e.x.x[0]<25&&e.r<512&&e.y<2,"bad record");auto&v=sampleSet[g];
   int j=totals[i][g]++;
   if(j<cap)v.emplace_back();
   else{j=uniform_int_distribution<int>(0,j)(rng);if(j>=cap)continue;}
   v[base[g]+j]=Sample{e.x,e.r,e.y,uint8_t(e.active|32),uint8_t(i)};
  }
  ensure(!file.gcount(),"incomplete");
'''+body[body.index('  for(int g=0;g<20;g++){\n   tickets'):]
body=body.replace('uint16_t(best.k)','uint8_t(best.k)').replace('run.count!=hist[a].count','j!=127&&run.count!=hist[a].count').replace('(!depth)','(false)').replace('vector<vector<uint16_t>>','vector<vector<uint8_t>>').replace('g<20','g<4').replace('cap=4096','cap=3072')
body+="""
int main(){
 collect();
 vector<Data> bank;for(int j=0;j<4;j++){bank.emplace_back(j);cerr<<sampleSet[j].size()<<" ";}cerr<<endl;
 atomic<int> next{0};
 auto worker=[&](){
  for(;;){
   int i=next++;if(i>=128)return;
   int m=32-i/4,g=i%4;
   Fit f(bank[g],m);
   lock_guard<mutex> guard(loglock);
   cerr<<time(nullptr)<<" "<<m<<" "<<g<<" "<<f.ids.size()<<" "<<f.trees<<" "<<f.nodes.size()<<endl;
  }
 };
 thread th(worker);worker();th.join();
}
"""
put(lab/'fit.cpp',head+body)
put(cm/'N1Odds.h',(src/'odds.h').read_text().replace('namespace st1 {',''))
v=(cm/'N1Odds.h').read_text().strip();assert v.endswith('}');put(cm/'N1Odds.h',v[:-1].strip()+'\n')
print('n1 events',sum(t['n1']for t in allq),'frames',sum(t['frames_ok']for t in allq))
