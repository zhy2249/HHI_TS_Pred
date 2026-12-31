#include "score.h"
struct Rec{uint16_t ry;uint8_t id,attr,data[82];};
static_assert(sizeof(Rec)==86);
int main(int argc,char**argv){
 verify(argc==4,"usage");auto arms=methods(argv[2]);
 struct Pair{int old,in,z,off;};
 vector<Pair> moves;
 for(const auto &q:arms){
  auto &a=q.sets[0],&b=q.sets[1],&c=q.sets[2];
  if(q.id<=3)continue;
  verify(a.size()+b.size()==1&&c.size()==29,"pair");
  int missing=52;while(find(c.begin(),c.end(),missing)!=c.end())missing++;
  int lead=a.empty()?b.front():a.front();verify(lead<52&&missing<82,"range");
  moves.push_back({missing,lead,495-q.c,q.b0+q.b1});
 }
 unsigned n=moves.size();verify(n==1560,"size");
 double price[1024][97];
 for(unsigned i=0;i<1024;i++)for(int d=0;d<97;d++){
  unsigned row=e10::oddsRow(i&511,d);price[i][d]=-log2(double(i&512?row*2+1:1023-2*row)/1024);
 }
 ifstream f(argv[1],ios::binary|ios::ate);size_t sz=f.tellg();f.seekg(0);vector<Rec>d(sz/86);verify(sz%86==0&&bool(f.read((char*)d.data(),sz)),"data");
 size_t start[138]{};for(auto&q:d)start[q.id+1]++;
 partial_sum(start,start+138,start);
 vector<vector<double>> stats(137,vector<double>(n));
 #pragma omp parallel for schedule(dynamic) num_threads(3)
 for(int point=0;point<137;point++){
  double *v=stats[point].data();
  for(size_t j=start[point];j<start[point+1];j++){
   auto&b=d[j];verify(b.attr&4,"incomplete");
   int t[82];int delta=194-495;
   for(int i=52;i<82;i++){t[i]=cell[i][b.data[i]];delta+=t[i];}
   for(int i=0;i<52;i++){int x=b.data[i];t[i]=x==255?0:(i<20?4*cell[i][x]:cell[i][x]);}
   const auto*p=price[b.ry];double anchor=p[clamp(delta,0,384)>>2];
   for(int i=0;i<52;i++){
    int add=t[i];if(i>=20&&b.data[i]!=255)add=e10::floor2(1477*(add-moves[30*i].off)+512,10);
    int z=delta+add;
    for(int k=0;k<30;k++){
     auto&m=moves[30*i+k];int h=clamp(z+m.z-t[52+k],0,384)>>2;
     v[30*i+k]+=p[h]-anchor;
    }
   }
  }
 }
 ofstream out(argv[3],ios::binary);
 for(auto&v:stats)out.write((char*)v.data(),v.size()*8);
}
