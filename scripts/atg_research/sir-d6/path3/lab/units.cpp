#include "units.hpp"
int main(int argc,char**argv){
 assert(argc>=2);setup();Transfer<false> net;
 for(auto&p:readPlan("path2/work/locked.list"))if(p.code=="Flux")net.restore(p);
 string name=argv[1];assert(name=="train"||name=="select"||name=="check");
 ifstream src("work/"+name+".txt");Meta m;int count=0;
 ofstream out(string(dir6)+"ticks_"+name+".csv");out<<setprecision(16)<<"i,n,used,regular,resets,raw,host,flux,rowhash\n";
 while(m.next(src)){
  Input a(m);Extra x(m);State state;
  int frames=0,regular=0,live=0;double p=0,b=0,c=0;uint64_t hash=0;
  ofstream user(unitfile(m.id),ios::binary);
  for(unsigned i=0;i<a.n;i++){
   auto&e=a[i];auto&s=x[i];bool start=!i||e.seq!=a[i-1].seq;
   assert(start==bool(s.flag&32));if(start){frames++;state.reset();}
   Atom z{};z.set(e,s);__m256i tail{};
   int q=net.query(state,z,tail);
   int u=e.role==37?512:e.u;
   assert(e.c<1363&&e.role<=37&&e.y<=1&&q<=512);
   unsigned code=e.role==37?1363+ep_site(s.line):e.c;
   assert(code<Events);
   Tick v{uint16_t(code),uint16_t(u),z.r,uint16_t(q),e.y,e.role,s.flag,U(min(255,(int(s.layer)<<5)+(e.extra.quality&31)))};
   user.write((char*)&v,sizeof v);
   net.commit(state,z,tail,e.y);
   hash=hash*11400714819323198485ULL+uint64_t(q);
   regular+=e.role!=37;live+=!z.pass();
   p+=price[u][e.y];b+=price[z.r][e.y];c+=price[q][e.y];
  }
  assert(frames==m.frames&&regular==m.n);user.close();assert(user);
  out<<m.id<<','<<a.n<<','<<live<<','<<regular<<','<<frames<<','<<p<<','<<b<<','<<c<<','<<hash<<'\n';
  if(++count%20==0)cerr<<name<<" "<<count<<endl;
 }
 cerr<<name<<" verified "<<count<<endl;
}
