#include "collective.hpp"
struct Row{
 int n=0;double current=0,old=0,b8=0,cost=0,first=0,rest=0;
 void add(const Token2&e,Prob p){
  bool ep=e.role==37;
  double b=ep?1:paid(e.y,e.w);
  n++;current+=ep?1:paid(e.y,e.u);old+=ep?1:paid(e.y,e.r);b8+=b;
  cost+=p.loss(e.y);(e.seq?rest:first)+=b-p.loss(e.y);
 }
};
int main(int argc,char**argv){
 setup5();int id=stoi(argv[1]);string name=argv[2],label=argv[3];
 Engine m;m.load(name);
 ofstream out("tables/"+label+".csv");
 out<<setprecision(16)<<"cid,model,role,n,raw,old,b8,cost,first,rest\n";
 vector<Mixer> model;
 for(auto&v:variants())if(argc==4||string(argv[4]).find("|"+v.name+"|")!=string::npos)model.emplace_back(v);
 assert(!model.empty());
 for(auto&s:panel)if((id<4&&s.title==id)||(id==9&&s.title>=4)||(id==8&&s.title<4)){
  vector<array<Row,38>> score(model.size());
  Buffer b("work/"+s.key+".rich");
  m.data=&b;for(auto[i,n]:b.spans){
   m.clear();Cell c;
   for(auto&a:model)a.clear();
   for(int j=i;j<i+n;j++){
    auto&e=b.p[j];float x=clamp(m.predict(e,c),-2.f,2.f);assert(abs(x)<3);
    float coef=e.role==37?0:clamp(prior5[e.w]-prior5[e.r],-2.f,2.f);
    for(int k=0;k<int(model.size());k++){
     OState*pw[3];int nv=0;
     auto row=model[k].start(e,x,coef,c,pw,nv);
     score[k][e.role].add(e,row);
     model[k].end(pw,nv,x,coef,c,e.y-row.p);
    }
    m.commit(e,c);
   }
  }
  for(int l=0;l<int(model.size());l++)for(int k=0;k<38;k++){
   auto&r=score[l][k];
   out<<s.id<<','<<model[l].alg.name<<','<<k<<','<<r.n<<','<<r.current<<','<<r.old<<','<<r.b8<<','<<r.cost<<','<<r.first<<','<<r.rest<<'\n';
  }
  cerr<<s.id<<" "<<clock()/double(CLOCKS_PER_SEC)<<endl;
 }
}
