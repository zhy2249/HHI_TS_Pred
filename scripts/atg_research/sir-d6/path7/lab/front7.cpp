#include "front7.hpp"
using namespace path7;
int main(){
 setup();auto v=files("select");Cut w;w.build();p5::save5("path7/work/Edge4.int", &w,sizeof w);vector<string>out(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(v.size());i++){
  auto&m=v[i];Source z(m);auto a=stream(m);int width=0;
  for(auto&u:z.v)width=max(width,int((u.x+u.w)<<u.channel));
  EdgeCache edges;vector<pair<int,int>> near(z.v.size());
  int left=0,above=0,done=0,hits=0;
  for(int j=0;j<int(z.v.size());j++){
   auto&u=z.v[j];auto&data=z.links[j];
   if(a[u.at].flags&32)edges.reset(width);
   done+=edges.fill(EdgeMini(u));
   auto q=edges.visit(EdgeMini(u),j);near[j]=q;
   assert(q.first<j&&q.second<j);
   left+=data.west!=q.first;above+=data.north!=q.second;
   hits+=(q.first>=0||q.second>=0);
  }
  ostringstream s;s<<setprecision(15);
  for(int type=0;type<=11;type++){
   vector<Word7>memo(z.v.size());Signal sig;Pooler acc;double gain=0;unsigned ch=0,reads=0;
   int rule=type<=1?0:(type-2)%5;bool cascade=type>=7;
   for(int j=0;j<int(z.v.size());j++){
    if(!z.v[j].w)continue;
    auto a=near[j];if(!type)a={z.links[j].west,z.links[j].north};
    sig.merge(memo,a.first,a.second);
    for(unsigned k=z.v[j].at;k<z.end(j);k++){
     auto&e=z.data[k];int t=e.tag;reads+=sig.age[t]!=sig.tick;
     int q=rmap(e.r,sig.value(w,t));
     acc.push(t,cascade?q:e.r,e.y);
     gain+=price[e.r][e.y]-price[q][e.y];ch+=e.r!=q;
    }
    memo[j]=acc.emit(w,rule);
   }
   s<<m.id<<','<<type<<','<<rule<<','<<cascade<<','<<z.v.size()<<','<<hits<<','<<left<<','<<above<<','<<done<<','<<ch<<','<<reads<<','<<gain<<'\n';
  }
  out[i]=s.str();
 }
 ofstream f("path7/tables/front7.csv");
 f<<"i,type,mode,feedback,nodes,hits,left_mismatch,up_mismatch,write,changes,reads,gain\n";
 for(auto&z:out)f<<z;
}
