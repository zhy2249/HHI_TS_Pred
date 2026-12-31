#include "measure18.hpp"
#include "run18.hpp"
#include "small17.hpp"
double now18(){
 timespec v;clock_gettime(CLOCK_THREAD_CPUTIME_ID,&v);return v.tv_sec+v.tv_nsec*1.e-9;
}
struct Audit18{Measure w;double ns;size_t object;};
template<class E>__attribute__((noinline)) Audit18 bench(const Study&d,string name){
 E p;
 if constexpr(is_same_v<E,pack17::Pair>)p.prepare(".");
 else p.load18("path18/work/"+name+".bin",".");
 int frame=0;Measure w;auto tm=now18();
 auto h=d.visit(p,[&](auto&,const Event&e,const Side&,int n,int q,int y){
  if(n!=frame){if(frame)w.flush();frame=n;}
  w.post(q,y,n==1,e.role==37);
 });
 double ns=(now18()-tm)*1e9/d.x.n;
 w.flush();assert(h==w.digest);
 return {w,ns,sizeof p};
}
int main(int argc,char**argv){
 assert(argc==4);setup();using namespace direct18;
 auto list=files("select");string prefix=argv[1];
 using call=Audit18(*)(const Study&,string);
 vector<call>phi={bench<pack17::Pair>,bench<Engine<true,0>>,bench<Engine<true,2>>,bench<Engine<true,3>>,bench<Engine<true,7>>,bench<Engine<true,7,false>>,bench<Engine<false,0>>,bench<Engine<false,2>>,bench<Engine<false,3>>,bench<Engine<false,7>>,bench<Engine<false,7,false>>};
 vector<string>parts(list.size());
 #pragma omp parallel for schedule(dynamic) num_threads(2)
 for(int i=0;i<int(list.size());i++){
  auto&m=list[i];Study d(m,"select");ostringstream r;r<<setprecision(17);
  for(int k=0;k<int(phi.size());k++){
   string name=k==0?"Pair17":argv[k<=5?2:3];auto a=phi[k](d,name);auto&w=a.w;
   r<<m.id<<','<<k<<','<<name<<','<<(k==0?"ref":"g"+to_string(k))<<','<<w.cost<<','<<w.total<<','<<w.first<<','<<w.ep<<','<<w.digest<<','<<a.ns<<','<<a.object<<'\n';
  }
  parts[i]=r.str();cerr<<m.id<<endl;
 }
 string out="i,variant,name,key,cost,payload,first,ep,hash,ns,bytes\n";for(auto&v:parts)out+=v;
 p5::save5("path18/tables/"+prefix+".csv",out.data(),out.size());
}
