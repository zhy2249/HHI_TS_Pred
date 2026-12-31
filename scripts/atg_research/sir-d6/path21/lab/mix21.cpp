#include "model21.hpp"
#include "law21.hpp"
using namespace try21;
template<int F>struct Mixed:joint21::Engine<F,1>{
 size_t position=0;const int16_t*sum2=nullptr;
 inline int query(const Event&e,const Side&s){
  this->secondary=sum2[position++];
  return joint21::Engine<F,1>::query(e,s);
 }
};
template<class Model>void charge(Study&d,vector<int16_t>&aux,int k,int id,ostream&out){
 Model p;
 if constexpr(is_same_v<Model,direct18::Wave>)p.prepare(".");
 else{
  p.sum2=aux.data();p.load18("path21/work/ctrl"+to_string(id)+".data",".");
 }
 int frame=0;Measure w;
 auto h=d.visit(p,[&](auto&u,const Event&e,const Side&,int f,int q,int y){
  if(f!=frame){if(frame)w.flush();frame=f;}w.post(q,y,f==1,e.role==37);
 });
 w.flush();assert(w.digest==h);
 out<<d.m.id<<','<<k<<','<<id<<','<<h<<','<<w.total<<','<<w.cost<<','<<w.first<<','<<w.ep<<'\n';
}
int main(){
 setup();Split21 signs;signs.init();auto list=files("select");vector<string>out(list.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,"select");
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
   charge<direct18::Wave>(d,aux,k,-1,o);
   charge<Mixed<0>>(d,aux,k,1,o);
   charge<Mixed<1>>(d,aux,k,5,o);
   charge<Mixed<2>>(d,aux,k,9,o);
  }
  out[i]=o.str();cerr<<m.id<<endl;
 }
 string s="i,model,idx,hash,payload,cost,first,ep\n";for(auto&v:out)s+=v;
 save21("mix",s);
}
