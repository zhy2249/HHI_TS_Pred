#include "lab.hpp"
struct Cost{
 long long n=0;double original=0,model=0,gain=0;
 void add(unsigned y,unsigned r,unsigned q,double a,double b){
   ++n;original+=a;model+=b;gain+=ll(r,y)-ll(q,y);
 }
};
int main(int argc,char**argv){
 string dir=argv[1]; auto samples=split(dir,argv[2]);
 #pragma omp parallel for schedule(dynamic)
 for(int z=0;z<int(samples.size());z++){
  auto v=samples[z];
  fs::create_directories(dir+"/rows/"+v.key);
  ofstream fields(dir+"/rows/"+v.key+"/cost.csv");
  fields<<"scope,case,i,group,n,original,model,ideal_save\n"<<setprecision(14);
  for(int i=0;i<v.count;i++){
   Picture f(v.path,v.key,i);auto ep=epData(f.prefix);size_t j=0,h=0;
   vector<uint16_t> proposal;proposal.reserve(f.view.size());
   State p{};p.mode=11;p.start();
   Out current,model;Cost cost[NUM];
   for(size_t u=0;u+1<f.events.size();u++){
    auto x=f.events[u];
    if(x.ctx==65534){
      verify(ep.at(h).bit==x.x,"EP mismatch");++h;
      current.bypass(x.x);model.bypass(x.x);continue;
    }
    verify(x.ctx<1362,"unexpected termination or context");
    const unsigned c=x.ctx,g=Atg82::families[c],r=x.st>>6,y=x.x;
    p.a=f.view.at(j);p.evidence=f.ev.at(j);
    Pre st;static_cast<States&>(st)=f.sts.at(j++);
    verify(st.estimate()==r,"row mismatch");
    Atg83Direct::Pending pending;
    auto q=Atg85::request(p,c,r,g,st,pending);
    Raw tmp=x;double o=current.regular(y,r,&tmp),m=model.regular(y,q,nullptr);
    verify(x.v==tmp.v&&x.lps==tmp.lps,"Current interval");
    cost[g].add(y,r,q,o,m);
    proposal.push_back(q);
    Atg85::finish(p,c,r,y,g,pending);
   }
   verify(h==ep.size()&&j==f.sts.size(),"incomplete");
   finish(current,f.events);finish(model,f.events);
   verify(current.buf==take<uint8_t>(f.prefix+".rbsp"),"Current reconstruction");
   auto root=keyfile(dir,v,i);
   store(root+".m",proposal);store(root+".rbsp",model.buf);
   for(int g=0;g<NUM;g++){
    auto &s=cost[g];fields<<v.tag<<','<<v.key<<','<<i<<','<<names[g]<<','<<s.n<<','<<s.original<<','<<s.model<<','<<s.gain<<'\n';
   }
   fields<<v.tag<<','<<v.key<<','<<i<<",EP,"<<h<<','<<h<<','<<h<<",0\n";
  }
  #pragma omp critical
  cout<<z<<" "<<v.key<<" OK"<<endl;
 }
 return 0;
}
