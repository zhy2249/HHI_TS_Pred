#include "runtime.hpp"
#include <omp.h>
int precision(){
 ifstream src("path3/work/J16_0_6.bin",ios::binary);
 Model m(2);for(auto&v:m.x)src.read((char*)&v,sizeof(Vec));assert(src);
 for(int k=baseRead;k<baseWrite;k++)for(float&v:m.x[k].z)v*=1.f/.75f;
 IntModel integer;integer.make(m,8,4,true);
 BitBank<false> pack,former;pack.pack(integer);
 ifstream p("path3/work/Base8.param",ios::binary);p.read((char*)&former,sizeof former);assert(p&&p.peek()==EOF);
 int changes=0;
 for(size_t i=0;i<sizeof pack;i++)changes+=((U*)&pack)[i]!=((U*)&former)[i];
 cerr<<"J0 byte differences "<<changes<<"/"<<sizeof pack<<'\n';
 return changes;
}
template<bool Lite>struct Plain {
 const Lift<Lite>&net;
 int state[16]{};
 fix3::Bank<Lite?10:38> cells;
 void reset(){fill_n(state,16,0);cells.reset();}
 int process(const Event&e,const Side&s){
  Atom z{};z.set(e,s);
  if(z.pass())return 512;
  int base[16]{},dir[16]{};
  const auto& matrix=net.weights;
  int64_t product=0;
  for(int j=0;j<16;j++){
    auto unpack=[&](int i){return matrix.weight(i,j)*(1<<nibble(matrix.exp,i));};
    for(int a=0;a<F;a++)base[j]+=unpack(z.in(a));
    for(int a=0;a<4;a++)dir[j]+=unpack(baseRead+z.out(a));
    product+=int64_t(state[j]+base[j])*dir[j];
  }
  auto&bin=cells.target(e.role);
  int tick=clamp(int(rnd(product,14)),-48,48);
  auto q=fix3::project(bin,e.role==37?512:e.u,z.r,tick);int r=rmap(z.r,q.step);
  // Commit only after the row was determined.
  int y=e.y,writeId=2*z.id+y,addr=8*z.group+2*min(3,int(z.r)/128)+y;
  fix3::observe(bin,q,r,y);
  for(int j=0;j<16;j++){
    int k=net.weight(addr,j);
    int u=matrix.weight(baseWrite+writeId,j)*8-rnd(clamp(base[j],-6000,6000)*k,2);
    state[j]=u+rnd(int64_t(levels[nibble(matrix.alpha,16*writeId+j)])*(state[j]-u),8);
  }
  return r;
 }
};
template<bool Lite>void proof(const vector<Meta>&tasks,int differences){
 vector<string>lines(tasks.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int a=0;a<int(tasks.size());a++){
   const auto&m=tasks[a];Input f(m);Extra side(m);
   Online<Lite> net;net.load("path3/work");Plain<Lite> slow{net.net,{},{}};
   uint64_t code=0;int resets=0;int active=0,ep=0,barriers=0;
   for(unsigned i=0;i<f.n;i++){
     auto e=f[i];auto&s=side[i];
     if(!i||e.seq!=f[i-1].seq){net.reset();slow.reset();resets++;}
     int r=slow.process(e,s);e.y^=1;assert(net.query(e,s)==r);
     net.commit(f[i].y);
     for(int k=0;k<16;k++)assert(net.state.h[k]==slow.state[k]);
     code=code*11400714819323198485ULL+r;active+=!net.word.pass();
     ep+=e.role==37&&r!=512;
     barriers+=!net.word.pass()&&net.bank.target(e.role).count==0;
   }
   assert(resets==m.frames);
   ostringstream z;z<<m.id<<','<<(Lite?"R10":"R38")<<','<<resets<<','<<f.n<<','<<active<<','<<ep<<','<<barriers<<','<<code<<','<<differences<<'\n';lines[a]=z.str();
 }
 for(auto&v:lines)cout<<v;
}
int main(){
 setup();
 int changes=precision();vector<Meta>records;
 for(string part:{"select","check"}){ifstream in("work/"+part+".txt");Meta m;while(m.next(in))records.push_back(m);}
 assert(records.size()==60);
 cout<<"i,label,frames,events,active,epchange,publishes,digest,J0_different_bytes\n";
 proof<false>(records,changes);proof<true>(records,changes);
}

