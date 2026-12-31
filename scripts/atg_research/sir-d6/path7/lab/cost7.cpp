#include "fusion7.hpp"
#include "links7.hpp"
using namespace d6;
using namespace edge7;
struct Cash{int n=0,changed=0,extra=0,read=0,reached=0;double save=0,first=0,follow=0;};
int main(int argc,char**argv){
 assert(argc==3);setup();string root=argv[1];bool panel=string(argv[2])=="ctc";int n=panel?44:35;
 vector<Meta>v;ifstream f("work/check.txt");Meta a;while(a.next(f))v.push_back(a);
 assert(int(v.size())==n);vector<string>out(n);
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int j=0;j<n;j++){
  auto&m=v[j];Input x(m);Extra w(m);string z=to_string(m.id);z=string(3-z.size(),'0')+z;
  auto nodes=node5::readnode(root+"/path5/work/"+(panel?"ctc/"+z+"/node":"nodes/"+z)+"/node.data");
  d6::Forecast<true> base; base.load(root);Fusion<2,0,true,false,true> e;e.load(root,2048);
  int mark=0,assign=0,published=0,terms=0,slots=0,hit=0,high=0,gmax=0,wide=0;uint64_t prev=0,next=0;
  Cash c[size7]{};
  for(size_t k=0;k<x.n;k++){
   auto t=x[k];int y=t.y;t.y^=1;auto&s=w[k];
   if(s.flag&32){base.reset();e.reset();}
   if(mark<int(nodes.size())&&nodes[mark].at==k){
    auto&p=nodes[mark++];
    if(e.edge.pos.w&&e.edge.n&&!e.edge.pos.covers(p)){
     published++;terms+=e.edge.n;slots+=(e.edge.pos.w+e.edge.pos.h)>>(2-e.edge.pos.ch);
    }
    wide=max(wide,int(p.x+p.w)<<p.channel);assign+=!!p.w;
    base.begin(p);e.begin(p);if(p.w){
     auto&b=e.edge.merged;hit+=b[0]||b[1]||b[2]||b[3];
    }
   }
   int u=base.query(t,s);int r=e.query(t,s);auto&b=c[e.t];
   b.n++;b.changed+=u!=r;b.extra+=(r!=512)-(u!=512);
   double g=price[u][y]-price[r][y];b.save+=g;if(t.seq)b.follow+=g;else b.first+=g;
   if(e.edge.pos.w){
    b.reached++;
    b.read+=(e.t<37||e.t>=39)&&!e.edge.count[e.t];
   }
   prev=prev*11400714819323198485ULL+u;next=next*11400714819323198485ULL+r;
   e.commit(y);base.commit(y);
   high=max(high,int(e.edge.count[e.t]));gmax=max(gmax,abs(e.edge.sum[e.t]));
  }
  assert(mark==int(nodes.size()));
  ostringstream l;l<<setprecision(16);
  for(int t=0;t<size7;t++){
   auto&b=c[t];
   l<<m.id<<','<<t<<','<<b.n<<','<<b.changed<<','<<b.extra<<','<<b.read<<','<<b.reached<<','<<b.save<<','<<b.first<<','<<b.follow<<','<<assign<<','<<published<<','<<terms<<','<<slots<<','<<hit<<','<<high<<','<<gmax<<','<<wide<<','<<sizeof(e)<<','<<prev<<','<<next<<'\n';
  }
  out[j]=l.str();
 }
 ofstream o(root+"/path7/tables/cost_"+argv[2]+".csv");
 o<<"id,task,n,changed,extra,read,reached,saved,initial,follow,nodes,published,terms,slots,hit,max_n,max_g,width,object,foldhash,edgehash\n";
 for(auto&z:out)o<<z;
}
