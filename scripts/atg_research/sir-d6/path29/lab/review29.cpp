#include "pace29.hpp"
#include "active29.hpp"
namespace verify29 {
using namespace pace;
struct Net{
 active29::Rate model[37];
 pace::Gain forward[37];
 string name;
 int side;
 void init(string id){
  name=id;side=id[1]-48;if(side==3)side=0;
  ifstream a(dir+name+".act",ios::binary),b(dir+name+".real",ios::binary);
  a.read((char*)model,sizeof model);b.read((char*)forward,sizeof forward);
  assert(a&&a.peek()==EOF&&b&&b.peek()==EOF);
 }
};
struct Eval{
 active29::Bank adaptive[37];
 pace::Vector variable[37];
 Measure cost;
 long long first=0;
 double continuous=0;
 int seen=0;
 void reset(int frame){
  if(seen){cost.flush();if(seen==1)first=cost.total;}
  seen++;
  for(auto&b:adaptive)b.clear();for(auto&v:variable)v={};
 }
 void append(const Net&params,const pace::Point&p,int score,int y,bool check){
  const auto&spec=params.model[p.role];auto&b=adaptive[p.role];auto&v=variable[p.role];const auto&f=params.forward[p.role];
  auto u=p.x<0>(),z=p.x<1>();auto old=b;active29::Project m;
  int read=m.evaluate<0>(b,spec,u,z);
  int row=step28::row(p.raw,score+read);
  m.finish<0>(b,row,y);cost.post(row,y,seen==1,false);
  if(check){
   int16_t x[16],pre[16],next[16];memcpy(x,&u,16);memcpy(x+8,&z,16);
   memcpy(pre,&old,32);memcpy(next,&b,32);
   int sum=0;
   for(int i=0;i<16;i++){
    assert(abs(x[i])<=1536);
    sum+=x[i]*int(pre[i]);
    int base=(pre[i]*spec.decay[i]+16384)>>15;
    int d=(spec.gain[i]*x[i]+1024)>>11;
    int out=base+((d*(1024*y-2*row-1)+512)>>10);
    assert(next[i]==clamp(out,-32768,32767));
   }
   assert(read==((sum+128)>>8));
   if(params.side){
    active29::Project cut;auto w=old;
    int sc=params.side==1?cut.evaluate<1>(w,spec,u,z):cut.evaluate<2>(w,spec,u,z);
    if(params.side==1)cut.finish<1>(w,row,y);else cut.finish<2>(w,row,y);
    assert(sc==read&&!memcmp(&w,&b,32));
   }
  }
  auto t0=unpack(u),t1=unpack(z);
  float dot=sum8(_mm256_fmadd_ps(v.at(0),t0,_mm256_mul_ps(v.at(1),t1)));
  float logit=p.l+dot;float err=y-pace::smooth(logit);
  continuous+=log1p(exp(double(y?-logit:logit)))/M_LN2;
  for(int j=0;j<2;j++){
   auto t=_mm256_mul_ps(j?t1:t0,_mm256_set1_ps(err));
   auto a=_mm256_fmadd_ps(v.at(j),f.decay.at(j),_mm256_mul_ps(f.learn.at(j),t));
   v.put(j,_mm256_max_ps(_mm256_set1_ps(-1.38625f),_mm256_min_ps(_mm256_set1_ps(1.38625f),a)));
  }
 }
};
void run(vector<Net>&nets,string output){
 auto ls=files("select");vector<string>lines(ls.size());double start=omp_get_wtime();
 #pragma omp parallel for num_threads(2) schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  vector<Eval>ledger(nets.size());auto&m=ls[i];Measure base;double continuous=0;long long first=0;int seen=0,n=0;
  visit(m,"select",[&](const Event&e,const pace::Point*q,int score,int original,bool reset){
   if(reset){
    if(seen){base.flush();if(seen==1)first=base.total;}
    seen++;for(auto&v:ledger)v.reset(seen);
   }
   base.post(original,e.y,seen==1,!q);
   if(!q){for(auto&v:ledger){v.cost.post(512,e.y,seen==1,true);v.continuous++;}continuous++;return;}
   continuous+=log1p(exp(double(e.y?-q->l:q->l)))/M_LN2;
   for(int k=0;k<nets.size();k++)ledger[k].append(nets[k],*q,score,e.y,(n%128)==0);
   ++n;
  });
  base.flush();if(seen==1)first=base.total;assert(seen==m.frames&&n==m.n);
  ostringstream o;o<<setprecision(16);
  auto record=[&](const string&name,const Measure&k,int x,double c){o<<m.id<<','<<name<<','<<k.digest<<','<<k.total<<','<<x<<','<<k.cost<<','<<k.first<<','<<c<<'\n';};
  record("Lite28",base,first,continuous);
  for(int j=0;j<ledger.size();j++){
   auto&v=ledger[j];v.reset(seen+1);
   record(nets[j].name,v.cost,v.first,v.continuous);
  }
  lines[i]=o.str();if(i%6==0)cerr<<i<<' '<<omp_get_wtime()-start<<endl;
 }
 string txt="i,name,digest,payload,first,nominal,cost1,continuous\n";for(auto&s:lines)txt+=s;
 p5::save5("path29/tables/"+output+".csv",txt.data(),txt.size());
}
}
int main(int argc,char**argv){
 setup();pull29::load();vector<verify29::Net> nets(argc-2);
 for(int j=2;j<argc;j++)nets[j-2].init(argv[j]);verify29::run(nets,argv[1]);
}
