#include "law21.hpp"
#include "link23.hpp"
using namespace try21;
template<int W,int R,bool Var,bool Pack,bool Mean=true>struct Net:link23::Engine<W,R,Var,Pack,Mean>{
 int n=0;const int16_t*aux;
 int query(const Event&e,const Side&s){
  this->secondary=aux[n++];
  return link23::Engine<W,R,Var,Pack,Mean>::query(e,s);
 }
};
template<int W,int R,bool Var,bool Pack=true,bool Mean=true>void test(Study&d,const vector<int16_t>&aux,int k,int sel,ostream&out){
 auto name="path23/work/core"+to_string(sel)+(Pack?"P":"U")+".bin";Net<W,R,Var,Pack,Mean>p;
 p.load18(name,".");p.aux=aux.data();int f=0;Measure w;long long low=0;
 auto h=d.visit(p,[&](auto&u,const Event&e,const Side&s,int fr,int q,int y){
  if(fr!=f){if(f)w.flush();if(fr==3)low=w.total;f=fr;}
  w.post(q,y,fr==1,e.role==37);
 });
 w.flush();assert(w.digest==h&&p.n==d.x.n);
 out<<d.m.id<<','<<k<<','<<sel<<','<<W<<','<<R<<','<<Var<<','<<Pack<<','<<Mean<<','<<h<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<w.ep<<','<<low<<','<<sizeof p<<','<<sizeof p.net<<','<<sizeof p.adapt<<'\n';
}
int main(int argc,char**argv){
 assert(argc==2);string part=argv[1];setup();Split21 signs;signs.init();
 auto list=files(part);vector<string>out(list.size());double st=omp_get_wtime();
 #pragma omp parallel for schedule(dynamic)num_threads(2)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,part);
  run16::Tape tape;tape.load(".",m,d.x,"path16/work/keys/"+pad(m.id));
  ostringstream o;o<<setprecision(17);vector<int16_t>aux(d.x.n);
  for(int k:{0,10,18}){
   if(k){
    ifstream r("path20/work/realloc.bin",ios::binary);
    r.seekg(k*sizeof tape.model[0]);r.read((char*)tape.model[0],sizeof tape.model[0]);assert(r);
   }
   for(size_t j=0;j<d.x.n;j++){
    auto&e=d.x[j];if(e.role==37)continue;
    d.score[j]=tape.score(0,j,st2::family[e.c],e.role);
    aux[j]=signs.read(tape,e,j);
   }
   test<16,1,true>(d,aux,k,42,o);
   test<16,1,true,true,false>(d,aux,k,42,o);
   test<16,1,false>(d,aux,k,6,o);
   test<16,4,false>(d,aux,k,6,o);
   test<8,1,false>(d,aux,k,30,o);
   if(k==0)test<16,1,true,false>(d,aux,k,42,o);
  }
  out[i]=o.str();cerr<<m.id<<" "<<omp_get_wtime()-st<<endl;
 }
 string s="i,base,id,width,period,variable,pack,mean,digest,payload,cost,first,ep,anchor,object,bank,adapt\n";for(auto&v:out)s+=v;
 p5::save5("path23/tables/cross_"+part+".csv",s.data(),s.size());
}
