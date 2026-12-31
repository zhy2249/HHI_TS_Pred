#include "transport32.hpp"
namespace move32{
void run(bool training){
 setup();string part=training?"train":"select";auto ls=files(part);
 vector<Fit> fit;
 if(!training){
  ifstream in("path32/work/transport.f32",ios::binary|ios::ate);auto n=in.tellg();assert(n>0&&n%sizeof(Fit)==0);
  in.seekg(0);fit.resize(n/sizeof(Fit));in.read((char*)fit.data(),n);assert(in);
 }
 auto bank=make_unique<Gram[]>(2*tasks*slots);
 vector<string>out(ls.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(static,1)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source d(m,part);Reference teacher;teacher.init(d);
  united30::Wrapper<4,4,false>slim;slim.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
  vector<array<Measure,tasks>> ledger(fit.size()+1);
  int seq=0,j=0,hits=0,events=0,positions=0,sub=0;bool cont=false;
  State state;local32::Scan plane;
  auto end=[&](){if(!training&&seq)for(auto&a:ledger)for(auto&b:a)b.flush();};
  auto check=d.visit(teacher,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
   if(seq!=f){end();seq=f;slim.reset();}
   plane.pre(s);
   if(s.flag&40){assert(!cont);state.begin();sub++;}
   slim.amount=d.score[j];slim.secondary=d.signedSum[j];
   int rows[tasks]={e.role==37?512:e.u,int(slim.query(e,s)),q};
   bool live=which(e)>=0;unsigned id=(unsigned(j)+1)*0x9E3779B9u+(unsigned(m.id)+1)*0x85ebca6bu;
   id=(id^(id>>16))*0x57AFA3B3u;bool pick=!training||(id>>29)==2;
   if(!training)for(int a=0;a<tasks;a++)ledger[0][a].post(rows[a],y,f==1,e.role==37);
   if(live){
    if(!cont){state.entry();positions++;}else assert(s.val[12]>0);
    View v;v.init(e,s,plane.value(e,s));
    for(int a=0;a<tasks;a++){
     int b=rows[a];
     if(pick){
      Basis feature;feature.set(v,state.snapshot[a],b);
      if(training){
       double p=prior27(b);auto&g=bank[(omp_get_thread_num()*tasks+a)*slots+v.group];
       g.observe(feature,y-p,p*(1-p));
      }else for(int k=0;k<fit.size();k++){
       int h=feature.shift(fit[k].w[a][v.group].x);
       int r=step28::row(b,h);ledger[k+1][a].post(r,y,f==1,false);
      }
     }
     state.history[a].add(v,b,y);
    }
    cont=y&&s.val[12]<7;events++;hits+=pick;
   }else{
    assert(!cont);
    if(!training)for(int k=1;k<ledger.size();k++)for(int a=0;a<tasks;a++)ledger[k][a].post(rows[a],y,f==1,e.role==37);
   }
   slim.commit(y);plane.update(e,s,y);j++;
  });
  end();assert(!cont);ostringstream o;o<<setprecision(15);
  for(int a=0;a<(training?1:tasks);a++)for(int k=0;k<ledger.size();k++){
   auto&b=ledger[k][a];o<<m.id<<','<<check<<','<<sub<<','<<positions<<','<<events<<','<<hits<<','<<a<<','<<k-1<<','<<b.digest<<','<<b.total<<','<<b.cost<<','<<b.first<<'\n';
  }
  out[i]=o.str();if(i%10==0)cerr<<m.id<<' '<<omp_get_wtime()-t0<<endl;
 }
 string text="i,teacher,starts,positions,events,fitted,prior,id,digest,payload,nominal,first\n";
 for(auto&s:out)text+=s;p5::save5("path32/tables/transport_"+part+".csv",text.data(),text.size());
 if(training)p5::save5("path32/work/transport.f64",bank.get(),2*tasks*slots*sizeof(Gram));
}
}
int main(int argc,char**argv){assert(argc==2);move32::run(string(argv[1])=="train");}
