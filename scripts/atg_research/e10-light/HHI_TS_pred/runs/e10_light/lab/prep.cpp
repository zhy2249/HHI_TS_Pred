#include "boundfit.h"
using namespace fold;
struct TNode {int f,t,l,r,v;};
int main(){
 fs::create_directories("inter/fit");fs::create_directories("inter/dictionary");
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<20;i++){
  const string n=to_string(i);
  auto raw=readall<Record>("fit/"+n+".u16");
  raw.erase(remove_if(raw.begin(),raw.end(),[](const Record&a){return !a.x[2];}),raw.end());
  ifstream f("lab/VRM/"+n+".trees");int nt=0;f>>nt;verify(nt>0,"no trees");
  vector<vector<TNode>> forest(nt);map<int,map<int,int>> axes;
  for(auto &t:forest){
    int sz;f>>sz;t.resize(sz);
    for(auto&v:t){
     f>>v.f>>v.t>>v.l>>v.r>>v.v;
     if(v.f!=65535){verify(v.f==0||v.f==1||v.f==2||(v.f>=176&&v.f<=200)||(v.f>=208&&v.f<=219)||(v.f>=228&&v.f<=232)||(v.f>=238&&v.f<=319),"input restriction");axes[v.f][v.t]++;}
    }
  }
  vector<float> teacher;
  for(auto &a:raw){
    int score=0;
    for(auto &tree:forest){TNode *q=&tree[0];while(q->f!=65535)q=&tree[a.x[q->f]<=q->t?q->l:q->r];score+=q->v;}
    const double s=log((a.x[1]+.5)/(511.5-a.x[1]))+score/4096.;
    teacher.push_back(1/(1+exp(-s)));
  }
  store("inter/fit/"+n+".u16",raw);store("inter/dictionary/"+n+".f32",teacher);
  ofstream out("inter/dictionary/"+n+".tests");
  for(auto&x:axes){vector<pair<int,int>> t;for(auto z:x.second)t.emplace_back(-z.second,z.first);sort(t.begin(),t.end());t.resize(min(size_t(16),t.size()));for(auto z:t)out<<x.first<<" "<<z.second<<"\n";}
  #pragma omp critical
  cout<<i<<" "<<raw.size()<<" "<<axes.size()<<endl;
 }
}
