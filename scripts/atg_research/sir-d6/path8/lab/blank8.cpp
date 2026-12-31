#include "relay8.hpp"
#include "route8.hpp"
#include "bare8.hpp"
using namespace path8;
using namespace path7;
int main(int argc,char**argv){
 assert(argc==2);string key=argv[1];assert(key=="train"||key=="select");
 auto a=files(key);setup();auto grams=make_unique<Linear[]>(4);
 vector<string>rows(a.size());
 #pragma omp parallel for schedule(static) num_threads(2)
 for(int thread=0;thread<2;thread++){
  auto&each=grams[thread*2];auto&path=grams[thread*2+1];
  for(size_t j=thread;j<a.size();j+=2){
   auto&m=a[j];Input x(m);Extra side(m);auto nodes=node5::readnode(node5::nnfile(m.id));
   auto old=get7<fee8::Word>("path8/work/"+to_string(m.id)+".w",x.n);
   Probe8<2,0,true,false,true> model;model.load(".",2048);int k=0;
   int sums=0,curv=0,b=0,keys[Key],saved[Key],tag=-1;uint64_t hash=0;
   vector<uint16_t>base(x.n);
   double spent=0,original=0;
   for(size_t i=0;i<x.n;i++){
    auto e=x[i];int y=e.y;e.y^=1;auto&s=side[i];
    if(s.flag&32){assert(b==0);model.reset();each.reset();path.reset();}
    if(k<int(nodes.size())&&nodes[k].at==i)model.begin(nodes[k++]);
    int r=model.query(e,s);auto&t=model.word;
    if(!t.pass()){
     int d=innovation(r,y),p=r==512?512:2*r+1,h=p*(1024-p);
     for(int j=0;j<Key;j++)keys[j]=get8(t,j,e);
     if(key=="train")each.pulse(keys,model.t,d,h,1);
     if(!b){copy_n(keys,Key,saved);tag=target(t,model.t,true);}
     assert(tag==target(t,model.t,true));
     sums+=d;curv+=h;b++;
     if(!y||t.kind!=1||s.val[12]==7){
      if(key=="train")path.pulse(saved,tag,sums,curv,b);
      sums=curv=b=0;tag=-1;
     }
    }else assert(!b);
    model.commit(y);
    assert(bool(b)==model.hist.ongoing);
    original+=price[old[i].q][y];spent+=price[r][y];hash=hash*11400714819323198485ULL+r;base[i]=r;
   }
   assert(b==0&&size_t(k)==nodes.size());
   p5::save5("path8/work/"+to_string(m.id)+".plain",base.data(),base.size()*sizeof(uint16_t));
   ostringstream o;o<<setprecision(16)<<m.id<<','<<x.n<<','<<spent<<','<<original<<','<<hash<<'\n';rows[j]=o.str();
   if(j%8==0)cerr<<j<<" "<<omp_get_wtime()<<'\n';
  }
 }
 if(key=="train"){
  ofstream g("path8/tables/response8.csv");g<<"scope,t,key,layout,slots,n,g,h\n"<<setprecision(16);
  for(int c=0;c<2;c++)for(int t=0;t<Roles;t++)for(int j=0;j<path8::N;j++){
   auto&u=grams[c].loss[t][j];auto&v=grams[c+2].loss[t][j];
   g<<c<<','<<t<<','<<j/6<<','<<j%6<<','<<slots(j%6)<<','<<u.n+v.n<<','<<(u.g+v.g)/1024.<<','<<(u.h+v.h)/1048576.<<'\n';
  }
 }
 ofstream o("path8/tables/blank_"+key+".csv");o<<"i,n,cost,original,hash\n";for(auto&r:rows)o<<r;
}
