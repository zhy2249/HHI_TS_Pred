#include "view9.hpp"
using namespace future9;
int main(int argc,char**argv){
 setup();assert(argc==2);string part=argv[1];assert(part=="train"||part=="select");
 auto a=files(part);auto bank=make_unique<Sweep[]>(2);vector<string>log(a.size());
 #pragma omp parallel for num_threads(2) schedule(static)
 for(int slot=0;slot<2;slot++){
  Actors p;p.load(".");vector<View>tape;
  for(size_t j=slot;j<a.size();j+=2){
   auto&m=a[j];Input x(m);Extra side(m);auto pos=node5::readnode(node5::nnfile(m.id));
   size_t n=0;uint64_t hash=0;int frame=0,steps=0,units=0;
   double cost=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];int bit=e.y;e.y^=1;
    auto&s=side[i];
    if(s.flag&32){
     bank[slot].add(tape,p.net);tape.clear();p.reset();frame++;
    }
    if(n<pos.size()&&pos[n].at==i)p.begin(pos[n++]);
    int r=p.query(e,s);bool use=!p.word.pass();if(use){
     tape.emplace_back();tape.back().set(p,r,bit);steps++;units+=tape.back().id>=0;
    }
    p.commit(bit);hash=hash*11400714819323198485ULL+r;cost+=price[r][bit];
    if(use)assert(p.hist.ongoing==(tape.back().id<0));
   }
   bank[slot].add(tape,p.net);tape.clear();assert(n==pos.size()&&frame==m.frames);
   ostringstream s;s<<setprecision(16)<<m.id<<','<<x.n<<','<<steps<<','<<units<<','<<frame<<','<<hash<<','<<cost<<'\n';log[j]=s.str();
   if(j%8==0)cerr<<j<<' '<<omp_get_wtime()<<'\n';
  }
 }
 ofstream f("path9/tables/observed_"+part+".csv");f<<"i,n,active,paths,frames,digest,cost\n";for(auto&l:log)f<<l;
 for(int slot=0;slot<2;slot++)p5::save5("path9/work/obs_"+part+to_string(slot)+".f64",bank[slot].stats,sizeof bank[slot].stats);
}
