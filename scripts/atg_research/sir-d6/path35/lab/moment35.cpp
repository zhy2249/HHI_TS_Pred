#include "tail35.hpp"
namespace special35{
constexpr int width=40;
struct Block{
 double gram[6][width][width]{};
 void add(const Handle&h,int r0,int y,int teacher){
  int k=h.p.k;int s=h.p.memory.partial;
  double coef=M_LN2/4096.;
  double baseline=prior[r0]+(s+h.d.read)*coef;
  double p=1/(1+exp(-baseline)),z=p*(1-p);
  alignas(64)double v[width]{};
  for(int j=0;j<cols;j++)v[j]=h.field.feat[j];
  v[34]=s;
  v[35]=(y-p)/coef/z;
  v[36]=(prior27(teacher)-p)/coef/z;
  v[37]=1./z;v[38]=h.d.read;v[39]=r0;
  auto&m=gram[k-2];
  for(int j=0;j<width;j++){
   double a=z*v[j];
   #pragma omp simd
   for(int z0=0;z0<width;z0++)m[j][z0]+=a*v[z0];
  }
 }
};
void moments(string part){
 auto ls=files(part);auto mat=make_unique<Block[]>(ls.size());vector<string>out(ls.size());double t0=omp_get_wtime();
 #pragma omp parallel for num_threads(2)schedule(dynamic)
 for(int i=0;i<ls.size();i++){
  auto&m=ls[i];Source s(m,part);Reference v;v.init(s);Measure current,grouped;int frame=-1;Handle h;h.load();int cnt[6]{};
  auto digest=s.visit(v,[&](Reference&r,const Event&e,const Side&u,int f,int teacher,int y){
   if(f!=frame){if(frame>=0){current.flush();grouped.flush();}frame=f;h.reset();}
   int q=h.ask(e,u,r.amount,r.secondary);
   current.post(h.primary,y,f==1,e.role==37);grouped.post(q,y,f==1,e.role==37);
   if(which(e)>=0&&h.p.k>=2){
    assert(step28::row(e.u,h.p.memory.partial+h.d.read)==q);
    mat[i].add(h,e.u,y,teacher);cnt[h.p.k-2]++;
   }
   h.update(e,y);
  });
  current.flush();grouped.flush();
  ostringstream a;a<<m.id<<','<<digest<<','<<current.digest<<','<<current.total<<','<<grouped.digest<<','<<grouped.total;
  for(int t:cnt)a<<','<<t;
  out[i]=a.str()+"\n";
  if(i%16==0)cerr<<part<<' '<<i<<' '<<omp_get_wtime()-t0<<endl;
 }
 string s="i,teacher,base,bits,digest,payload,n2,n3,n4,n5,n6,n7\n";for(auto&v:out)s+=v;
 p5::save5("path35/tables/moment_"+part+".csv",s.data(),s.size());
 p5::save5("path35/work/"+part+".g",mat.get(),ls.size()*sizeof(Block));
}
}
int main(){setup();pull29::load();special35::moments("select");special35::moments("train");}
