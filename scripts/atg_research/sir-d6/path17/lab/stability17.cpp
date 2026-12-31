#include "deploy17.hpp"
#include "positions12.hpp"
#include "view9.hpp"
using namespace future9;
using namespace positions12;
using namespace edge7;
struct Totals{
 uint64_t events=0,groups=0,fail=0,fclip=0,lclip=0;
 double sum=0,maxbound=0,worst=0;
 void merge(const Totals&q){
  events+=q.events;groups+=q.groups;fail+=q.fail;fclip+=q.fclip;lclip+=q.lclip;
  sum+=q.sum;maxbound=max(maxbound,q.maxbound);worst=max(worst,q.worst);
 }
};
using Table17=array<array<Totals,49>,3>;
template<int M,bool Mean>struct Cert17{
 live17::Engine<M,Mean> u;double weights[49][16]{},credit[49]{};Totals*z=nullptr;
 void attach(Totals*r,const string&root){
  z=r;u.prepare(root);
  for(int t=0;t<49;t++)if(t!=37&&t!=38){
   auto&v=u.adapt.data[feedback17::Bank17<M>::group(t)];double b=0;
   for(int j=0;j<16;j++){
    double w=0;
    for(int l=0;l<M;l++){
     double a=v.gain[l].u[j]*(355./4194304.),leak=v.rate[l].u[j]/32768.;
     w+=a/(2.-leak);
    }
    weights[t][j]=w/(64.*1024.);b+=weights[t][j];
   }
   z[t].worst=4*96*96*b;
  }
 }
 void reset(){u.reset();fill_n(credit,49,0);}
 void step(run16::Tape&data,const Event&e,const Side&s,int i,int y){
  auto&d=static_cast<transport17::Replay&>(data);d.predict(u,e,s,i);
  int t=u.t;
  if(u.writing){u.commit(y);return;}
  auto&v=z[t];v.events++;double power=0;
  int k=feedback17::Bank17<M>::group(t);
  alignas(32)int16_t x[16];_mm256_store_si256((__m256i*)x,u.adapt.features);
  for(int j=0;j<16;j++)power+=x[j]*x[j]*weights[t][j];
  credit[t]+=power;
  u.commit(y);
  if(!u.adapt.count[k]){
   v.groups++;v.sum+=credit[t];v.maxbound=max(credit[t],v.maxbound);v.fail+=credit[t]>1.;credit[t]=0;
   for(int l=0;l<M;l++)for(int i=0;i<16;i++){
    auto q=u.adapt.memory[k].trace[l].u[i];if(q==32767||q==-32768)(l?v.lclip:v.fclip)++;
   }
  }
 }
};
int main(int argc,char**argv){
 setup();assert(argc==3);
 string dir=argv[2],part=argv[1];assert(part=="check"||part=="select"||part=="ctc");string input=part=="ctc"?"check":part;
 ifstream f("work/"+input+".txt");vector<Meta>v;Meta m;while(m.next(f))v.push_back(m);
 assert(v.size()==(part=="ctc"?44:part=="check"?35:25));vector<Table17>tot(v.size());
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<int(v.size());i++){
  auto&m=v[i];Input x(m);Extra s(m);string id=to_string(m.id);id=string(3-id.size(),'0')+id;
  auto nodes=node5::readnode(dir+"/path5/work/"+(part=="ctc"?"ctc/"+id+"/node":"nodes/"+id)+"/node.data");
  auto k=dir+(part=="ctc"?"/path16/work/ctckeys/":"/path16/work/keys/")+id;
  string folder=part=="ctc"?"path12/work/ctcsigns/":part=="check"?"path12/work/signs/":"path4/work/signs/";
  Prepared z;z.load12(dir+"/"+folder+id+"/phase.bin",x,s);transport17::Replay data;data.load(dir,m,x,k);
  Cert17<2,true>a;Cert17<2,false>b;Cert17<1,false>c;
  a.attach(tot[i][0].data(),dir);b.attach(tot[i][1].data(),dir);c.attach(tot[i][2].data(),dir);
  size_t j=0,l=0;
  for(size_t n=0;n<x.n;n++){
   auto e=x[n];auto&r=s[n];int y=e.y;e.y^=1;
   if(r.flag&32){a.reset();b.reset();c.reset();}
   if(j<nodes.size()&&nodes[j].at==n){a.u.begin(nodes[j]);b.u.begin(nodes[j]);c.u.begin(nodes[j++]);}
   if(e.role==37&&(r.line==4160||r.line==4648)){auto t=z.v.at(l++);t.feed(a.u);t.feed(b.u);t.feed(c.u);}
   a.step(data,e,r,n,y);b.step(data,e,r,n,y);c.step(data,e,r,n,y);
  }
  assert(j==nodes.size()&&l==z.v.size());
 }
 ostringstream o;o<<setprecision(16)<<"sample,label,t,events,batches,unproved,clip1,clip2,mean,peak,worst\n";
 for(int k=0;k<3;k++)for(int t=0;t<49;t++){
  Totals q;for(auto&table:tot)q.merge(table[k][t]);if(!q.events)continue;
  o<<part<<','<<(k==0?"Pair17":k==1?"Lean17":"One17")<<','<<t<<','<<q.events<<','<<q.groups<<','<<q.fail<<','<<q.fclip<<','<<q.lclip<<','<<q.sum/max(1.,double(q.groups))<<','<<q.maxbound<<','<<q.worst<<'\n';
 }
 auto raw=o.str();p5::save5(dir+"/path17/tables/stability_"+part+".csv",raw.data(),raw.size());
}
