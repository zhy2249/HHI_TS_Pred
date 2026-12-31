#include "local11.hpp"
using namespace fit11;
const Config11 cfgs[]={{-1},{},{1,1},{1,2},{1,3},{1,4},{1,5},{2,2},{3,2},{3,3},{3,4},{4,3},{5,4},{3,4,12,24,8,1},{3,4,14,24,8,1},{3,4,10,24,8,1},{3,4,12,96,8,1},{3,4,12,8,8,1},{3,4,12,24,8,1,0}};
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="select"||part=="train");auto list=files(part);
 vector<string> rows(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Input x(m);Extra s(m);auto nodes=node5::readnode(node5::nnfile(m.id));auto rows0=get7<Stamp11>(cache11(m.id),x.n);
  ostringstream out;out<<setprecision(12);Live11 p;p.init();
  for(int z=0;z<int(size(cfgs));z++){
   auto cfg=cfgs[z];size_t n=0;
   double bits[4]{};
   for(size_t j=0;j<x.n;j++){
    auto e=x[j];auto&b=s[j];int y=e.y;e.y^=1;auto&q=rows0[j];
    if(b.flag&32)p.reset();if(n<nodes.size()&&nodes[n].at==j)p.begin(nodes[n++]);
    int r=p.tick(e,b,q,y,cfg);double gain=price[q.row][y]-price[r][y];bits[e.role==37?2:which(e)>=0?1:0]+=gain;
    if(!e.seq)bits[3]+=gain;
   }
   assert(n==nodes.size());out<<m.id<<','<<z<<','<<cfg.kind<<','<<cfg.size<<','<<cfg.tau<<','<<cfg.ridge<<','<<cfg.style<<','<<cfg.lag;
   for(double u:bits)out<<','<<u*100/m.bits;out<<','<<(bits[0]+bits[1]+bits[2])*100/m.bits<<'\n';
  }
  rows[i]=out.str();cerr<<i<<' '<<omp_get_wtime()<<endl;
 }
 string out="i,z,kind,size,tau,ridge,pool,lag,regular,level,ep,first,total\n";for(auto&v:rows)out+=v;
 p5::save5("path11/tables/probe_"+part+".csv",out.data(),out.size());
}
