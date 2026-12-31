#include "shape32.hpp"
#include "wire30.hpp"
namespace shape32{
using namespace quick28;
constexpr int P=3;
struct Moment{
 double g[P]{},h[P]{};
 void add(const double*u,const double*v){
  for(int j=0;j<P;j++){g[j]+=u[j];h[j]+=v[j];}
 }
};
struct Values{
 Moment vals[count][features][32]{};
 void update(const Feature&f,int*p,int y){
  double u[P],v[P];
  for(int j=0;j<P;j++){double pr=prior27(p[j]);u[j]=y-pr;v[j]=pr*(1-pr);}
  auto m=vals[f.i];for(int j=0;j<features;j++)m[j][f.v[j]].add(u,v);
 }
};
struct Fit{
 int8_t d[count][features][32][P]{};
 void solve(const Values&a,const Values&b){
  for(int i=0;i<count;i++)for(int j=0;j<features;j++)for(int l=0;l<32;l++)for(int m=0;m<P;m++){
   auto&x=a.vals[i][j][l];auto&y=b.vals[i][j][l];double g=x.g[m]+y.g[m],h=x.h[m]+y.h[m];
   auto&u=a.vals[i][0][0];auto&v=b.vals[i][0][0];
   double base=(u.g[m]+v.g[m])/(u.h[m]+v.h[m]+16.);
   double p=base+(j?(g-h*base)/(h+16.):0);
   d[i][j][l][m]=std::clamp<long>(lrint(p*16/M_LN2),-24,24);
  }
 }
};
struct Report{
 Measure full[P][features+1];double loss[P][features+1][10]{};
 void boundary(){for(auto&r:full)for(auto&s:r)s.flush();}
 void post(const Feature*f,const Fit&fit,int*p,const Event&e,int y,bool init){
  bool ep=e.role==37;
  for(int m=0;m<P;m++){
   int q=p[m];
   for(int j=0;j<=features;j++){
    int adj=(!f||j==0)?0:fit.d[f->i][j-1][f->v[j-1]][m];
    int r=adj?step28::row(q,adj*256):q;
    full[m][j].post(r,y,init,ep);
    if(f)loss[m][j][f->domain]+=price[r][y];
   }
  }
 }
};
void run(){
 setup();auto A=make_unique<Values[]>(2);auto fit=make_unique<Fit>();
 for(int mode=0;mode<=1;mode++){
  string part=mode?"select":"train";auto ls=files(part);double start=omp_get_wtime();
  vector<string>results(ls.size()),more(ls.size());
  #pragma omp parallel for num_threads(2)schedule(static,1)
  for(int i=0;i<ls.size();i++){
   auto&m=ls[i];Source d(m,part);Reference teacher;teacher.init(d);
   united30::Wrapper<4,4,false>slim;
   slim.weights.load("path30/work/Slim30.bin",4232266631994003532ULL);
   int frame=0,j=0;local32::Scan state;
   auto r=make_unique<Report>();
   auto dig=d.visit(teacher,[&](Reference&u,const Event&e,const Side&s,int f,int q,int y){
    if(frame!=f){if(mode&&frame)r->boundary();frame=f;slim.reset();}
    state.pre(s);slim.amount=d.score[j];slim.secondary=d.signedSum[j];j++;
    int p[P]={e.role==37?512:e.u,int(slim.query(e,s)),q};Feature a{};bool live=which(e)>=0;
    if(live)a.bind(state.value(e,s),e,s);
    if(mode)r->post(live?&a:nullptr,*fit,p,e,y,f==1);
    else if(live)A[omp_get_thread_num()].update(a,p,y);
    slim.commit(y);state.update(e,s,y);
   });
   if(mode){
    r->boundary();ostringstream main,groups;main<<setprecision(15);groups<<setprecision(15);
    string names[P]={"Current","Slim30","Joint24"};
    for(int z=0;z<P;z++)for(int t=0;t<=features;t++){
     auto&v=r->full[z][t];main<<m.id<<','<<names[z]<<','<<t-1<<','<<v.digest<<','<<v.total<<','<<v.cost<<','<<v.first<<'\n';
     for(int l=0;l<10;l++)groups<<m.id<<','<<names[z]<<','<<t-1<<','<<l<<','<<r->loss[z][t][l]<<'\n';
    }
    results[i]=main.str();more[i]=groups.str();
   }
   if(i%10==0)cerr<<part<<' '<<i<<' '<<omp_get_wtime()-start<<endl;
  }
  if(!mode){fit->solve(A[0],A[1]);p5::save5("path32/work/shape.i8",fit->d,sizeof fit->d);A.reset();}
  else{
   string report="i,base,id,digest,payload,nominal,first_nominal\n",groups="i,base,id,task,cost\n";
   for(int i=0;i<ls.size();i++){report+=results[i];groups+=more[i];}
   p5::save5("path32/tables/shape.csv",report.data(),report.size());p5::save5("path32/tables/shape_detail.csv",groups.data(),groups.size());
  }
 }
}
}
int main(){shape32::run();}
