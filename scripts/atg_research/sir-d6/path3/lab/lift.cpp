#include "lift.hpp"
#include "span.hpp"
#include <omp.h>
struct Slot{
 uint64_t hash=0;
 double price0[38]{};
 int n[38]{};
 int update[38]{};
};
template<bool Lit>
void score(const Spec&spec,ostream&out,const vector<Meta>&items,bool learn){
 if(learn){Lift<Lit> tmp;tmp.learn(spec);}
 Lift<Lit>v;v.init(spec);vector<string>lines(items.size());
 #pragma omp parallel for num_threads(3) schedule(dynamic,1)
 for(size_t l=0;l<items.size();l++){
  auto&m=items[l];Input a(m);Extra b(m);Timeline old(m);
  State s;fix3::Bank<10>h;fix3::Bank<38>r;
  Slot z[4]{};int changed=0;double raw[38]{},host[38]{};
  for(int i=0;i<int(a.n);i++){
   auto&e=a[i];auto&w=old[i];assert(e.y==w.y&&e.role==w.role&&e.r==(w.host==512?256:w.host));
   if(e.seq!=(i?a[i-1].seq:255)){s.reset();h.reset();r.reset();}
   Atom x{};x.set(e,b[i]);__m256i feed=_mm256_setzero_si256();int t=v.query(s,x,feed);
   int y=e.y,m0=e.role,initial=w.base;
   int rows[]={int(w.flux),code3(x.r,t),code3(x.r,t),code3(x.r,t)};
   if(!x.pass()){
    alignas(32) int16_t arr[16];_mm256_store_si256((__m256i*)arr,feed);
    for(int k=0;k<16;k++)changed+=abs(int(arr[k]))>6000;
    auto&f=h.target(m0);auto&g=r.target(m0);
    auto a1=fix3::project(f,initial,x.r,t),a2=fix3::project(g,initial,x.r,t);
    rows[2]=code3(x.r,a1.step);rows[3]=code3(x.r,a2.step);
    fix3::observe(f,a1,rows[2],y);fix3::observe(g,a2,rows[3],y);
    v.write(s,x,feed,y);
   }
   raw[m0]+=price[initial][y];host[m0]+=price[x.r][y];
   for(int j=0;j<4;j++){
    z[j].hash=z[j].hash*11400714819323198485ULL+rows[j];
    z[j].price0[m0]+=price[rows[j]][y];z[j].n[m0]++;z[j].update[m0]+=rows[j]!=rows[0];
   }
  }
  ostringstream text;text<<setprecision(15);
  for(int j=0;j<4;j++)for(int g=0;g<38;g++)text<<m.id<<','<<spec.name<<','<<j<<','<<g<<','<<z[j].n[g]<<','<<z[j].update[g]<<','<<raw[g]<<','<<host[g]<<','<<z[j].price0[g]<<','<<z[j].hash<<','<<changed<<'\n';
  lines[l]=text.str();
 }
 for(auto&r:lines)out<<r;
 out.flush();cerr<<spec.name<<" "<<omp_get_wtime()<<endl;
}
int main(int argc,char**argv){
 setup();assert(argc==3);string part=argv[1],defs=argv[2];assert(part=="select"||part=="check");
 ifstream list("work/"+part+".txt"),p("path3/work/"+defs+".list");
 vector<Meta>items;Meta x;while(x.next(list))items.push_back(x);
 assert(items.size()==(part=="select"?25:35));Spec spec;
 ofstream out(string(dir6)+defs+"_"+part+".csv");
 out<<"i,model,scope,role,n,delta,current,host,cost,digest,sat\n";
 while(p>>spec.name>>spec.mode>>spec.precision>>spec.scale){
  if(spec.precision==4)score<true>(spec,out,items,part=="select");
  else score<false>(spec,out,items,part=="select");
 }
}
