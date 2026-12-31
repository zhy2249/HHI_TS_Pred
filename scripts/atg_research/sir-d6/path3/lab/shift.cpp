#include "shift.hpp"
int main(int argc,char**argv){
 assert(argc>=2);setup();Transfer<false> net;
 for(auto&p:readPlan("path2/work/locked.list"))if(p.code=="Flux")net.restore(p);
 string name=argv[1];assert(name=="train"||name=="select"||name=="check");
 ifstream src("work/"+name+".txt");Meta m;int count=0;
 ofstream out("path3/tables/shift_"+name+".csv");out<<setprecision(16)<<"i,n,used,regular,resets,raw,host,flux,rowhash\n";
 while(m.next(src)){
  Input a(m);Extra x(m);State state;
  int frames=0,regular=0,live=0;double p=0,b=0,c=0;uint64_t hash=0;
  ofstream user("path3/work/d_"+to_string(m.id)+".bin",ios::binary);
  for(unsigned i=0;i<a.n;i++){
   auto&e=a[i];auto&s=x[i];bool start=!i||e.seq!=a[i-1].seq;
   assert(start==bool(s.flag&32));if(start){frames++;state.reset();}
   Atom z{};z.set(e,s);__m256i tail{};
   int k0=0;int q=net.query(state,z,tail,k0);
   int8_t t=int8_t(k0);int u=e.role==37?512:e.u;
   user.write((char*)&t,1);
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
